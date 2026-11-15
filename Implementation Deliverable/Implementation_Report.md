# Implementation Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Student:** Faisal Alansari (26021259), individual project
**Course:** *[course code and name — to be added]*
**Instructor:** *[instructor name — to be added]*
**Deliverable:** Implementation Deliverable
**Date:** 15 November 2026
**Live system:** https://web-production-80afa8ab.up.railway.app (access code given separately)
**Repository:** branch `marking-export`, folder `Implementation Deliverable/`

---

## Contents

1. Executive Summary
2. Proposal and Architecture Alignment (requirements, deviations, traceability matrix)
3. System Architecture
4. Implementation Details
5. Testing and Evaluation
6. Deployment
7. AI-Assisted Development
8. Limitations and Future Improvements
9. Individual Contributions

Appendix A: Evaluation Details · Appendix B: Repository Map

---

## 1. Executive Summary

**Objective.** The department prepares the equipment scope for a Virtual Reality (VR) project. An engineer goes through each P&ID, finds the equipment, decides which items belong in the scope by the equipment-selection criteria, and marks them on the drawing. This takes about 10 minutes per drawing, and there are thousands of drawings. The project builds a system that does the repetitive part and leaves the final decisions to a person.

**Implemented solution.** A web application where the user uploads a drawing (PDF, PNG or JPG). In the background, a vision-language model (Gemini 3.8 Flash through OpenRouter) reads the drawing tile by tile and reports every symbol with its class, box and tag. Code, not AI, then applies the selection criteria (rules S01–S27) and gives every item **Include**, **Exclude** or **Review**, with the rule IDs and a reason. The user reviews the result on the drawing, changes any status, edits tags, hides wrong detections, and must resolve every Review item and confirm a check for missed equipment before approving. After approval the system exports the original drawing with a red mark around every Include item, and a CSV of all items. The AI core is a separate package that runs without the website.

**Change of data.** The architecture was designed for the department's confidential scanned drawings. The detectors chosen for them failed their validation gates, so the implementation moved to **500 public synthetic P&IDs** with answer keys, and the criteria were adjusted to them (Section 2.2). All results below are on synthetic drawings.

**Major outcomes** (final evaluation on 5 unseen synthetic drawings, 620 items, targets fixed before the run):

| Measure | Result | Target |
|---|---|---|
| Symbols found (recall) | 97.4% | ≥ 85% |
| Found boxes that are real symbols (precision) | 90.4% | ≥ 85% |
| Correct class | 94.0% | ≥ 90% |
| Correctly assisted items | 81.1% | ≥ 60% |
| False Exclude | 0.7% of real Include items (2 of 302) | ≤ 5% |
| Time / cost per drawing | 15 s / $0.071 | ≤ 180 s / ≤ $0.10 |
| Interactive actions, 6 users, a drawing processing | 95% within 0.28 s | 95% within 3 s |

85 automated tests pass without any paid model call. The system is deployed on Railway with a PostgreSQL database on Supabase.

---

## 2. Proposal and Architecture Alignment

### 2.1 Summary of Requirement Status

The full matrix is in Section 2.4. Of the 25 functional requirements, **15 are completed**, **5 are modified**, **2 are partial** (FR-21, FR-24), and **3 are not built** (FR-10, FR-11, FR-13). All five proposal objectives are met on the synthetic drawings, with objective 2 changed from KKS/OCR to tag reading.

| Group | Completed | Modified | Partial | Not built |
|---|---|---|---|---|
| Functional requirements FR-01–FR-25 | 15 | 5 | 2 | 3 |
| Non-functional requirements NFR-01–NFR-15 | 11 | 2 | – | 2 no longer apply |

### 2.2 Deviations From the Architecture

The rubric allows the architecture to change when a better solution is found, if each significant change is documented and justified. Every change below is a decision of the owner, recorded on the given date in `history.md`. The same list is kept as `Architecture_Deviations.md`. References such as ADR-016 or FR-10 point into the graded architecture report.

**The root cause.** Most changes follow from D1. In the architecture's Technical Validation 1, the selected detectors failed their gates on the company drawings: RF-DETR reached 48% recall and 62% precision on valve and instrument marks, OWLv2 example-based detection had precision close to zero, and line tracing gave 1 correct decision in 8. A fine-tuned detector was considered and rejected on 2026-11-10: it would need relabelling into the finer kinds the criteria use and would only cover symbol finding. The owner therefore tested a large vision-language model on public drawings with answer keys, where every result can be scored exactly.

#### Data

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| D1 | Real company P&IDs (44 GT and 25 ST scanned drawing pairs), confidential, kept on the host (A.8, D.9). | 500 public **synthetic** P&IDs, each with an answer key of symbol boxes, classes and tags. The 12 public OPEN100 drawings were tried and then dropped. | The architecture's detectors failed their gates on real drawings. Synthetic drawings can be shared freely and scored exactly. The selected setup met every target on synthetic drawings but stayed well below them on OPEN100. The owner informed the instructor by email. | 2026-11-10, 2026-11-12 |
| D2 | Criteria with KKS codes, 31 selection rules (R01–R31) (A.5). | One final criteria file, `equipment_selection_criteria_final.md`, adjusted to the synthetic drawings: rules **S01–S27** and marks K01–K06. Type from the symbol shape, kind (valve kind, instrument bubble) from a **tag prefix table**; no KKS. Rules the synthetic drawings cannot exercise are kept and marked "not tested". | The synthetic drawings have no KKS, random ISA-style tags, no pumps or tanks, and random layouts (no real main path, drains or bypasses). | 2026-11-10, 2026-11-12 |

