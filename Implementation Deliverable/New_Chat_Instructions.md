# New Chat Instructions: Where We Are and What Comes Next

**Written:** Saturday 14 November 2026, end of Day 4 (of 5)
**Deadline:** Sunday 15 November 2026, 11:30 PM
**Read this file first.** It replaces the "where we stand" parts of `Implementation_Context.md` (10 November). Full details of every decision and test are in `history.md`.

---

## 1. What Is Done

- **Core** (12 Nov): reading → copy removal → criteria rules → marking and export. `src/pid_scope/core/`, guide in `docs/core_guide.md`.
- **Website** (13 Nov): upload (PDF/PNG/JPG, each PDF page = one drawing) → background processing → review screen (coloured boxes, filters, change status, edit tag, "not equipment", change history, wheel and pinch zoom, centring of the selected item) → approval gate → export (annotated PDF + one CSV: file name, page, type, tag, status). Retry, "delete my data", 7-day clean-up, access code, data kept per session. `src/pid_scope/web/`.
- **Tests** (14 Nov): 84 automated tests, all free. Includes model errors (timeout, API down, bad key, unreadable reply), one end-to-end journey and performance at full drawing size.
- **Final evaluation** (14 Nov): 5 unseen drawings, results in Section 3.
- **Docker** image builds and runs; Railway and Supabase steps are in the README (not deployed).
- **README**: setup, website, tests, evaluation, troubleshooting. A fresh copy installs and passes all tests.
- **Diagram of the system as built:** `docs/figures/architecture_as_built.svg`.

## 2. Owner Decisions Since 12 November (all in `history.md`)

- Cloud hosting allowed (public synthetic drawings); database PostgreSQL on Supabase; hosting Railway, prepared but **deployment not decided yet**.
- Website scope: server pages instead of React, one worker thread instead of a job queue; FR-10 and FR-11 (draw / move boxes) dropped; FR-13 (change type) not built.
- Truth labels for drawings 91, 111 and 412 confirmed by the owner.
- **False-Exclude cap (OQ8): ≤ 5% of real Include items**, set before the final run.
- **`Architecture_Deviations.md`: keep it** as the list of changes from the architecture. **Not written yet**: agree its content with the owner, then write it.

## 3. Results for the Report

**Final evaluation, 5 unseen synthetic drawings** (35, 130, 294, 311, 489; random, seed 20261114; run `20261114-154920_gemini38_flash_synthetic`, decisions `20261114-155240_decision_test_35-130-294-311-489`):

| Measure | Result | Target |
|---|---|---|
| Symbols found (recall) | 97.4% | ≥ 85% |
| Found boxes that are real symbols (precision) | 90.4% | ≥ 85% |
| Correct class | 94.0% | ≥ 90% |
| Time per drawing | 15 s | ≤ 180 s |
| Cost per drawing | $0.071 | ≤ $0.10 |
| Correctly assisted (620 items) | 81.1% | ≥ 60% |
| False Exclude | 2 of 302 real Include items = 0.7% | ≤ 5% |
| Review rate | 14.7% | – |
| Missed symbols | 2.4% | – |

- Both false Excludes came from reading errors (a gate valve whose tag was misread as a check-valve tag; a valve read as an untagged general item).
- Known weakness: 3 items that should be Review became Exclude (untagged LG boxes, an OP triangle read as inlet/outlet). Not fixed; state it as a limitation.
- The new labels were drafted from the tag table and corrected by eye (25 corrections). **The owner has not confirmed them yet** (check sheets in the reading run folder).
- Earlier development results (drawings 91, 111, 412): correctly assisted 79.9–86.7%, false Exclude 0.
- First live run through the website (drawing 111): 27 s, $0.069, 120 items.
- **Performance:** 6 users at full drawing size while another drawing was processing: 95% of 258 actions within 0.28 s (NFR-02: 3 s); approve + export at most 0.59 s; the core's own work per page 0.24 s (model time not counted).

## 4. Rules for Working With the Owner

- **Discuss before writing.** For any document change, agree on the content in chat first.
- **Never edit `../Architecture Deliverable/`.** `Architecture_Report.md` here is a base copy and is not updated.
- **Do not change the scoring or the pass targets** (`config/targets.toml`) without the owner.
- **`history.md`:** record decisions, experiments and results (rules in `CLAUDE.md`).
- **Commit, merge or push only when the owner asks.** Ask before any paid test and say the cost.
- **The API key** lives only in `.env`. Never show it, never commit it.
- Short, plain English.

## 5. Git and Money

- Branch **`marking-export`** holds everything (website commits `c1c8d8e`, `1c5f1ab`, `8729fdb`, `921c10e`; check `git status` for today's work). **Not merged into `main`, nothing pushed.** The owner decides.
- Tag `experiments-final`: experiment code before the cleanup.
- OpenRouter credit: about **$2.0 left** (check the balance). One drawing costs about $0.07.

## 6. Day 5 (Sun 15 Nov): Report, Video, Submission

1. Agree and write `Architecture_Deviations.md` (architecture said / built / why / history date).
2. Implementation report (8–15 pages, 9 sections per the rubric), using Section 3 above and the diagram.
3. Proposal-to-implementation traceability matrix (completed / partial / modified / missing, with reasons).
4. Contribution and AI-usage declaration.
5. Demo video (5–10 min): upload → review → approve → export, plus one failure case (for example a wrong file type, or Retry after a failed drawing).
6. Final fresh-copy check, no secrets in the repository; owner decides merge and push.
7. **Submit before 11:30 PM.**

Owner items: confirm the new labels (35, 130, 294, 311, 489); decide on Railway deployment; decide merge and push.

## 7. Commands

```bash
uv run pytest                      # all tests, free
uv run pytest -s tests/performance # performance, with measured times
uv run uvicorn pid_scope.web.app:create_app --factory   # website on http://localhost:8000
uv run python -m evaluation.run_decision_test --drawings 35 130 294 311 489 --run 20261114-154920_gemini38_flash_synthetic
```

## 8. Other Files

| File | Use |
|---|---|
| `Implementation_Checklist.md` | The 5-day plan, ticked to the end of Day 4. |
| `history.md` | Full decision log, including every test. |
| `README.md` | Setup, run, tests, evaluation, troubleshooting. |
| `docs/core_guide.md`, `docs/figures/architecture_as_built.svg` | The core step by step; the system as built. |
| `equipment_selection_criteria_final.md`, `criteria_final_change_list.md` | The criteria and their synthetic adjustments. |
| `Implementation_Deliverable_Rubric.md` | Grading rubric. |
| `Implementation_Context.md`, `Architecture_Report.md`, `project_proposal.md`, `doctor_feedback.md` | Older background and reference copies (not updated). |
