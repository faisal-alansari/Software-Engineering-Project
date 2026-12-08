# Phase 6 Specification — Deployment, Security & Lifecycle

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 6 of 8 (New Architecture Checklist): Deployment, Security & Lifecycle only
**Status:** Approved by the project owner on 2026-10-27, including the assistant's proposals P6-D12 to P6-D18.
**Not decided here:** test cases, the evaluation metrics and the study protocol (Phase 7); all diagrams (Phase 8).

## Context

Phases 1–5 fixed what the system does, how it is built, its AI pipeline, its interfaces and its data. Phase 4 measured how it behaves. Phase 6 specifies how the system runs on the owner's laptop, how it is set up and started, how it recovers from failures, how it is secured and monitored, and how code and AI behaviour are changed, released and rolled back. This covers rubric F (deployment), G (DevOps/MLOps) and H (reliability, security, observability).

The following are referred to rather than repeated:
- deployment constraints (A.8)
- process model (ADR-001, ADR-005: one API process and one worker)
- session isolation (B.5)
- job time limit and crash recovery (B.4, validated in TV2)
- API contract, timeouts and retries (C.2)
- transactions (E.4)
- retention (E.5)
- data versioning (E.6)
- sensitive-data handling (E.7)

The proposal's environment plan (§7), MLOps plan (§9) and monitoring plan (§10) are kept and made concrete.

**Measured facts used (not re-run):**

| Fact | Value | Source |
|---|---|---|
| Time per A3 page | 0.55–0.76 min | TV1 |
| Time per A1 page | 1.27 min | TV1 |
| Peak worker memory | 4.4 GB (1.1 GB after model loading) | TV1 |
| Slowdown with two workers | 1.6 × | TV1 |
| Interactive p95 with 6 sessions under AI and export load | 0.236 s | TV2 |
| Export time | ≤ 0.15 s | TV2 |
| Crashed-worker detection | 37 s after restart | TV2 |

**Checked read-only on 2026-10-27:**
- FileVault full-disk encryption is **on** (`fdesetup status`).
- The GitHub repository `faisal-alansari/Software-Engineering-Project` is **private**.

No new experiments are run (owner decision, Phase 4), and the application is not implemented yet. Every procedure below is a specification. The clean-checkout setup test (Section 3.6) is a planned acceptance test, not a result.

---

## 1. Decisions Taken in Phase 6

| # | Decision | By |
|---|---|---|
| P6-D1 | **supervisord** starts the API and the worker, restarts them when they stop, and captures their output | Owner |
| P6-D2 | **PostgreSQL 18 from Homebrew** on the host, listening on localhost only, as validated in TV2. No Docker. | Owner |
| P6-D3 | **Plain HTTP** between the browsers and the laptop. No TLS. The risk is accepted (Section 5.3). | Owner |
| P6-D4 | Multi-user tests and the demo use the **university Wi-Fi** | Owner |
| P6-D5 | The system is reachable from the network **only during supervised sessions**. At all other times it listens on localhost only. | Owner |
| P6-D6 | **No backup of session data.** Code and configuration are kept on private GitHub, model weights can be downloaded again, and the owner keeps the exemplars and evaluation data. A database dump is taken before every schema migration, for rollback. | Owner |
| P6-D7 | **Scope change: one single-page PDF per user at a time.** All of the owner's drawings are single-page PDFs. | Owner |
| P6-D8 | **Structured JSON logs, a local metrics file and an operator summary command.** No Prometheus or Grafana. | Owner |
| P6-D9 | **Continuous integration on GitHub Actions** for linting and for unit, API and database tests, with AI outputs mocked and no drawings or models. AI and evaluation tests run only on the laptop. | Owner |
| P6-D10 | **Experiment tracking:** one JSON record per run in `experiments/`, committed to Git, containing metrics only | Owner |
| P6-D11 | **Release gate:** all tests pass; any change to a model, threshold, rule or configuration is re-evaluated on the held-out set, with no drop in correctly assisted cases and no rise in false Excludes; a demo smoke test passes; the owner approves. **Rollback:** the previous Git tag, its configuration and the database dump. | Owner |
| P6-D12 | One port (8000) serves the API and the built web UI through FastAPI, so there is one origin and no CORS. PostgreSQL uses 5432 on localhost only. | Assistant proposal, approved by owner |
| P6-D13 | Every write request must carry the header `X-Requested-With: pid-ui`, and its `Origin` must match the server, otherwise 403 `csrf_rejected` (closes OQ23) | Assistant proposal, approved by owner |
| P6-D14 | One Uvicorn process. TV2 showed it is enough for 6 sessions. | Assistant proposal, approved by owner |
| P6-D15 | `/health` checks the database and the worker heartbeat | Assistant proposal, approved by owner |
| P6-D16 | Logs are kept for 7 days with daily rotation (same as data retention) and contain IDs, timings and error codes only | Assistant proposal, approved by owner |
| P6-D17 | An operator command-line tool, `pid-admin`, provides status, metrics, session deletion, model checks and database dumps (closes OQ27) | Assistant proposal, approved by owner |
| P6-D18 | Three environments (development, testing, demo), each with its own `.env`, database and data folder. The demo runs from a separate Git worktree at the release tag. | Assistant proposal, approved by owner |