#### AI pipeline

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| A1 | Local pretrained models: RF-DETR (ADR-016), OWLv2 with example crops (ADR-017), RapidOCR (ADR-019), tag matching (ADR-020). A local VLM is not the primary detector (ADR-018). | **One cloud vision model, Gemini 3.8 Flash through OpenRouter**, returns class, box and tag for every symbol. Still a pretrained model used as published (ADR-015 kept). | The local components failed their gates. Models were tested from the cheapest upward; Gemini 3.8 Flash was the cheapest that met every reading target. One model replaces three components and the tag-matching step. ADR-018's concern was small local VLMs (box precision 0.064 in validation); this is a large hosted model, tested against the same kind of targets. | 2026-11-10, 2026-11-11 |
| A2 | No external AI services; all processing on the host (NFR-07, A.8). | Drawings are sent to an external API (OpenRouter). | NFR-07 existed because the drawings were confidential. The synthetic drawings are public. | 2026-11-13 |
| A3 | Progressive selection in three stages: type rules, nearby text, context (FR-06, A.5). | **One rules step**: all rules run together on class, kind and tag, with rule IDs and a reason (FR-07 kept). | The model gives class, kind and tag at once, so there is no separate text stage; the context stage has nothing to work on (A4). | 2026-11-13 |
| A4 | Stage 3 by geometric line tracing for valve function (ADR-021). | Line tracing was built and tested (84% of connections found, 89% correct), then **taken out of the pipeline**. Code and results kept in the tag `experiments-final`. | On synthetic drawings valves are decided by shape, so no rule uses connections. The random layouts have no real valve functions. | 2026-11-11, 2026-11-12 |
| A5 | Native resolution up to 300 DPI, 1,280 px tiles (ADR-022). | PDF pages at **200 DPI**, resized to **75%**, **1,024 px tiles** with 160 px overlap. | Smaller tiles on a larger page (1,024 instead of 1,536 px; 75% instead of 50%) raised reading accuracy sharply for every model. 100% size gave similar accuracy at $0.14 instead of $0.09 per page. | 2026-11-11 |
| A6 | Not in the architecture. | **New step `remove_duplicates.py`**: one symbol reported as two classes or as a cut-off copy is reduced to one (the tag decides). | Duplicates were one of the two main error sources on drawings 111 and 412. The step raised correctly assisted cases from 77.2% to 80.3% and removed the only false Exclude. | 2026-11-12 |
| A7 | Mark around the item and its tag (FR-20). | One red mark **around the symbol** of every Include item (tag-block rules K03 and K06 kept as policy, not tested). | The model returns symbol boxes, not tag boxes, and the answer keys hold symbol boxes. | 2026-11-12 |
| A8 | Detection and OCR confidence per item (FR-04, FR-05). | No confidence values. | The selected model returns none. Uncertainty is handled by the rules: unclear items go to Review. | 2026-11-11 |

#### Website and functions

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| W1 | React + TypeScript single-page app (ADR-006). | **Server-made pages** (Jinja) and one plain JavaScript file for the review screen. | The website had to be built in one day and be easy to explain; server pages are enough. | 2026-11-13 |
| W2 | Procrastinate job queue (ADR-004), separate worker processes (ADR-001, ADR-005), supervisord (ADR-023). | **One background worker thread** with a queue, inside the web app; one process. | The model runs in the cloud, so the server does little work. Measured: 95% of actions within 0.28 s while a drawing is processing. Fewer moving parts to deploy. | 2026-11-13 |
| W3 | PDF only, one page, ≤ 20 MB (FR-01, ADR-010). | **PDF, PNG or JPG**, ≤ 20 MB; PDFs up to **10 pages**, each page one drawing. One upload at a time per user is still enforced. | The synthetic drawings are PNG images; multi-page PDFs follow from FR-02. | 2026-11-13 |
| W4 | Manual Add Equipment (FR-10); move or resize boxes (FR-11). | **Not built.** | Dropped to finish the website in one day. Missed symbols are 2.4% in the final evaluation; the approval gate makes the user confirm a check for missed equipment. | 2026-11-13 |
| W5 | Change an item's type (FR-13). | **Not built.** | Planned only if time allowed. | 2026-11-13 |
| W6 | Retry or manual-only review of a failed drawing (FR-21). | **Retry only.** | Manual-only review needs Manual Add (W4). | 2026-11-13 |
| W7 | Counters per drawing, session and rule (FR-24). | **Counts per drawing.** | Simplified for the one-day build. | 2026-11-13 |
| W8 | Annotated PDF, CSV of all items, CSV of Include items (FR-20). | Annotated PDF and **one CSV** of all items: file name, page, type, tag, status. | The owner tested the website and asked for one simple CSV; Include items are found by filtering the status column. | 2026-11-13 |

#### Deployment and operations

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| P1 | One MacBook on the local network, no cloud (A.8). PostgreSQL from Homebrew, no containers (ADR-024). Plain HTTP in supervised sessions (ADR-025). | **Cloud:** one Docker container on **Railway** (HTTPS), **PostgreSQL on Supabase**, files on a Railway volume, a shared **access code**. Locally the same app runs with SQLite. | Cloud hosting became allowed once the drawings were public. A hosted link makes grading easy. PostgreSQL keeps ADR-003. The access code stops strangers from spending the model credit. | 2026-11-13, 2026-11-14 |
| P2 | Python 3.13 (ADR-013); Alembic migrations (ADR-014). | Python 3.14; tables created at start-up, no Alembic. | The database starts empty and its shape has not changed since deployment. | – |
| P3 | GitHub Actions CI (ADR-028); JSON logs, metrics sampler, operator command (ADR-027); release gate with tag rollback (ADR-029). | Tests run locally with one command. Plain text logs. Railway keeps every deployment and can roll back. Tag `experiments-final` marks the experiment code. | Not set up within the five-day plan. | – |

