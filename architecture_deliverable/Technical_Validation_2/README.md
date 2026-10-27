# Technical Validation 2 — API → PostgreSQL → Background Job Integration

**Status:** run on 2026-10-27 on the project laptop (MacBook Pro, Apple M4 Max, 14 CPU cores, 36 GB, macOS 15 / Darwin 24.6). All numbers below are **measured**, copied from the files in `results/`. Nothing here is an estimate unless it says so.

## 1. Questions

| # | Question | Source |
|---|---|---|
| Q1 | Do FastAPI, PostgreSQL 18 and Procrastinate work together on Python 3.13 with synchronous worker tasks: upload → job → worker → results saved → results retrieved? | ADR-001–004, ADR-014 |
| Q2 | Can a drawing row and its job be created in **one** transaction, so that a failure leaves neither behind? | OQ15 |
| Q3 | Is a job left "running" by a crashed worker detected after restart, and is its drawing marked Failed? | OQ9 |
| Q4 | Can the 10-minute per-drawing limit be enforced for a step that hangs? | OQ10 |
| Q5 | Do the failure paths behave as designed: invalid uploads, a pipeline exception (no automatic retry, user retry), another session's data, database down? | ADR-004, ADR-008, Phase 2 C2 |
| Q6 | How long do the synchronous exports take, and do they slow other users' interactive requests? | OQ11, NFR-02, NFR-15, ADR-012 |
| Q7 | Can the browser hold one full-resolution page image in the react-konva canvas, or is the tile fallback needed? | OQ12, ADR-006, ADR-010 |

## 2. Preregistered pass/fail gates (fixed before the run)

| Gate | Pass condition |
|---|---|
| Q | Stalled job → drawing Failed ≤ 120 s after worker restart; hung job → Failed ≤ time limit + 30 s; no orphan drawing or job after a forced rollback |
| X | Interactive p95 < 3 s with 6 sessions while an export and an AI process run; CSV and A3 annotated-PDF export < 3 s |
| B | Full-resolution canvas loads; renderer memory ≤ 2 GB; pan/zoom ≥ 30 fps |

## 3. Setup

| Item | Value |
|---|---|
| Python | 3.13.13 (uv 0.13.5, `uv.lock` in this folder) |
| Packages (exact) | FastAPI 0.162.0, Uvicorn 0.54.0, Pydantic 2.14.1, SQLAlchemy 2.1.6, psycopg 3.3.6, psycopg-pool 3.3.3, Procrastinate 3.10.0, PyMuPDF 2.0, Playwright 1.64.1 |
| Database | PostgreSQL 18.6 (Homebrew), localhost:5432 only, database `pid_tv2` |
| Frontend test | React 19.3.1, react-konva 19.3.2, Konva 10.9.0, Vite 8.3.5 (Node 24.18); Google Chrome via Playwright |
| Processes | 1 Uvicorn process (API), 1 Procrastinate worker process (`concurrency=1`, heartbeat every 5 s, stalled after 30 s) |
| Pipeline | A **stub** stands in for the AI: it renders the real page with PyMuPDF at 300 DPI, then (test mode only) succeeds with 200 synthetic items, raises, hangs or sleeps. The AI itself is tested in Technical Validation 1. |
| Test data | Synthetic PDFs for Q1–Q5; two real drawings (A3 `S2`, A1 `G2`) for Q6, local only; synthetic PNGs with the real canonical pixel sizes for Q7 |

### Code

| File | Role |
|---|---|
| `tv2app/config.py` | Settings from environment variables |
| `tv2app/db.py` | Tables: `user_session`, `drawing`, `item`, `change_log` (subset of the Phase 5 schema) |
| `tv2app/jobs.py` | Procrastinate app, `process_drawing` task, `Watchdog` time limit, stalled-job recovery (startup + every 10 s) |
| `tv2app/worker.py` | Worker entry point |
| `tv2app/api.py` | Cookie sessions, upload with transactional deferral, status, items, status edit with change log, retry, CSV/PDF export |
| `tests/` | Scenario tests Q1–Q5 (pytest) |
| `load_test.py` | Q6 |
| `browser_test/`, `browser_bench.py` | Q7 |

### Mechanisms under test

- **Transactional deferral (Q2):** the API inserts the drawing rows with SQLAlchemy and defers each job with `process_drawing.configure(connection=<the same psycopg connection>).defer(...)`. Both are committed or rolled back together.
- **Stalled jobs (Q3):** a job is stalled when its worker has sent no heartbeat for 30 s (`get_stalled_jobs`). The worker checks at startup and every 10 s, marks the drawing Failed ("worker stopped during processing") and closes the job as `failed`.
- **Time limit (Q4):** a synchronous Python step cannot be interrupted safely from another thread. A watchdog timer therefore marks the drawing Failed ("timed out") when the limit expires and ends the worker process (exit code 70). The exit happens even if marking the drawing fails (database down or drawing deleted); heartbeat recovery then marks it Failed after the restart. The process supervisor restarts it, and stalled-job recovery closes the job. For the test the limit is 10 s instead of 600 s.