**P6-D7 in detail.** An upload contains exactly one PDF with exactly one page.
- A multi-page PDF is rejected with 422 `too_many_pages`.
- A second upload while the session still has a drawing Queued or Processing is rejected with the new code **409 `upload_in_progress`**.

This amends Phase 1 FR-01 (was: up to 5 files with up to 10 pages each), Phase 2 / report B.4 and Phase 5 / report C.2–C.3 (Section 8).

---

## 2. Runtime Topology

### 2.1 Host, processes and ports

| Element | Specification |
|---|---|
| Host | MacBook Pro, Apple M4 Max (14 CPU cores, integrated GPU used through Metal Performance Shaders), 36 GB unified memory, macOS 15, FileVault on |
| Containers | **None.** The worker needs the Apple GPU (MPS), which Docker on macOS cannot use. PostgreSQL runs as validated in TV2 without Docker (ADR-024). |
| Process manager | supervisord (ADR-023), installed as a uv tool, started by the operator |
| Network | University Wi-Fi during supervised sessions; localhost only otherwise (ADR-025) |

| Process | Started by | Command (summary) | Listens on | Talks to |
|---|---|---|---|---|
| PostgreSQL 18 | Homebrew service (`brew services start postgresql@18`) | – | `127.0.0.1:5432` | – |
| API (C2) + web UI files (C1) | supervisord program `api` | `uvicorn pid.api:app --host $PID_BIND_HOST --port 8000 --workers 1` | `127.0.0.1:8000`, or `<Wi-Fi IP>:8000` during a supervised session | PostgreSQL (SQL), file store (file I/O) |
| Worker (C4 with C5) | supervisord program `worker` | `procrastinate --app pid.jobs.app worker --queues drawings,maintenance --concurrency 1` | No port | PostgreSQL (SQL, LISTEN/NOTIFY), file store, model files |
| supervisord | Operator (`make up`) | `supervisord -c deploy/supervisord.<env>.conf` | Unix socket only, no network port | – |

| Connection | Protocol | Port | Reachable from |
|---|---|---|---|
| Browser → API | HTTP/1.1, REST/JSON, multipart | 8000 | Wi-Fi clients during supervised sessions; the laptop always |
| API, worker → PostgreSQL | PostgreSQL protocol (psycopg 3) | 5432 | The laptop only |
| API, worker → files | Local file I/O | – | – |
| Operator → supervisord | Unix socket (`supervisorctl`) | – | The laptop only |

The built UI (Vite `dist/`) is served by FastAPI as static files on the same origin as the API (closes OQ24). The macOS application firewall stays on and allows incoming connections only for the Python interpreter that runs Uvicorn.

### 2.2 supervisord programs

| Setting | `api` | `worker` |
|---|---|---|
| `autostart` / `autorestart` | true / true | true / true |
| `startsecs` | 3 | 20 (models load in about 11 s) |
| `stopwaitsecs` | 10 | 30 (a running page is lost and marked Failed by heartbeat recovery after restart) |
| Exit codes | Any exit → restart | Any exit, including the watchdog's exit code 70 → restart |
| `priority` (start order) | 20 | 10 |
| Output | `logs/<env>/api.out.log`, rotated | `logs/<env>/worker.out.log`, rotated |

### 2.3 Resource budget

| Process | CPU / GPU | Memory | Source |
|---|---|---|---|
| Worker | CPU (OCR on ONNX Runtime) + GPU via MPS (RF-DETR, OWLv2) | 1.1 GB idle after loading, 4.4 GB peak | Measured (TV1) |
| API (Uvicorn) | CPU, one process | About 0.3–0.5 GB | *Estimate* |
| PostgreSQL | CPU | About 0.2–0.5 GB with default settings | *Estimate* |
| supervisord | Negligible | < 50 MB | *Estimate* |
| **Total for the system** | | **About 5.5 GB peak** | Measured worker + estimates |
| Limit | | Peak AI memory ≤ 24 GB of 36 GB (NFR-12) | – |

The large headroom is why one worker is chosen for speed reasons, not memory reasons: two workers would fit in memory but slow each page by 1.6 × (ADR-005, TV1).

### 2.4 Storage

| Folder | Contents | Size |
|---|---|---|
| `<data_root>/sessions/` | Raw, processed and output files (E.1) | Per page: original 0.2–1.5 MB and export 0.2–1.6 MB (measured, TV2); canonical PNG about 5–30 MB and overview about 1–3 MB (*estimate*). With 6 users the total is far below 10 GB. |
| `<models_root>` | RF-DETR checkpoint (128 MB), OWLv2 base, RapidOCR mobile models, `models_manifest.json` | About 1 GB (*estimate*) |
| `<exemplars_root>` | Exemplar crops (confidential; manifest in Git) | A few MB |
| `<eval_root>` | Evaluation drawing pairs (confidential) | Owner's copies |
| `logs/<env>/` | JSON logs and metrics files (7 days) | Small |
| PostgreSQL data | Homebrew default data folder | Small |