#### Evaluation

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| E1 | 40–50 held-out real drawing pairs; false-Exclude cap set after baseline (A.7, OQ8). | Development on drawings 91, 111, 412; **final evaluation on 5 unseen synthetic drawings** picked at random. Cap set at **≤ 5%** before the final run. All labels confirmed by the owner. | Follows from D1. Each drawing costs about $0.07 and its labels are checked by eye. | 2026-11-14 |
| E2 | Three-approach comparison (G.4.3). | **Not done.** The model ladder compared models on the same drawings instead. | The three stages became one rules step (A3) and the context method was removed (A4), so there are no separate approaches to compare. | 2026-11-11, 2026-11-13 |
| E3 | Manual vs AI-assisted review study (G.4.4). | **Not done.** No time comparison was measured. | The study was designed to time the department's work on its real drawings. The synthetic drawings have random layouts and connections with no engineering meaning, and the department does not use them, so timing a review of them would not show the time saved in real work. On real drawings (about 10 minutes per drawing by hand), the system is *expected* to save much of that time, because the user checks the AI result and resolves Review items instead of going through every symbol. This is an expectation, not a result. | 2026-11-14 |
| E4 | Performance on the owner's MacBook with local models (NFR-02, -03, -12). | Measured in automated tests at full drawing size. NFR-12 (memory of local models) no longer applies. | Same targets, new setup. | 2026-11-14 |

**Not deviations.** Escalating uncertain items to a stronger model was an implementation-phase idea, not part of the architecture; it was dropped on 2026-11-12 and uncertain items go to Review, as FR-08 says. ADR-015 (pretrained models only, no fine-tuning) still holds.

### 2.3 Missing Features, Stated Openly

- **Manual Add (FR-10) and box editing (FR-11):** the instructor's feedback on the proposal asked for Manual Add, because without it the user cannot correct a missed detection. It was planned in the architecture but not built in time. Mitigation: the final evaluation misses 2.4% of symbols, and approval requires the user to confirm the drawing was checked for missed equipment. This is the most important missing feature.
- **Changing an item's type (FR-13):** not built; the user can change the status and the tag.
- **Three-approach comparison and review study** (instructor feedback points 4 and 5): not done, for the reasons in E2 and E3.
- **Rules not exercised:** the criteria rules that need real-drawing evidence (drain, vent and bypass function, instrument isolation valves, not-installed text, sight glasses, terminal boxes) exist in the criteria and partly in code, but the synthetic drawings never trigger them.

### 2.4 Proposal-to-Implementation Traceability Matrix

Status: **Completed** (built as specified), **Modified** (built differently, see the deviation), **Partial** (part built), **Not built**, **N/A** (no longer applies). Paths are under `src/pid_scope/` and `tests/`.

#### Proposal objectives

| Objective (proposal §3) | Status | Evidence |
|---|---|---|
| Minimum prototype: one drawing → detect → criteria → Include / Exclude / Review → CSV | Completed | `core/pipeline.py`; `tests/web/test_end_to_end.py` |
| O1 Detection and scope classification, ≥ 60% correctly assisted | Completed (synthetic) | Final evaluation 81.1% (Section 5.5) |
| O2 KKS/tag extraction and association, where feasible | Modified (D2, A1) | Tag read with its symbol by the model; no KKS on synthetic drawings |
| O3 Uncertain items to Review; failures controlled | Completed | Review rate 14.7%; `tests/core/test_model_errors.py`, failure tests in `tests/web/` |
| O4 Structured results; only verified Include items marked | Completed | `web/db.py` item table; `test_export_files_contain_only_visible_items_and_mark_include` |
| O5 Multi-user web app, 5–6 users, < 3 s, isolation, reproducible | Completed (now cloud, P1) | `tests/performance/test_speed.py`; `test_other_session_cannot_see_or_change_a_drawing`; README |

#### Functional requirements