## 4. Commands (clean checkout)

```bash
brew install postgresql@18
LC_ALL=en_US.UTF-8 pg_ctl -D /opt/homebrew/var/postgresql@18 -o "-c listen_addresses=localhost -p 5432" start
createdb pid_tv2
cd architecture_deliverable/Technical_Validation_2
uv sync
PYTHONPATH=. uv run procrastinate --app=tv2app.jobs.app schema --apply
PYTHONPATH=. uv run pytest tests -q -p no:cacheprovider        # Q1–Q5 -> results/tv2_scenarios.json
# Another database or result file: TV2_DB=<name> TV2_RESULTS_FILE=<file>.json (prefix the two commands above)
```

```bash
# Q6: A3 drawing S2 and A1 drawing G2 (IDs from the TV1 registry, local only); a real OCR process from TV1 is the AI load
PYTHONPATH=. uv run python load_test.py S2 G2 bash -c "cd ../Technical_Validation_1 && uv run python run_ocr.py rapid_mobile loadtest G2 G2"
# Q7: builds browser_test/ (npm install first) and drives Google Chrome with Playwright
(cd browser_test && npm install) && uv run python browser_bench.py
```

## 5. Results

### 5.1 Scenarios Q1–Q5 (`results/tv2_scenarios.json`)

`9 passed in 93.32s` (first run, no test was changed after it).

| Scenario | Observed | Result |
|---|---|---|
| Save and retrieve (Q1) | 2-page PDF → 2 drawings → both In review; 200 items per page in the database and returned by the API; Procrastinate job status `succeeded` | Pass |
| Status edit | Edit and change-log row written in one transaction; invalid status → 422 | Pass |
| Transactional deferral (Q2) | Upload of a 3-page PDF with a failure injected after the 3 jobs were deferred: drawings/jobs before = 3/4, after = 3/4. No orphan row; uploaded file removed | Pass |
| Invalid uploads | Not a PDF → 415; corrupt PDF → 422; 11 pages → 422; > 20 MB → 413. No drawing stored | Pass |
| Pipeline exception | Drawing Failed with the message after 0.26 s; still Failed 5 s later; Procrastinate `attempts` = 1 (no automatic retry); user Retry → In review | Pass |
| Hung step (Q4) | Limit 10 s: Processing → Failed "timed out" after **9.79 s**; worker exit code 70; after restart, job closed after **31.23 s** (heartbeat timeout) | Pass (gate: ≤ 40 s) |
| Worker killed with `kill -9` (Q3) | Restarted worker marked the drawing Failed "worker stopped during processing" **37.1 s** after restart; job status `failed` | Pass (gate: ≤ 120 s) |
| Other session (Q5) | Get, items, edit, retry, CSV export, PDF export → all **404**; list empty | Pass |
| Database stopped | API → **503**; after restart → 200 | Pass |

**Gate Q: passed.**

### 5.2 Export timing and interactive latency (Q6, `results/oq11_export_load.json`)

Setup: 1 Uvicorn process; drawings with 200 items each; exports requested through the API.

**Exports, no other load (10 runs each):**

| Export | p50 | p95 | Size |
|---|---|---|---|
| CSV, A3 drawing | 0.003 s | 0.004 s | 16.7 kB |
| CSV, A1 drawing | 0.003 s | 0.004 s | 16.7 kB |
| Annotated PDF, A3 drawing (S2, 1.5 MB original) | 0.117 s | 0.145 s | 1.57 MB |
| Annotated PDF, A1 drawing (G2, 0.19 MB original) | 0.115 s | 0.118 s | 0.23 MB |

**Interactive requests of 6 sessions** (list, drawing, items, status edit; 0.5–1.5 s think time; 60 s per condition):

| Condition | Requests | p50 | p95 | Max |
|---|---|---|---|---|
| Idle | 360 | 0.012 s | 0.018 s | 0.022 s |
| A real OCR process (RapidOCR on the A1 drawing) **and** a 7th client exporting the A1 annotated PDF continuously | 344 | 0.090 s | **0.236 s** | 0.313 s |
| The continuous A1 PDF exports in that window | 327 | 0.134 s | 0.288 s | 0.338 s |