All folders are on the laptop's internal FileVault-encrypted disk. None of the confidential folders is inside the Git repository; `.gitignore` excludes them as a safety net.

---

## 3. Configuration, Setup and Environments

### 3.1 Configuration

**Behaviour-changing configuration** (thresholds, render DPI rule, stage switches, time budgets, model identifiers and revisions, exemplar manifest hash, rule-set version, upload limits) lives in versioned YAML files in Git (C8, E.6).

**Environment-specific values** come from a `.env` file per environment. Only `.env.example` is committed.

| Variable | Example | Purpose |
|---|---|---|
| `PID_ENV` | `dev` / `test` / `demo` | Selects the YAML profile and log folder |
| `DATABASE_URL` | `postgresql://pid:***@127.0.0.1:5432/pid_demo` | Database connection (the password is the only secret) |
| `PID_DATA_ROOT` | `~/pid-data/demo` | Session files |
| `PID_MODELS_ROOT`, `PID_EXEMPLARS_ROOT`, `PID_EVAL_ROOT` | `~/pid-models`, … | Reference and evaluation data |
| `PID_BIND_HOST` | `127.0.0.1` | Changed only by `make demo-open` |
| `PID_LOG_DIR` | `logs/demo` | Logs and metrics |
| `HF_HUB_OFFLINE` | `1` | No model download while running (NFR-07) |

At start, each process validates its configuration and checks that the model files match their SHA-256 hashes. If anything is wrong, it exits with a clear message, and supervisord shows the program as failed (C8).

### 3.2 Environments

| | Development | Testing | Demo (production) |
|---|---|---|---|
| Purpose | Coding, debugging, experiments | Automated, integration, performance and evaluation runs | Supervised multi-user sessions and the final demonstration |
| Code | Working tree | Branch or candidate commit | Separate Git worktree checked out at a `demo-vX.Y` tag |
| Database | `pid_dev` | `pid_test` (re-created for each test run) | `pid_demo` |
| Data folder | `~/pid-data/dev` | Temporary folder per run | `~/pid-data/demo` |
| Network | localhost | localhost | localhost; Wi-Fi only during supervised sessions |
| Drawings | Rule-development and unmarked pairs | Synthetic drawings in CI; rule-development and held-out pairs locally | Drawings provided by the owner for the session |

All three use the same PostgreSQL server (separate databases) and the same model files (read-only). They are never run as API servers at the same time on port 8000; development uses port 8001 when the demo is running.

### 3.3 Setup from a clean checkout

1. Prerequisites: macOS on Apple silicon, Homebrew, `brew install postgresql@18 uv node@24`.
2. `brew services start postgresql@18`; create the role and the three databases (`deploy/create_databases.sql`).
3. `git clone` the private repository; copy `.env.example` to `.env.dev` / `.env.demo` and set the values.
4. `uv sync --group ai` (Python 3.13, exact versions from `uv.lock`).
5. `npm ci && npm run build` in `frontend/` (exact versions from `package-lock.json`).
6. `uv run alembic upgrade head`. This applies the application schema and the Procrastinate schema.
7. `uv run pid-admin download-models`. This downloads the pinned revisions once and verifies their SHA-256 against `models_manifest.json`.
8. Copy the exemplar crops to `PID_EXEMPLARS_ROOT`; `uv run pid-admin check-models` verifies them against the exemplar manifest.
9. `make up ENV=dev`, which starts supervisord.
10. `curl http://127.0.0.1:8000/api/v1/health` returns 200.

### 3.4 Startup order and health gates

| Order | Step | Gate before the next step |
|---|---|---|
| 1 | PostgreSQL (Homebrew service) | `pg_isready` succeeds |
| 2 | Database dump (only if migrations are pending), then `alembic upgrade head` | Migration exits 0 |
| 3 | `pid-admin check-models` | All hashes match |
| 4 | Worker (supervisord priority 10) | Running for 20 s; heartbeat row present |
| 5 | API (priority 20) | Running for 3 s |
| 6 | `GET /api/v1/health` | 200 |

`make up` runs steps 1–3 and then starts supervisord. If any gate fails, it stops with the failing step's message.

**`/health` (P6-D15).** Returns 200 `{"status": "ok", "database": "ok", "worker": "ok"}` when both of these hold; otherwise 503 with the failing part named:
- the database answers `SELECT 1` within 2 s
- a worker heartbeat in `procrastinate_workers` is less than 30 s old

It needs no session cookie and reveals no data.

### 3.5 Supervised-session runbook