| ID | Requirement (short) | Status | Where / evidence | Note |
|---|---|---|---|---|
| FR-01 | Upload limits and clear rejection | Modified | `web/drawings.py`; `test_wrong_file_type_is_rejected`, `test_too_large_file_is_rejected`, `test_broken_file_is_rejected_and_nothing_is_stored`, `test_too_many_pages_are_rejected`, `test_one_upload_at_a_time` | W3 |
| FR-02 | Each PDF page is one drawing | Completed | `web/drawings.py`; `test_each_pdf_page_becomes_a_drawing`, `test_end_to_end.py` | – |
| FR-03 | Background processing with status | Completed | `web/worker.py`; `test_upload_is_processed_and_ready_for_review` | Thread, not a job queue (W2) |
| FR-04 | Detect items with type and box (and confidence) | Modified | `core/read_drawing.py`, `core/merge_items.py`; `tests/core/test_core_reading.py` | No confidence (A8) |
| FR-05 | Tag extraction and association | Modified | Tag read by the model; `test_tag_edit_keeps_model_reading` | No KKS or OCR (D2, A1) |
| FR-06 | Progressive three-stage selection | Modified | `core/criteria_rules.py` | One rules step (A3) |
| FR-07 | Initial status, rule IDs, reason per item | Completed | `core/criteria_rules.py`; `test_decision_carries_kind_and_reason` | – |
| FR-08 | AI failure → controlled error or Review | Completed | `core/model_adapter.py`, `web/worker.py`; `test_model_failure_fails_the_drawing_and_retry_works`, `test_unexpected_error_ends_in_failed_drawing_not_a_crash` | – |
| FR-09 | Change any status; first suggestion kept | Completed | `web/review.py`; `test_status_change_keeps_system_suggestion_and_is_logged` | – |
| FR-10 | Manual Add Equipment | Not built | – | W4 |
| FR-11 | Move or resize boxes | Not built | – | W4 |
| FR-12 | Mark as "Not equipment" (hidden, undoable) | Completed | `web/review.py`; `test_hidden_review_item_does_not_block_approval` | – |
| FR-13 | Change an item's type | Not built | – | W5 |
| FR-14 | Manual tag entry and correction | Completed | `web/review.py`; `test_tag_edit_keeps_model_reading` | Tag instead of KKS |
| FR-15 | Log every edit | Completed | `web/db.py` (change table), `/api/items/{id}/changes`; `test_status_change_keeps_system_suggestion_and_is_logged` | – |
| FR-16 | Preview shows statuses, updates after each change | Completed | `web/static/review.js`; checked in the browser | No automated browser test |
| FR-17 | Save for later | Completed | Every edit is saved at once; the drawing stays In review | – |
| FR-18 | Approval gate | Completed | `web/review.py approve()`; `test_approval_needs_no_review_left_and_the_missed_equipment_check` | Untagged Include items go to Review (S25) instead of a warning |
| FR-19 | Reopen; old export marked outdated | Completed | `web/review.py reopen()`; `test_no_edits_after_approval_until_reopened` | – |
| FR-20 | Export annotated PDF and CSV | Modified | `core/marking_export.py`; `tests/core/test_marking_export.py`, `test_export_needs_approval` | One CSV (W8); symbol marks (A7) |
| FR-21 | Retry or manual review of a failed drawing | Partial | `test_model_failure_fails_the_drawing_and_retry_works`, `test_only_failed_drawings_can_be_retried` | Retry only (W6) |
| FR-22 | Delete my data | Completed | `test_delete_my_data_removes_rows_and_files` | – |
| FR-23 | Delete after 7 days of inactivity | Completed | `web/worker.py` hourly clean-up; `test_inactive_sessions_are_deleted` | – |
| FR-24 | Live counters | Partial | `review.counts()`, counts on the review screen | Per drawing only (W7) |
| FR-25 | Model, rule and config versions per result | Completed | `drawing.versions`; checked in `test_end_to_end.py` | – |

#### Non-functional requirements

| ID | Target | Status | Evidence / result |
|---|---|---|---|
| NFR-01 | 6 simultaneous sessions | Completed | 6 users at full drawing size in `tests/performance/test_speed.py` |
| NFR-02 | 95% of actions < 3 s | Completed | p95 0.28 s over 258 actions; approve + export ≤ 0.59 s |
| NFR-03 | ≤ 3 min per page | Completed | 15 s per drawing (final evaluation); core's own work 0.24 s per page |
| NFR-04 | AI jobs never block other actions | Completed | Performance test runs while another drawing is processing |
| NFR-05 | 0 cross-session mix-ups | Completed | `test_other_session_cannot_see_or_change_a_drawing` |
| NFR-06 | All failures controlled, app keeps running | Completed | `tests/core/test_model_errors.py`; `test_restart_marks_interrupted_drawing_failed`; missing-key and API-down tests |
| NFR-07 | Data stays on the host, no external AI | N/A | Public drawings, cloud model and hosting (A2, P1) |
| NFR-08 | 7-day retention, immediate user deletion | Completed | FR-22 and FR-23 tests |
| NFR-09 | 100% of status, annotation and export tests pass | Completed | All 85 tests pass |
| NFR-10 | Versions recorded on every result | Completed | FR-25 |
| NFR-11 | Clean setup from the README | Completed | Fresh copy installed and passed all tests (14 Nov) |
| NFR-12 | Memory of local AI ≤ 24 GB | N/A | No local models (E4) |
| NFR-13 | No crash in supervised sessions | Modified | Hosted service with a health check; failures end in Failed drawings, not crashes |
| NFR-14 | Desktop Chrome, Safari, Edge | Modified | Checked in Chromium-based browsers; Safari pinch zoom handled in code but not checked on Safari; Edge not checked |
| NFR-15 | Export within the 3 s target | Completed | Approve + export ≤ 0.59 s at full size |

---

## 3. System Architecture

### 3.1 Diagram

![Architecture as built](docs/figures/architecture_as_built.svg)

*Figure 1. The system as built (`docs/figures/architecture_as_built.svg`).*

### 3.2 Components and Responsibilities

The code is one Python package, `pid_scope`, with two parts. The **core** (`src/pid_scope/core/`) is the AI pipeline: one file per step, and one short function, `process_page()` in `pipeline.py`, that calls the steps in order. The **website** (`src/pid_scope/web/`) handles users, storage and screens. The website uses the core; the core never imports the website, so the evaluation scripts and the tests run the same core directly.