**Gate X: passed** (interactive p95 0.236 s < 3 s; CSV and A3 annotated PDF ≤ 0.145 s < 3 s). No export came close to the 3 s target, so no export needed the separate "large/complex" class of NFR-15 in this test.

### 5.3 Browser canvas (Q7, `results/oq12_browser.json`)

Google Chrome 1600 × 1000 viewport, one page PNG in a react-konva `Image` plus 200 box outlines, 8 s scripted zoom (fit ↔ 100%) and pan. The PNGs are synthetic line drawings with the real canonical pixel sizes; decoded image memory depends on the pixel size, not on the drawing content.

| Image | Size | Mean fps | p95 frame | Renderer peak | GPU process peak | All Chrome processes |
|---|---|---|---|---|---|---|
| Overview (Phase 2 two-level display) | 4,096 × 2,894 (11.9 MP) | 88.5 | 9.3 ms | 0.33 GB | 0.21 GB | 1.11 GB |
| A3 at 300 DPI | 4,963 × 3,509 (17.4 MP) | 120 | 8.4 ms | 0.39 GB | 0.25 GB | 1.24 GB |
| A1 at 300 DPI | 9,933 × 7,017 (69.7 MP) | 120 | 8.6 ms | 0.72 GB | 0.38 GB | 1.94 GB |
| Extended A1 at 300 DPI (largest GT sheet) | 14,046 × 7,017 (98.6 MP) | 120 | 8.8 ms | 0.93 GB | 0.49 GB | 1.99 GB |

**Gate B: passed for every size** (renderer ≤ 0.93 GB ≤ 2 GB; ≥ 88 fps ≥ 30 fps). The first overview run includes one 858 ms warm-up frame.

### 5.4 Re-run after the external review (`results/tv2_scenarios_rerun_2026-10-27.json`)

An external code review on 2026-10-27 found two defects. Both were fixed, and the scenarios were run again:

- **Fresh database:** the test fixture emptied the application tables before the API had created them, so the documented clean-checkout run failed on a new database. The fixture now creates the tables first. The re-run used a brand-new database (`pid_tv2_fresh`) following Section 4.
- **Watchdog:** if marking the drawing Failed raised an error (database down or drawing deleted), the worker process was never ended, and a hung pipeline kept the only worker busy. The exit now always happens (`tv2app/jobs.py`), and a new test (`test_watchdog_exits_even_if_status_update_fails`) checks it.

Result: **10 of 10 tests passed** (the 9 original scenarios and the new watchdog test) in 97 s. The original measurements in `tv2_scenarios.json` are kept unchanged.

## 6. Limitations

- The AI pipeline is replaced by a stub, so Q1–Q5 test the integration and failure handling, not AI behaviour or AI timing (TV1).
- Single run of each scenario on one machine; timings for stalled-job detection depend on the 30 s heartbeat timeout and the 10 s recovery interval chosen here.
- The time-limit mechanism ends the whole worker process; with one job per worker (ADR-005) no other job is lost, but it relies on a process supervisor (Phase 6) to restart the worker.
- Q6 used 200 items per drawing (Phase 3 expects 50–300) and one Uvicorn process on this laptop; a page with many more items, or a slower machine, was not tested.
- Q7 ran on this Mac's Chrome with a synthetic image. The real PNGs of scanned drawings are larger files (scan noise), which affects download time, not decoded memory. Classmates' laptops and other browsers (NFR-14) were not tested.

## 7. Design implications

| Decision | Implication |
|---|---|
| ADR-001 / ADR-002 / ADR-003 / ADR-004 / ADR-014 | Confirmed: the selected stack works together on Python 3.13 with synchronous tasks. |
| OQ15 (atomic upload) | Closed: defer through the request's own database connection (`configure(connection=...)`). |
| OQ9 (crash recovery) | Closed: heartbeat-based stalled-job detection at worker start and every 10 s; the drawing becomes Failed within about 30–40 s. |
| OQ10 (time limit) | Closed: per-drawing watchdog → drawing Failed "timed out" → worker process exits and is restarted by the supervisor (Phase 6 must provide one). Stage time budgets (Phase 3 §3.2) remain the first line of defence. |
| ADR-008 (session isolation) | Confirmed for the tested routes: 404 for other sessions' resources. |
| ADR-012 / NFR-02 / NFR-15 / OQ11 | Synchronous export confirmed; one Uvicorn process is enough for 6 sessions. Proposed: NFR-15's separate class is not needed for current page sizes; all exports stay under the 3 s target (re-measure if pages exceed 300 items). |
| ADR-006 / ADR-010 / OQ12 | The single full-resolution PNG is sufficient up to 98.6 MP in Chrome on this Mac; the tile-pyramid fallback is not needed now and stays documented as the fallback for weaker client machines. |