| When | Step |
|---|---|
| Day before | Check that devices on the university Wi-Fi can reach each other: from a phone, open `http://<laptop IP>:8000/api/v1/health` while `demo-open` runs. If the Wi-Fi blocks device-to-device connections (client isolation), the session cannot run on it, and the fallback is a phone hotspot (OQ29). |
| Before | Charger connected; `make up ENV=demo`; `pid-admin status`; `make demo-open` (binds to the current Wi-Fi IP, starts `caffeinate -dims` so the laptop does not sleep, prints the URL to share) |
| During | `pid-admin metrics --watch` in a terminal: active sessions, queue, latency, memory, failures |
| After | `make demo-close` (binds back to localhost, stops `caffeinate`); `pid-admin purge-all` if the session's drawings should not stay for the 7-day period |

### 3.6 Planned acceptance test for setup (NFR-11)

On the laptop, a fresh clone into a new folder with new databases, following Section 3.3 only. Pass: `/health` returns 200, the test suite passes, and one rule-development drawing goes from upload to export. This validates ADR-013 and NFR-11 once the application exists. It has **not** been run.

---

## 4. Reliability and Scalability

### 4.1 Workload assumptions

| Assumption | Value | Source |
|---|---|---|
| Users | 6 at once in tests and the demo; designed for 10 | NFR-01 |
| Upload | One single-page PDF per user at a time | P6-D7 |
| Pages waiting | At most one per session, so at most 6 (10 at the design limit) | P6-D7 |
| AI time per page | 0.55–0.76 min (A3), 1.27 min (A1) | TV1 |
| Interactive requests | Polling every 2 s per active user plus review edits | ADR-007 |

### 4.2 Bottleneck and capacity

The single worker is the bottleneck. Interactive requests are not: p95 was 0.236 s with 6 sessions under AI and export load (TV2).

| Load | Worst-case wait for the last page in the queue |
|---|---|
| 6 users, A3 pages | 6 × 0.76 min ≈ **4.6 min** (calculated from measurements) |
| 6 users, A1 pages | 6 × 1.27 min ≈ **7.6 min** (calculated) |
| 10 users, A1 pages | 10 × 1.27 min ≈ **12.7 min** (calculated) |

With one job per session, plain first-in-first-out order is already fair. The Phase 2 turn-taking priority is no longer needed (Section 8).

**Concurrency limits:**
- 1 worker process running one job at a time (ADR-005)
- 1 Uvicorn process (P6-D14)
- a database connection pool of 10 + 10 overflow connections for the API (as in TV2)
- one waiting page per session (P6-D7)

**Beyond 10 users.** The next step would be a second worker process. Memory allows it (2 × 4.4 GB), but each page would take about 1.6 × longer, so throughput rises only about 1.25 × (calculated from TV1). Beyond that, the laptop itself is the limit. This is accepted for a one-laptop prototype.

### 4.3 Failure detection and recovery

| Failure | Detected by | Automatic action | Operator action | Data effect |
|---|---|---|---|---|
| API process crashes | supervisord | Restart within seconds | Check `api.out.log` | None; clients see a failed request and retry GETs (C.2) |
| Worker crashes | supervisord; heartbeat recovery at restart | Restart; the interrupted drawing is marked Failed (37 s in TV2) | – | The user retries the drawing (FR-21) |
| Page exceeds the 10-minute limit | Watchdog | Drawing Failed "timed out"; worker exits; supervisord restarts it | Investigate if repeated | The user retries or reviews manually |
| PostgreSQL stops | `/health`; API errors | API returns 503; worker waits and reconnects | `brew services restart postgresql@18` | Nothing committed is lost; in-flight edits are rolled back |
| Disk nearly full | Metrics sampler (< 10 GB free) | Warning in `pid-admin metrics` | `pid-admin purge-all` or free space | Uploads fail cleanly if the disk is full (nothing partial stored, E.4) |
| Laptop sleeps or reboots | Runbook (`caffeinate`); `pid-admin status` | After reboot, nothing starts until the operator runs `make up` | `make up ENV=demo` | A page interrupted by a reboot is marked Failed at worker start; a long sleep during a job can trigger the watchdog |
| Wi-Fi drops or the laptop's IP changes | Clients cannot connect | – | `make demo-open` again (new IP), share the new URL | None; session cookies stay valid |
| Invalid configuration or model file | Start-up check | Process refuses to start; supervisord shows it as failed | Fix the configuration or re-download the model | None |

Consistency between the database and files after any of these failures is guaranteed by the transaction and file rules in E.4.

### 4.4 Backup and restore (P6-D6)