| Part | File | Responsibility |
|---|---|---|
| Core 1 | `prepare_image.py` | Image or PDF page → picture (200 DPI); resize to 75%; cut into overlapping 1,024 px tiles |
| Core 2 | `read_drawing.py`, `model_adapter.py` | Send each tile to the model (10 at once); parse the JSON reply into items; one place for all model calls, with retries, time and cost |
| Core 3 | `merge_items.py` | Join the tiles; remove copies from tile overlaps |
| Core 4 | `remove_duplicates.py` | One symbol reported as two classes → keep one (the tag prefix decides) |
| Core 5 | `criteria_rules.py` | Rules S01–S27 and the tag prefix table → Include / Exclude / Review with rule IDs and reason |
| Core 6 | `marking_export.py` | After approval: annotated PDF (K01, K02, K04) and the CSV |
| Core | `models.py` | Shared data shapes: `Box`, `Item`, `Decision`, `Tile`, `ReadResult` |
| Web | `routes.py`, `templates/`, `static/` | Pages, JSON API, downloads; login with the access code |
| Web | `drawings.py` | Upload checks, one drawing per page, retry, "delete my data", clean-up |
| Web | `worker.py` | One background thread that processes queued drawings |
| Web | `review.py` | Status and tag changes (logged), "not equipment", approval gate, reopen, export |
| Web | `db.py`, `files.py` | Five tables (sessions, uploads, drawings, items, changes); files on disk |
| Web | `app.py`, `../config.py` | Start-up, middleware, settings from `config/` and environment variables |

### 3.3 Integration: One Drawing From Upload to Export

1. The browser posts the file to `/upload`. `drawings.py` checks type, size and page count, stores the file under a safe name, and creates one drawing per page in state **Queued**.
2. `worker.py` takes the next drawing, sets **Processing**, and calls the core's `process_page()` with the page image and the settings.
3. The core prepares the tiles, calls the model through `model_adapter.py`, merges and de-duplicates the items, and applies the criteria. It returns items, decisions, time, cost and versions.
4. The worker stores the items with their first suggestion, rule IDs and reason, and sets **In review**. Any error sets **Failed** with a message; the user can retry.
5. On the review screen, every change is a `PATCH /api/items/{id}` call that saves at once and writes a change-log row.
6. `POST /approve` passes only if no Review item remains and the missed-equipment check is confirmed. `POST /export` calls the core's `export_drawing()`, which writes the marked PDF and the CSV.

The website and the core meet in two functions only (`process_page` and `export_drawing`) and exchange plain data objects from `models.py`. This kept the core testable alone and let the evaluation reuse it unchanged.

---

## 4. Implementation Details

### 4.1 Technologies and Why

| Need | Choice | Reason |
|---|---|---|
| Web server and API | FastAPI on Uvicorn | Kept from the architecture (ADR-002); typed request handling and a simple test client |
| Pages | Jinja templates + one JavaScript file | Enough for upload, review and export; nothing to build or bundle (W1) |
| Database | SQLAlchemy 2.1; SQLite locally, PostgreSQL (Supabase) in the cloud | One code path for both; PostgreSQL kept from ADR-003 |
| PDF and images | PyMuPDF, Pillow | Render pages, draw marks on the original PDF, convert images to one-page PDFs |
| Model calls | httpx to the OpenRouter API | One HTTP API for every model tested; the model is a configuration value |
| Packaging | uv with a lock file; Docker | Same versions locally and in the cloud |

### 4.2 Choosing the Model

Models were tested **from the cheapest upward**, and the first one to meet every target was chosen, so the system neither overpays nor uses a model too weak to trust. Targets were fixed before any test (`config/targets.toml`): ≥ 85% of symbols found, ≥ 85% of found boxes correct, ≥ 90% correct class, ≤ 3 minutes and ≤ $0.10 per page.

| Model | Result on the trial drawing (227) | Decision |
|---|---|---|
| Qwen3.5 Flash | 5% of symbols matched; boxes in the wrong places | Rejected |
| GPT-6 Luna | 53% found, 33% of boxes correct | Rejected |
| Qwen3-VL-30B | All 6 tiles failed (replies did not stop) | Rejected |
| Gemini 3.8 Flash (half-size page) | 50% found, 52% of boxes correct | Kept for tuning |
| Claude Sonnet 5.5 (ceiling) | 68% found, 65% of boxes correct, $0.16 | Rejected (cost, still below target) |

No model passed with the first image settings, which pointed at how the drawing was shown rather than only at the models. Showing the page larger (75%) in smaller tiles (1,024 px) raised every model sharply. Gemini 3.8 Flash then met every target on a fixed sample of 5 drawings (94% found, 91% boxes correct, 92% class, $0.08 per page) and was selected. A request for tight boxes around the symbol only, without the tag text, raised box accuracy further.

### 4.3 Reading a Drawing