| What | Backup | Restore |
|---|---|---|
| Session data (drawings, items, exports) | **None**, by design. It is temporary (7-day retention), the originals are the owner's own copies, and a backup would keep confidential data beyond the retention rule. | Users upload the drawing again. |
| Code, configuration, rules, manifests, experiment records | Private GitHub repository | `git clone` / checkout of a tag |
| Database before a schema migration | `pid-admin db-dump` (`pg_dump -Fc`) to `~/pid-backups/<env>/<timestamp>.dump`. Only the latest 3 dumps are kept, and none older than 7 days. | `pg_restore --clean` into the same database, together with the matching code tag (Section 6.3) |
| Model weights | Not backed up; public and pinned | `pid-admin download-models` |
| Exemplars and evaluation drawings | The owner's own copies, outside the system | Copy back |

---

## 5. Security

### 5.1 Trust boundaries

| Boundary | Between | Trust | Controls |
|---|---|---|---|
| B1 Network | Browsers on the university Wi-Fi ↔ API | Untrusted network and clients | Network access only during supervised sessions; session isolation; CSRF check; input and file validation; no stack traces in errors |
| B2 Local services | API and worker ↔ PostgreSQL, file store, supervisord | Trusted (same laptop, same user) | Listening on localhost or a Unix socket only; database password in `.env` |
| B3 AI output | AI pipeline ↔ the rest of the system | Untrusted data | Pydantic validation, fixed patterns only, never executed, uncertain → Review (D.6, E.7) |
| B4 Source control | Laptop ↔ GitHub | Trusted service, but no confidential data allowed | Private repository; drawings, crops and models never committed; CI uses synthetic data only |

### 5.2 Authentication and authorisation

- There are no accounts, by scope (A.2): an anonymous session per browser (ADR-008).
- Authorisation is ownership. Every resource is reachable only through its own session; others get 404 (B.5, C.2).
- The operator acts through `pid-admin` on the laptop itself, not through the web API.

**CSRF (P6-D13).** Every POST, PATCH and DELETE request must carry `X-Requested-With: pid-ui`, which the UI always sends, and its `Origin` header must equal the server's own origin. Otherwise the API returns 403 `csrf_rejected`. A page on another site cannot set this header on a cross-site request without a CORS preflight, which the API never approves.

### 5.3 Network exposure and accepted risk (P6-D3, P6-D5)

- Outside supervised sessions, the API listens on `127.0.0.1` only, so other devices cannot reach it.
- During a session, it listens on the laptop's Wi-Fi address, port 8000.

**Accepted risk (owner decision).** During a session:
- anyone on the university Wi-Fi who learns the address can open the site and use it as a new anonymous session (but cannot see other sessions' data)
- because traffic is unencrypted HTTP, someone on the same network could read drawings, results and session cookies in transit

The session cookie cannot be marked `Secure`, because there is no HTTPS (amends ADR-008). Mitigations:
- sessions are short and supervised
- the binding is closed afterwards
- data can be purged immediately after the session

HTTPS with a self-signed certificate is the documented upgrade path. It would require only a certificate file and two Uvicorn options.

### 5.4 Input validation

- Upload checks (C.2, E.2): one PDF, `%PDF-` signature, opens in PyMuPDF, one page, ≤ 20 MB. The original file name is never used in a path.
- Request bodies are validated by Pydantic, and unknown fields are rejected.
- Boxes are checked against the image size, and KKS text is length-limited and always displayed as text.
- PyMuPDF opens untrusted PDFs only in the worker and the export code. It is kept at the pinned version, and updates go through the release gate.

### 5.5 Secrets and data at rest

| Item | Handling |
|---|---|
| Database password | In `.env.<env>` only (not committed); `.env.example` documents the variable |
| Session tokens | Only the SHA-256 hash is stored (ADR-008) |
| Confidential files | On the FileVault-encrypted disk, outside Git, in per-session UUID folders (E.1, E.7) |
| Logs | IDs, timings and error codes only; no file names, KKS values or images (P6-D16) |
| Model downloads | Only at setup, pinned by revision and SHA-256; offline while running (`HF_HUB_OFFLINE=1`) |
| Dependencies | Exact versions in `uv.lock` and `package-lock.json`; updated only through the release process |

---

## 6. Observability

### 6.1 What is collected and where

| Data | How | Where | Retention |
|---|---|---|---|
| Request log | Middleware writes one JSON line per request: time, request ID, method, route template (no IDs in the route), status, duration in ms, error code | `logs/<env>/api.jsonl` | 7 days, daily rotation |
| Job metrics | Already stored per run: queued, start and end times, timings per step, skipped steps, status, error, version set (E.3) | `pipeline_run`, `drawing_event` | With the session (E.5) |
| Worker log | One JSON line per job and per pipeline step: drawing ID, step, duration, outcome | `logs/<env>/worker.jsonl` | 7 days |
| Resource samples | Every 10 s, from the worker: CPU % and memory (RSS) of the API, worker and PostgreSQL processes, free disk, queue length (Queued / Processing), active sessions in the last 5 min | `logs/<env>/metrics.jsonl` | 7 days |
| AI output signals | Computed by `pid-admin metrics` from the database: Review rate, low-confidence rate, correction rate, Exclude→Include corrections, share of Include / Exclude / Review | Database (computed) | – |
| Process state | supervisord status, restart counts | `supervisorctl status` | – |

Logs use Python's standard `logging` with a JSON formatter and a timed rotating file handler, so no extra service is needed. Resource samples use `psutil`.

### 6.2 Thresholds and actions

`pid-admin metrics` shows each value against its threshold for the last 15 minutes (or the whole session).

| Signal | Threshold | Action |
|---|---|---|
| Interactive request latency | p95 > 3 s (NFR-02) | Check the worker's CPU use and export frequency; if it persists, consider a second Uvicorn process (ADR-012 fallback) |
| Queue wait (Queued → Processing) | > 10 min | Check the worker status and heartbeat; restart it if stalled |
| Time per page | > 3 min (A3) or > 7 min (A1) (NFR-03) | Check which pipeline step is slow (`pipeline_run.timings`) |
| Peak memory | Worker > 24 GB (NFR-12), or < 4 GB of system memory free | Stop new uploads (close the binding) and investigate |
| Failed drawings | > 20% of drawings in a session, or 3 in a row | Read the error codes; check the models and configuration |
| Worker heartbeat | Older than 30 s | supervisord should already restart it; otherwise restart manually |
| Free disk | < 10 GB | `pid-admin purge-all` or free space |
| API or worker restarts | > 2 in a session | Read the process logs |
| Review rate or correction rate | Clearly higher than in the last held-out evaluation | Possible data drift or a regression: investigate and fix through the release process (Section 7.2). Classmates' corrections are never used as accuracy labels (A.7). |

---

## 7. DevOps and MLOps

### 7.1 DevOps: software changes and releases

| Area | Tool and responsibility |
|---|---|
| Source control | **Git** on the private GitHub repository. `main` holds released and approved work; feature branches are merged after CI passes. Tags `demo-vX.Y` mark releases. |
| Dependencies and builds | **uv** with `uv.lock` (Python 3.13); **npm** with `package-lock.json`; **Vite** builds the UI. Build artifacts are the lock files and the built UI (`frontend/dist/`), rebuilt from the tag at release. |
| Database changes | **Alembic** revisions, each with an upgrade and a downgrade step; a database dump before every upgrade (Section 4.4) |
| Code quality | **ruff** (lint and format) and **mypy** for Python; ESLint and the TypeScript compiler for the UI |
| Automated tests | **pytest**: unit tests (rule engine, state machine, coordinate conversion, export rules); API and database tests against a real PostgreSQL; cross-session isolation tests; failure tests (job errors, time-out, database down). Test plan in Phase 7. |
| Continuous integration | **GitHub Actions** on every push and pull request: ruff, mypy, pytest with a PostgreSQL 18 service container, UI lint and build. AI outputs are mocked, and only synthetic PDFs are used. No drawings, crops or models leave the laptop. |
| Local-only checks | AI pipeline smoke test on rule-development drawings, held-out evaluation, performance and multi-user tests (they need confidential data, the GPU and the model files) |
| Process management | **supervisord** (Section 2.2) |
| Operations | **`pid-admin`**: `status`, `metrics`, `delete-session <id>`, `purge-all`, `check-models`, `download-models`, `db-dump` |

**Release flow:**
1. Change on a feature branch.
2. CI passes.
3. Merge to `main`.
4. Run the local AI tests and, where the change affects AI behaviour, the held-out evaluation in the testing environment.
5. Pass the release gate (P6-D11).
6. Tag `demo-vX.Y`.
7. Check out the tag in the demo worktree, back up the database, migrate, run `make up ENV=demo` and run the smoke test.

**Release gate (P6-D11):**

| Check | Required for |
|---|---|
| CI green and all local tests pass | Every release |
| Held-out evaluation: correctly assisted cases not lower and false-Exclude rate not higher than the current release (metrics defined in Phase 7) | Any change to a model, exemplar library, threshold, configuration, preprocessing or rule set |
| Time per page and peak memory within NFR-03 and NFR-12 | Any change to the AI pipeline |
| Demo smoke test: upload → process → review → approve → export with one drawing, plus `/health` | Every release |
| Owner's approval, recorded in the release notes (tag message) | Every release |

**Rollback:**
1. Stop the demo (`make down`).
2. Check out the previous tag in the demo worktree; its configuration, rule set and model manifest come with it.
3. If the schema changed, restore the pre-migration dump (or run the Alembic downgrade).
4. Restart.

Because the model weights are pinned by revision and kept in the shared model folder, the previous release's models are still present.

### 7.2 MLOps: AI behaviour changes

Even without training (ADR-015), the system's behaviour depends on versioned artifacts:

| Artifact | Version identity | Stored |
|---|---|---|
| Detector and OWLv2 models, OCR models | Repository + revision + SHA-256 in `models_manifest.json` | Manifest in Git; files in `<models_root>` |
| Exemplar library | Hash of the exemplar manifest (`exemplars_v1-…`) | Manifest in Git; crops outside Git |
| Thresholds, preprocessing, stage switches, time budgets | Configuration version (hash of the YAML) | Git |
| Rule set | Rule-set version | Git (C3) |
| Evaluation sets | `eval_set_v1`, … as a manifest of drawing IDs and the tuning / held-out split, without drawings | Manifest in Git |
| Result of each pipeline run | `version_set` row (E.6) | Database |

**Experiment tracking (P6-D10).** Every evaluation or comparison run writes one JSON file `experiments/<date>_<name>.json` with:
- purpose (what changed and why)
- Git commit
- version set
- evaluation-set version
- configuration
- metrics (Phase 7)
- time per page and peak memory
- conclusion

This is the format already used in Technical Validation 1 (`results/*.json`). Only numbers and drawing IDs are recorded (P4-D5).

**AI change process:**
1. A change is made as a candidate (new model revision, exemplar library, threshold, rule-set version, or a different Stage 3 method after the instructor discussion).
2. Its configuration and manifest changes go through Git.
3. It is evaluated on the held-out set with the same harness (C9) and recorded in `experiments/`.
4. It is compared with the current release.
5. It is released only through the release gate.
6. The three-approach comparison (D.8) is re-run when the rule set or Stage 3 changes.

**Monitoring feedback.** The AI output signals in Section 6.2 (Review rate, correction rate, failure rate) flag possible drift on new drawing styles. They trigger an investigation and a candidate change, never an automatic change.

**DevOps and MLOps compared:**
- DevOps releases software: code, schema, UI. It is checked by tests.
- MLOps releases AI behaviour: models, exemplars, thresholds, rules. It is checked by evaluation on held-out data.
- Both meet in the same release gate and the same Git tag, so one tag identifies both.

---

## 8. Amendments to Earlier Phases

| Item | Before | After | Reason |
|---|---|---|---|
| FR-01 (Phase 1, report A.4) | Up to 5 files at once; ≤ 20 MB and ≤ 10 pages per file | One PDF per upload, exactly one page, ≤ 20 MB. A new upload is accepted only when the session has no drawing Queued or Processing. | P6-D7: all drawings are single-page; shorter shared queue |
| Scope (report A.2) | Upload of scanned P&ID PDFs, including several files at once | Upload of single-page scanned P&ID PDFs, one at a time per user | P6-D7 |
| Queue order (Phase 2 §2, report B.4) | Turn-taking by decreasing priority per session; capacity note for 50 pages per upload | First-in-first-out; one job per session at a time; capacity per Section 4.2 | P6-D7 makes the priorities unnecessary |
| E1 upload contract (Phase 5, report C.2/C.3) | `files` repeated 1–5 times; codes `too_many_files`, `too_many_pages` | One `file`; `too_many_pages` for more than one page; **new 409 `upload_in_progress`**; `too_many_files` for more than one file | P6-D7 |
| CSRF (report C.2) | Not specified | New 403 `csrf_rejected` (P6-D13) | OQ23 |
| ADR-008 (sessions) | `HttpOnly; SameSite=Lax` cookie | Unchanged; the cookie cannot be `Secure` because of plain HTTP (P6-D3) | Accepted risk |
| Health endpoint E22 | Database check; worker check "in Section F" | Database and worker heartbeat (P6-D15) | Phase 6 |

## 9. Architecture Decision Records

**ADR-023 — supervisord for process management.**
- *Decision:* supervisord runs the API and the worker with automatic restart, start order and log capture, using one configuration per environment.
- *Alternatives:*
  - macOS launchd: built in and starts at boot, but one plist per process and harder log handling
  - a start script without restart: a worker that ends after a time-out would stay down
  - Docker Compose: cannot use the GPU
- *Trade-offs:* one more small tool. It does not start at boot, so `make up` is part of the runbook.
- *Validation:* the TV2 watchdog design needs a restarting supervisor. The restart after exit code 70 is checked in the Phase 7 failure tests.

**ADR-024 — PostgreSQL from Homebrew, no containers.**
- *Decision:* PostgreSQL 18 as a Homebrew service on localhost:5432; all processes run directly on macOS.
- *Alternatives:* PostgreSQL in Docker (slightly more reproducible, but adds Docker Desktop's memory and start-up time); everything in containers (the worker cannot use MPS in Docker on macOS).
- *Trade-offs:* setup depends on Homebrew. The clean-checkout procedure (Section 3.3) documents it.
- *Validation:* TV2 ran on PostgreSQL 18.6 from Homebrew.

**ADR-025 — Plain HTTP on the LAN, network access only during supervised sessions, CSRF header check.**
- *Decision:* Uvicorn serves HTTP. It listens on the Wi-Fi address only while a supervised session runs, and on localhost otherwise. Write requests need the custom header and a matching origin.
- *Alternatives:*
  - HTTPS with a self-signed certificate: encrypted, with one browser warning per device
  - HTTPS with a locally trusted CA: no warnings, but a CA install on every device
  - an IP allowlist
  - no restriction
- *Trade-offs:* simplest for a short supervised demo. During a session, traffic on the shared Wi-Fi is readable and the site is reachable by others on the network (accepted risk, Section 5.3). HTTPS remains a small upgrade.
- *Validation:* the runbook's reachability check; the CSRF and isolation tests in Phase 7.

**ADR-026 — No session-data backups; database dump before migrations.**
- *Decision:* session data is not backed up. A database dump is taken before every schema migration and kept for at most 7 days (latest 3).
- *Alternatives:* a nightly backup with 7-day rotation to an external disk. It would allow recovery after a disk failure, but it keeps deleted confidential data for up to 7 more days and needs an encrypted disk.
- *Trade-offs:* a disk failure loses current session work. That is acceptable, because users can upload again and the originals are the owner's.
- *Validation:* the restore procedure is part of the rollback test before the first demo release.

**ADR-027 — JSON logs, a metrics sampler and an operator command.**
- *Decision:* standard Python logging in JSON lines, a 10-second resource sampler to a JSONL file, job metrics from the database, and `pid-admin metrics` comparing values with thresholds.
- *Alternatives:* Prometheus + Grafana (live dashboards and alerts, but two more services); plain-text logs only (no thresholds or summaries).
- *Trade-offs:* no live dashboard or push alerts. The operator watches `pid-admin metrics --watch` during sessions.
- *Validation:* the Phase 7 performance tests use the same request log to compute p95.

**ADR-028 — GitHub Actions CI with local-only AI tests.**
- *Decision:* CI runs linting and the non-AI test suite with a PostgreSQL service container and synthetic PDFs. Tests that need drawings, models or the GPU run only on the laptop.
- *Alternatives:* local tests only (no cloud runs, but nothing stops an untested push); AI tests in CI (impossible without uploading confidential data and models).
- *Trade-offs:* AI behaviour is not checked automatically on push. It is covered by the release gate instead.
- *Validation:* CI status on every push; the private repository was checked on 2026-10-27.

**ADR-029 — JSON experiment records and a release gate with tag-based rollback.**
- *Decision:* one JSON record per evaluation run in `experiments/`; releases tagged `demo-vX.Y` only after the release gate (P6-D11); rollback to the previous tag with its configuration and database dump.
- *Alternatives:* local MLflow (web UI for comparing runs, but one more service); releases without held-out re-evaluation (faster, but an AI regression could go unnoticed).
- *Trade-offs:* runs are compared by reading files or with a small script rather than a UI. The release gate makes AI changes slower, by design.
- *Validation:* TV1 already used this record format. The gate metrics are defined in Phase 7.

## 10. Open Questions

| ID | Question | Status / phase |
|---|---|---|
| OQ23 | CSRF beyond `SameSite=Lax` | **Closed:** header and origin check (P6-D13) |
| OQ24 | Ports, TLS, serving the UI | **Closed:** port 8000, plain HTTP, UI served by FastAPI (P6-D3, P6-D12) |
| OQ25 | Backups | **Closed:** no session-data backup; dump before migrations (P6-D6) |
| OQ26 | Log and metric format | **Closed:** JSON lines and a metrics file (P6-D8, Section 6) |
| OQ27 | Operator delete command | **Closed:** `pid-admin delete-session` / `purge-all` (P6-D17) |
| OQ29 (new) | Does the university Wi-Fi allow devices to reach the laptop (no client isolation)? If not, a phone hotspot is the fallback. | Before the first supervised session |

## 11. Requirement Coverage

| Requirement | Where |
|---|---|
| NFR-01, NFR-02, NFR-04 | Sections 4.1–4.2, 6.2 |
| NFR-03, NFR-12 | Sections 2.3, 6.2; release gate |
| NFR-05 | Section 5.2; CI isolation tests |
| NFR-06, NFR-13 | Sections 2.2, 4.3 |
| NFR-07 | Sections 2.1, 5.5 (offline models, localhost database) |
| NFR-08, FR-22, FR-23 | Sections 4.4, 3.5; `pid-admin` |
| NFR-10, FR-25 | Section 7.2 |
| NFR-11 | Sections 3.3, 3.6 |
| NFR-14 | Section 3.5 (browsers on the Wi-Fi) |

## 12. Decision Log (2026-10-27)

P6-D1 supervisord · P6-D2 Homebrew PostgreSQL, no Docker · P6-D3 plain HTTP · P6-D4 university Wi-Fi · P6-D5 network access only during supervised sessions · P6-D6 no session-data backup, dump before migrations · P6-D7 one single-page PDF per user at a time (scope change) · P6-D8 JSON logs and metrics file · P6-D9 GitHub Actions CI, AI tests local · P6-D10 JSON experiment records · P6-D11 release gate and tag rollback · P6-D12 to P6-D18 assistant proposals, approved by the owner. Phase 6 approved 2026-10-27.