The model is used only to **report** what it sees: for each symbol, its class (one of the answer key's classes, such as valve, instrumentation, general, inlet/outlet), a box and the tag text. It makes no scope decision. Each reply must be JSON in a fixed format; a broken reply makes that one tile fail, not the drawing. Tiles overlap by 160 px so a symbol on a tile edge is seen whole at least once; `merge_items.py` then keeps one box where two boxes of the same class overlap strongly. `remove_duplicates.py` handles the model's habit of reporting one symbol twice with different classes, keeping the copy whose class agrees with its tag prefix and sending a true tie to Review (S26).

### 4.4 The Criteria as Code

`criteria_rules.py` mirrors `equipment_selection_criteria_final.md`: every rule carries its ID (S01–S27), so code and criteria can be read side by side, and every decision stores the rule IDs and a short reason. The class comes from the symbol shape as read by the model; the kind inside the class comes from the tag prefix, looked up in `config/tag_prefixes.csv` (31 prefixes, for example `CV-` actuated control valve, `KL-` check valve, `PSV` relief valve). Main decisions on the synthetic drawings:

- **Valves:** check valve → Exclude (S18); relief valve (S19) and actuated valve (S20) → Include; manual valve on the main path → Include (S21).
- **Instruments:** physical field devices and gauges → Include (S06); alarm-only, controller and other control-system functions → Exclude (S09).
- **Small untagged items:** fittings → Exclude (S23).
- **Safety rules:** an item that would be Include but has no readable tag → Review (S25); shape and tag prefix disagree → Review (S26); unknown type or no rule → Review (S27). The system never guesses.

### 4.5 Review, Approval and Export

The review screen draws a coloured box per item (Include, Exclude, Review), with filters, a list, zoom around the cursor (mouse wheel, trackpad pinch), and centring of the selected item. Each change is saved at once; the item keeps its first suggestion (FR-09) and the model's tag reading (FR-14). Approval needs no Review item left and the missed-equipment confirmation. Export draws one red mark around the symbol of every Include item on a copy of the original page, converting pixel boxes to PDF points with the same 200 DPI used for reading and respecting the page's stored rotation, so marks land in the right place. Image uploads become a one-page PDF of the same size. The uploaded file is never changed.

### 4.6 Data Model

Five tables: `user_session` (anonymous cookie session), `upload` (the user's file name and the safe stored name), `drawing` (page, state, error, time, cost, versions, export state), `item` (class, kind, model tag, current tag, box, first status, rule IDs, reason, current status, changed-by-user and hidden flags) and `change` (item, field, old value, new value, time). Every query filters by the session, which gives the isolation tested in `test_other_session_cannot_see_or_change_a_drawing`.

### 4.7 Error Handling, Logging and Security

- **Inputs:** type, size, page count and readability are checked before anything is stored; a broken file leaves nothing behind.
- **Model calls:** up to 3 attempts for timeouts and server errors (429, 500, 502, 503, 504) with a longer wait after each failure; a bad key (401) is not retried; empty or unreadable replies are errors for that tile only; broken entries in a reply are skipped and the good ones kept.
- **Processing:** any exception ends with the drawing Failed and a readable message; a drawing interrupted by a restart is marked Failed at start-up.
- **Logging:** the application logs start-up, each drawing's processing and final state, clean-up runs and errors with their stack trace; on Railway these are visible in the deployment logs.
- **Security:** a shared access code and a signed session cookie protect the site; secrets (API key, database address, session secret) are environment variables and never in the repository (`.env.example` lists the names only); uploaded files get server-chosen names; the API key is never sent to the browser.

---

## 5. Testing and Evaluation

### 5.1 Method

Two kinds of checking are kept apart. **Tests** (`tests/`) check that the code works, pass or fail, and cost nothing: the model is replaced by a fake or the network call is faked. **Evaluation** (`evaluation/`) measures how good the AI is, against answer keys, with real paid model calls. All pass targets were written in `config/targets.toml` before the runs they judge.

### 5.2 Automated Tests

`uv run pytest` runs 85 tests in about 6 seconds.

| Folder | Tests | What they check |
|---|---|---|
| `tests/core/` | 54 | Tiling, reply parsing, tile merging, duplicate removal, every criteria rule group, marking and export (marks only on Include items, rotation, CSV columns), model errors |
| `tests/web/` | 27 | Upload limits, processing, review, approval gate, reopen, export, retry, delete my data, clean-up, session isolation, access code, PostgreSQL-safe table names, one end-to-end journey |
| `tests/performance/` | 2 | 6 users at full drawing size while a drawing is processing; the core's own time per page |
| `tests/evaluation/` | 2 | The answer-key reader and the metrics used in the evaluation |

**End-to-end test** (`test_end_to_end.py`): a 2-page PDF is processed by the real worker thread and the real core, with only the network faked. The test checks the decisions and their reasons, resolves the Review item, approves, exports, and checks that the CSV holds the user's final answers and that the PDF has one mark per Include item.

### 5.3 Failure-Case Testing

| Case | Expected behaviour | Test |
|---|---|---|
| Wrong file type, too large, broken, too many pages | Rejected with a message; nothing stored | 4 tests in `test_upload_and_processing.py` |
| Second upload while one is processing | Refused with a message | `test_one_upload_at_a_time` |
| Model timeout | Retried, then reported | `test_timeout_is_retried_then_reported` |
| API down, then back | Retried and succeeds | `test_api_down_then_back_succeeds` |
| API down for the whole drawing | Drawing Failed; Retry works | `test_real_reader_with_api_down_fails_the_drawing`, `test_model_failure_fails_the_drawing_and_retry_works` |
| Bad or missing API key | Not retried; drawing Failed with a clear message | `test_bad_key_is_not_retried`, `test_missing_api_key_fails_the_drawing_with_a_clear_message` |
| Unreadable or broken model reply | That tile fails / broken entries skipped; the program continues | `test_unreadable_reply_fails_the_tile_not_the_program`, `test_broken_entries_are_skipped_and_good_ones_kept` |
| Unexpected error, server restart | Drawing Failed, not a crash | `test_unexpected_error_ends_in_failed_drawing_not_a_crash`, `test_restart_marks_interrupted_drawing_failed` |

### 5.4 Performance

`tests/performance/test_speed.py` runs a real server. Six users each review and export a full-size drawing (7,168 × 4,561 px, 120 items) while a seventh drawing is processing:

| Measure | Result | Target |
|---|---|---|
| All 258 actions, 95th percentile | 0.28 s | < 3 s (NFR-02) |
| Approve + export, slowest | 0.59 s | < 3 s (NFR-15) |
| Core's own work on a full page (28 tiles), model time excluded | 0.24 s | leaves the 3-minute budget to the model (NFR-03) |

### 5.5 AI Evaluation

**Data.** The synthetic drawings come with answer keys (symbol boxes, classes, tags). The answer key has no Include/Exclude status, so truth labels for the decisions were drafted from the tag table and corrected by eye on check sheets; the owner confirmed all labels before the results were used.

**Metrics.** A found item matches a real symbol when the boxes overlap by at least 50%. *Recall* is the share of real symbols found; *precision* the share of found boxes that are real symbols; *class accuracy* the share of matched symbols with the right class. For decisions, **correctly assisted** is the share of all real items that got their correct Include or Exclude; *false Exclude* is counted against real Include items, because a wrongly excluded item silently leaves the scope; *Review rate* is the share of items sent to Review; *missed* is the share of real items not found.

**Development drawings** (91, 111, 412; used to build and fix the rules): correctly assisted 79.9–86.7%, false Exclude 0 after the fixes.

**Final evaluation** (5 drawings never used before: 35, 130, 294, 311, 489, picked at random with seed 20261114; Gemini 3.8 Flash with the final settings; 140 model calls, 0 failed, $0.35 in total):

| Reading | Result | Target |
|---|---|---|
| Symbols found | 97.4% | ≥ 85% |
| Found boxes that are real symbols | 90.4% | ≥ 85% |
| Correct class | 94.0% | ≥ 90% |
| Time per drawing | 15.2 s | ≤ 180 s |
| Cost per drawing | $0.071 | ≤ $0.10 |

| Decisions (620 items) | Result | Target |
|---|---|---|
| Correctly assisted (correct Include or Exclude) | 81.1% (503) | ≥ 60% |
| Correct, counting correct Review as correct | 91.3% (566) | – |
| Real Include items that were Included | 95.7% (289 of 302) | – |
| False Exclude | 2 of 302 real Include items = 0.7% | ≤ 5% |
| False Include | 1.0% (6) | – |
| Review rate | 14.7% (91) | – |
| Missed symbols | 2.4% (15) | – |

Per-drawing figures are in Appendix A. Every target was met.

### 5.6 Failures and Their Interpretation

- **Both false Excludes came from reading, not from the rules:** on drawing 35 a gate valve's tag was misread as a check-valve tag; on drawing 311 a valve was read as an untagged general item. The rules then did what the criteria say. Better tag reading, not more rules, would fix them.
- **3 items that should be Review were decided Exclude:** two untagged LG boxes and one OP triangle read as inlet/outlet. This is the known weakness from development; it was not fixed and is a limitation.
- **The Review rate (14.7%) is mostly by design:** the criteria send untagged Include items, shape-tag disagreements and unknown items to Review rather than guess.
- **Real drawings:** on the public OPEN100 drawings the same setup found 87% of symbols at full page size, but missed many tiny items (nozzles, tap points), and connections stayed far below target. This is why the project moved to synthetic drawings, and why results here do not show performance on real plants.
- **The deployment found one bug the tests had missed:** two database columns named `xmin` and `xmax` are reserved in PostgreSQL but allowed in SQLite. The columns were renamed and a test now rejects reserved names.

---

## 6. Deployment

**Environments.** The same code runs in three ways:

| Environment | How | Storage |
|---|---|---|
| Local development | `uv sync`, then `uv run uvicorn pid_scope.web.app:create_app --factory` | SQLite and `data/web/` |
| Local container | `docker compose up` (the `Dockerfile` in the folder) | As configured |
| Cloud | One Docker container on Railway (EU West), uploaded with `railway up` | PostgreSQL on Supabase (Frankfurt, session pooler); Railway volume at `/data` |

**Configuration.** Behaviour settings live in `config/` (`settings.toml` for tiles, marks, upload limits and the model name; `models.toml`; `targets.toml`; `tag_prefixes.csv`) and the prompt in `prompts/`. Secrets and deployment values are environment variables, listed without values in `.env.example`: `OPENROUTER_API_KEY`, `DATABASE_URL`, `ACCESS_CODE`, `SESSION_SECRET`, `DATA_DIR`. A `.railwayignore` keeps `.env`, datasets and local data out of the upload.

**Execution.** The container starts one Uvicorn process; the worker thread starts with it, so the service must keep one replica. Railway checks `/health` before switching traffic to a new deployment and keeps earlier deployments for rollback. Tables are created on first start. The README covers setup, running, tests, evaluation and troubleshooting; a fresh copy of the repository installed from the README and passed all tests.

**Live system.** https://web-production-80afa8ab.up.railway.app — the login page asks for the access code; `/health` answers `{"status":"ok"}`.

---

## 7. AI-Assisted Development

| Tool | Used for |
|---|---|
| **Claude Code** | Writing the code (core, website, tests, evaluation scripts), running the experiments (model ladder, image settings, OPEN100 trials, decision tests), and drafting documentation |
| **ChatGPT** | Learning about the topics the project touches, and discussing each step to understand it and design the next one |

**How generated code was checked.**

- **Decisions stayed with the owner.** Every model choice, scope change, target and criteria adjustment was decided by the owner and recorded with its reason in `history.md` (111 dated entries), including failed experiments. Untested ideas were never recorded as results.
- **Targets before results.** Pass targets and the false-Exclude cap were fixed before the runs that judged them, so results could not be fitted afterwards.
- **Tests on everything.** Generated code was accepted only with passing tests; failure cases were tested on purpose (Section 5.3).
- **Readable core.** The core was written so the owner can follow every decision: one file per step, rule IDs matching the criteria file, comments explaining why, and `docs/core_guide.md` walking through the steps.
- **Results checked against answer keys and by eye.** Model results were scored automatically and the decision labels were checked on visual check sheets.
- **Errors found in generated code** were fixed and recorded: for example, a fault in reading model replies that first lost one tile (found before the GPT-6 Luna result was accepted), and the reserved PostgreSQL column names found at deployment.
- **Cost control:** every paid model run was approved by the owner with its expected cost.

---

## 8. Limitations and Future Improvements

**Known issues and limits**

- **Synthetic drawings only.** No result shows performance on real plant drawings. The trial on OPEN100 stayed below target, mostly from tiny items.
- **No connections.** Valve function (drain, vent, bypass, main path) is not judged; those criteria rules are kept but not exercised.
- **Missing user functions:** Manual Add (FR-10), box editing (FR-11) and type change (FR-13). A missed symbol cannot be added by the user.
- **Tag reading drives errors.** Both false Excludes came from misread tags; the tag prefix table also depends on the synthetic tag style.
- **Cloud model dependence.** Processing needs OpenRouter and an API key with credit; the model version can change outside the project's control (the model ID is recorded per result).
- **One worker thread, one instance.** Drawings are processed one at a time; the service cannot be scaled to several copies without a shared job queue.
- **No formal user study** (E3) and no three-approach comparison (E2).

**Technical trade-offs**

- A hosted model gave the accuracy the local models could not, at the price of sending drawings out and paying per page; acceptable for public drawings, not for confidential ones.
- Server pages and a thread kept the system small and easy to explain, at the price of a less rich review screen and no horizontal scaling.

**Future improvements**

1. Return to real drawings: test the reading setup on the department's drawings (with a local or approved model for confidentiality), and size each page by its symbol size.
2. Bring back line tracing for valve function on real layouts (it reached 84% of connections found and 89% correct on synthetic drawings).
3. Build Manual Add and box editing, then run the manual vs AI-assisted review study on real drawings.
4. Add CI, structured logs and database migrations.

---

## 9. Individual Contributions

This is an individual project; all work was done by Faisal Alansari, with AI tools used as described in Section 7.

| Area | Responsibility | Evidence |
|---|---|---|
| Problem, criteria and scope | Defined the problem, merged and adjusted the equipment-selection criteria for the synthetic drawings, decided every scope change | `equipment_selection_criteria_final.md`, `criteria_final_change_list.md`, `history.md` |
| AI approach and experiments | Planned the model ladder and targets, chose the model and settings, decided to drop line tracing and the strong-model step | `history.md`, `evaluation/results/reading_summary.csv` |
| Truth labels | Checked and confirmed the decision labels for all 8 evaluation drawings on visual check sheets | `evaluation/labels/synthetic/` |
| System | Specified the core and website behaviour, reviewed the code and tests, tested the website by hand and requested the review-screen changes | `src/`, `tests/`, commits on branch `marking-export` |
| Deployment | Set up the Supabase and Railway accounts, chose the hosting, the regions and the access code | Live system, Section 6 |
| Documentation | Architecture deviations, this report, README and core guide | `Architecture_Deviations.md`, `README.md`, `docs/` |

During the defense the owner can explain the core step by step from `pipeline.py`, the rules against the criteria file, and every decision in `history.md`.

---

## Appendix A: Evaluation Details

**Final evaluation per drawing** (outcomes from `evaluation/results/20261114-155240_decision_test_35-130-294-311-489/decisions.csv`):

| Drawing | Items | Correct Include | Correct Exclude | Correct Review | Sent to Review | Missed | False Include | False Exclude | Review item decided |
|---|---|---|---|---|---|---|---|---|---|
| 35 | 111 | 41 | 53 | 7 | 6 | 3 | 0 | 1 | 0 |
| 130 | 120 | 61 | 36 | 15 | 6 | 1 | 0 | 0 | 1 |
| 294 | 173 | 87 | 56 | 17 | 6 | 5 | 1 | 0 | 1 |
| 311 | 122 | 58 | 35 | 10 | 9 | 5 | 4 | 1 | 0 |
| 489 | 94 | 42 | 34 | 14 | 1 | 1 | 1 | 0 | 1 |
| **Total** | **620** | **289** | **214** | **63** | **28** | **15** | **6** | **2** | **3** |

*"Sent to Review" = a real Include or Exclude item that the system sent to Review. "Review item decided" = an item that should be Review but was given Include or Exclude.*

**Runs.** Reading run `evaluation/results/20261114-154920_gemini38_flash_synthetic/` (one JSON per drawing); every reading run is one row in `evaluation/results/reading_summary.csv`. To reproduce (about $0.35):

```bash
uv run python -m evaluation.run_reading_test --model gemini38_flash --pages 35,130,294,311,489
uv run python -m evaluation.run_decision_test --drawings 35 130 294 311 489 --run <the new reading run folder>
```

**Dataset.** *[source of the synthetic P&ID dataset — to be added by the owner]*

## Appendix B: Repository Map

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The AI pipeline, one file per step (guide: `docs/core_guide.md`) |
| `src/pid_scope/web/` | The website |
| `config/`, `prompts/` | Settings, models, targets, tag prefix table, reading prompt |
| `tests/` | Automated tests (core, web, performance, evaluation) |
| `evaluation/` | Evaluation scripts, labels and results |
| `docs/figures/architecture_as_built.svg` | Figure 1 |
| `Architecture_Deviations.md` | The deviation list of Section 2.2 as a separate file |
| `history.md` | Dated log of every decision and experiment |
| `README.md`, `Dockerfile`, `.env.example`, `pyproject.toml`, `uv.lock` | Setup, running and dependencies |
