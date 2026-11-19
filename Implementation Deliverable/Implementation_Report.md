# Implementation Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System (final form: KKS tag review for GT P&IDs)
**Student:** Faisal Alansari (26021259), individual project
**Course:** *[course code and name — to be added]*
**Instructor:** *[instructor name — to be added]*
**Deliverable:** Implementation Deliverable
**Date:** 19 November 2026
**Repository:** branch `roboflow-tests`, folder `Implementation Deliverable/` (the company drawings and the model file are not in the repository; see Section 6)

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

**Objective.** The department prepares the equipment scope for a Virtual Reality (VR) project. An engineer goes through each P&ID, finds the equipment tags, and marks the items that belong in the scope. This takes about 10 minutes per drawing, and there are thousands of drawings. The project builds a system that does the repetitive part — finding and reading every tag — and leaves the decisions to a person.

**Implemented solution.** A web application that runs on the owner's Mac and is used by several people over the local network. The user uploads a gas-turbine (GT) P&ID (PDF, PNG or JPG). In the background:

1. a **fine-tuned YOLO11s model** finds every **KKS tag frame** on the drawing and classifies it as **Control Valve** (KKS equipment code `AA…`) or **Instrument DCS** (every other tag);
2. **OCR** (RapidOCR, PP-OCRv5) reads the KKS code inside each frame, for example `MBV21 CP503`.

Every found tag starts as **Include**. On the review screen the tags are drawn on the drawing in their class colour (blue valve, pink instrument). The user excludes what is not wanted, types or corrects codes, marks false boxes as "not a tag", confirms the drawing was checked for missed tags, and approves. The export is the original drawing with a coloured mark around every Include tag, plus a CSV of all tags with their codes and statuses. The company drawings never leave the Mac.

**How the project got here.** The architecture's pretrained detectors failed their validation gates on the company drawings. The implementation first moved to public synthetic drawings with a cloud vision model (Gemini 3.8 Flash) and the equipment-selection criteria; it met every target there, but could not be used on the company's drawings (Section 2.2). The owner then labelled 50 of the company's GT drawings and fine-tuned a detector on them. The selection criteria were dropped: with two tag classes they could not be applied reliably, and a person deciding from a complete tag list is safer.

**Major outcomes** (7 held-out GT drawings, 406 tags, used once; targets from the reading test, fixed on 11 November):

| Measure | Result | Target |
|---|---|---|
| Tags found (any class, box overlap ≥ 50%) | 96.8% | ≥ 85% |
| Found boxes that are real tags | 93.6% | ≥ 85% |
| Correct class of found tags | 92.1% | ≥ 90% |
| Precision / recall, right class required | 0.862 / 0.892 | – |
| mAP50 / mAP50-95 | 0.881 / 0.723 | – |
| KKS code read completely (8 validation drawings, 404 tags) | 98.8% | – |
| Time per drawing (detection + OCR, Mac GPU) | about 5 s (densest drawing 19 s) | ≤ 180 s |
| Cost per drawing | $0 (training about $2 once) | ≤ $0.10 |
| Interactive actions, 6 users, a drawing processing | 95% within 0.64 s | 95% within 3 s |

Every test tag was found somewhere on its drawing; the losses come from one drawing whose labels cover only part of the frame and one drawing with very small tags, where the class is often wrong. 54 automated tests pass.

---

## 2. Proposal and Architecture Alignment

### 2.1 Summary of Requirement Status

The full matrix is in Section 2.4.

| Group | Completed | Modified | Partial | Not built | Removed by owner decision |
|---|---|---|---|---|---|
| Functional requirements FR-01–FR-25 | 15 | 4 | 2 | 3 | 1 (FR-06) |
| Non-functional requirements NFR-01–NFR-15 | 13 | 2 | – | – | – |

Of the five proposal objectives, three are completed and two are modified: objective 1 now measures tag detection instead of scope decisions, and objective 3 has no Review status (Section 2.4).

### 2.2 Deviations From the Architecture

The rubric allows the architecture to change when a better solution is found, if each significant change is documented and justified. Every change is a decision of the owner, recorded with its date in `history.md`. The complete list, with one row per deviation, is `Architecture_Deviations.md`; the main ones are summarised here. References such as ADR-016 or FR-10 point into the graded architecture report.

**The path.**

| Phase | Data | Method | Outcome |
|---|---|---|---|
| Architecture (Oct) | Company GT and ST drawings | Pretrained local models: RF-DETR (ADR-016), OWLv2 (ADR-017), RapidOCR (ADR-019), line tracing (ADR-021), three-stage rules | Technical Validation 1: detector 48% recall on marked valves and instruments, OWLv2 precision near zero, line tracing 1 correct decision in 8. Gates failed. |
| First implementation (10–15 Nov) | 500 public synthetic P&IDs with answer keys | Cloud vision model Gemini 3.8 Flash, criteria rules S01–S27 adjusted to synthetic drawings | Every target met on synthetic drawings (97.4% of symbols found, 81.1% correctly assisted). On real public drawings (OPEN100) it stayed below target. Not usable on the company's confidential drawings. Kept in git tag `gemini-final`. |
| Final (16–19 Nov) | 50 company GT drawings, labelled by the owner | Fine-tuned YOLO11s for KKS tag frames + OCR in each frame; no criteria | Section 1. |

**Main deviations of the final system.**

| # | Architecture said | Built | Why |
|---|---|---|---|
| D1 | 44 GT and 25 ST real drawing pairs | 50 GT drawings, labelled in Label Studio (2,577 tag boxes). ST out of scope. | GT annotations follow one constant standard; the ST annotations do not. |
| D2 | Selection criteria, three statuses, rule IDs (FR-06, FR-07) | No criteria. Every tag starts Include; the user excludes. Two statuses. | With two classes (valve tag / other tag) most rules cannot be applied: they need the valve's function or the instrument's role. A person deciding from a complete tag list is simpler and safer than rules that guess. |
| D3 | Find equipment symbols | Find **KKS tag frames** (2 classes) | A tag frame is a regular shape a detector learns from 50 drawings; its KKS code identifies the item. Untagged items are not found. |
| A1 | Pretrained models only, no fine-tuning (ADR-015); RF-DETR, OWLv2 | **Fine-tuned YOLO11s** | The pretrained detectors failed on these drawings. The reason for no fine-tuning (too few labels) no longer held once the owner labelled 50 drawings. |
| A2 | All processing on the host (NFR-07) | Kept. **Exception:** training ran once on a rented cloud GPU, with the owner's permission. | Training on the Mac took 1.5–3.5 h per run; on the GPU about 13 minutes. |
| A6 | OCR on the page, then match tags to symbols (ADR-019, ADR-020) | OCR **inside each detected frame**; no matching step | Reading inside the frame removes the association step that failed in validation. |
| A7 | One mark colour without meaning (K02, K05) | Marks around the tag frame, **coloured by class** | The department's GT annotations use these colours. |
| W1–W2 | React app (ADR-006); Procrastinate queue and separate workers (ADR-004, ADR-005) | Server pages and one plain script; one worker thread inside the app | Smaller and easier to explain; one thread serves 6 users at about 5 s per drawing. |
| W4–W5 | Manual Add, box editing, type change (FR-10, FR-11, FR-13) | Not built | Time. The approval gate asks the user to confirm the check for missed tags. |
| P1 | Local Mac, PostgreSQL from Homebrew, no containers (ADR-024) | **As the architecture.** (The synthetic version was hosted on Railway and Supabase between 13 and 18 November; no longer used.) | The drawings are confidential. Docker on a Mac cannot use the GPU. |
| E1 | Held-out real drawing pairs; ≥ 60% correctly assisted; false-Exclude cap | Detection evaluation on 7 held-out GT drawings; the decision targets no longer apply | The system no longer makes Include/Exclude decisions (D2). |

### 2.3 Missing Features, Stated Openly

- **Manual Add (FR-10) and box editing (FR-11):** the instructor's feedback asked for Manual Add so the user can correct a missed detection. It was not built. Mitigation: on the test drawings every tag was found, and approval requires the user to confirm the drawing was checked for missed tags. This is the most important missing feature.
- **Selection criteria (FR-06, FR-07):** removed by owner decision (D2). The user makes every scope decision; the system makes the list.
- **Untagged items** are not found (D3).
- **Changing an item's type (FR-13):** not built; the KKS code shows the real type.
- **Three-approach comparison and the manual vs AI-assisted review study** (instructor feedback points 4 and 5): not done (Section 8).

### 2.4 Proposal-to-Implementation Traceability Matrix

Status: **Completed** (built as specified), **Modified** (built differently, see the deviation), **Partial**, **Not built**, **Removed** (dropped by owner decision). Paths are under `src/pid_scope/` and `tests/`.

#### Proposal objectives

| Objective (proposal §3) | Status | Evidence |
|---|---|---|
| Minimum prototype: one drawing → detect → status → CSV | Completed | `core/pipeline.py`; `tests/web/test_end_to_end.py` |
| O1 Detection and scope classification, ≥ 60% correctly assisted | Modified (D2) | Detection measured instead: 96.8% of test tags found, 92.1% correct class (Section 5.5). Scope decisions are the user's. |
| O2 KKS/tag extraction and association, where feasible | Completed | `core/read_tags.py`: 98.8% of tags read as a full KKS code; `tests/core/test_read_tags.py` |
| O3 Uncertain items to Review; failures controlled | Modified (D2) | No Review status: an unreadable code stays empty for the user; every failure ends as a Failed drawing (Section 5.3) |
| O4 Structured results; only verified Include items marked | Completed | `web/db.py` item table; `test_export_files_contain_only_visible_items_and_mark_include` |
| O5 Multi-user web app, 5–6 users, < 3 s, isolation, reproducible | Completed | `tests/performance/test_speed.py`; `test_other_session_cannot_see_or_change_a_drawing`; README |

#### Functional requirements

| ID | Requirement (short) | Status | Where / evidence | Note |
|---|---|---|---|---|
| FR-01 | Upload limits and clear rejection | Modified | `web/drawings.py`, `web/files.py`; `test_wrong_file_type_is_rejected`, `test_too_large_file_is_rejected`, `test_broken_file_is_rejected_and_nothing_is_stored`, `test_too_many_pages_are_rejected`, `test_one_upload_at_a_time` | PDF/PNG/JPG, up to 10 pages (W3) |
| FR-02 | Each PDF page is one drawing | Completed | `test_each_pdf_page_becomes_a_drawing`, `test_end_to_end.py` | – |
| FR-03 | Background processing with status | Completed | `web/worker.py`; `test_upload_is_processed_and_ready_for_review` | Thread, not a job queue (W2) |
| FR-04 | Detect items with type, box and confidence | Modified | `core/detect_tags.py`; `tests/core/test_same_as_training.py` | Tag frames in 2 classes (D3); confidence stored |
| FR-05 | Tag extraction and association | Completed | `core/read_tags.py`; `test_read_tags.py`; `evaluation/results/ocr_check_val.txt` | Read inside the frame (A6) |
| FR-06 | Progressive three-stage selection | Removed | – | D2 |
| FR-07 | Initial status, rule IDs, reason per item | Modified | `core/pipeline.py` (`INITIAL_STATUS`); detector confidence shown | No rule IDs (D2) |
| FR-08 | AI failure → controlled error | Completed | `web/worker.py`; `test_detector_failure_fails_the_drawing_and_retry_works`, `test_missing_model_file_fails_the_drawing_with_a_clear_message` | – |
| FR-09 | Change any status; first status kept | Completed | `web/review.py`; `test_exclude_keeps_first_status_and_is_logged` | – |
| FR-10 | Manual Add Equipment | Not built | – | W4 |
| FR-11 | Move or resize boxes | Not built | – | W4 |
| FR-12 | Mark a false detection (hidden, undoable) | Completed | `web/review.py`; `test_export_files_contain_only_visible_items_and_mark_include` | Named "Not a tag" |
| FR-13 | Change an item's type | Not built | – | W5 |
| FR-14 | Manual KKS entry and correction | Completed | `web/review.py`; `test_typed_tag_keeps_system_reading` | System reading kept |
| FR-15 | Log every edit | Completed | `web/db.py` change table; `test_exclude_keeps_first_status_and_is_logged` | – |
| FR-16 | Preview shows statuses, updates after each change | Completed | `web/static/review.js`; checked in the browser on company drawings | No automated browser test |
| FR-17 | Save for later | Completed | Every edit is saved at once; the drawing stays In review | – |
| FR-18 | Approval gate | Completed | `review.approve()`; `test_approval_needs_the_missed_tags_check` | No Review status to resolve |
| FR-19 | Reopen; old export marked outdated | Completed | `review.reopen()`; `test_no_edits_after_approval_until_reopened` | – |
| FR-20 | Export annotated PDF and CSV | Modified | `core/marking_export.py`; `tests/core/test_marking_export.py` | One CSV (W8); class colours (A7) |
| FR-21 | Retry or manual review of a failed drawing | Partial | `test_only_failed_drawings_can_be_retried` | Retry only (W6) |
| FR-22 | Delete my data | Completed | `test_delete_my_data_removes_rows_and_files` | – |
| FR-23 | Delete after 7 days of inactivity | Completed | `test_inactive_sessions_are_deleted` | – |
| FR-24 | Live counters | Partial | `review.counts()`, shown on the review screen | Per drawing only (W7) |
| FR-25 | Model and config versions per result | Completed | `drawing.versions` (model file and settings fingerprints); `test_end_to_end.py` | – |

#### Non-functional requirements

| ID | Target | Status | Evidence / result |
|---|---|---|---|
| NFR-01 | 6 simultaneous sessions | Completed | 6 users on A1 drawings in `tests/performance/test_speed.py` |
| NFR-02 | 95% of actions < 3 s | Completed | p95 0.64 s over 198 actions (`evaluation/results/performance_run.txt`) |
| NFR-03 | ≤ 3 min per page | Completed | About 5 s per drawing; densest drawing (225 tags) 18.6 s |
| NFR-04 | AI jobs never block other actions | Completed | The performance test runs while another drawing is processing |
| NFR-05 | 0 cross-session mix-ups | Completed | `test_other_session_cannot_see_or_change_a_drawing` |
| NFR-06 | All failures controlled, app keeps running | Completed | Section 5.3 |
| NFR-07 | Data stays on the host, no external AI | Completed | Detection and OCR on the Mac; training on a cloud GPU once, with permission (A2) |
| NFR-08 | 7-day retention, immediate user deletion | Completed | FR-22 and FR-23 tests |
| NFR-09 | 100% of status, annotation and export tests pass | Completed | 54 of 54 pass |
| NFR-10 | Versions recorded on every result | Completed | FR-25 |
| NFR-11 | Clean setup from the README | Completed | A fresh copy installed and passed all tests that do not need the drawings (19 Nov) |
| NFR-12 | Memory of local AI ≤ 24 GB | Completed | Peak 2.85 GB on the two largest drawings |
| NFR-13 | No crash in supervised sessions | Modified | Failures end as Failed drawings and an interrupted drawing is marked Failed at start-up; no process supervisor (restart by hand) |
| NFR-14 | Desktop Chrome, Safari, Edge | Modified | Checked in Chromium-based browsers only |
| NFR-15 | Export within the 3 s target | Completed | Approve + export ≤ 1.36 s at A1 size |

---

## 3. System Architecture

### 3.1 Diagram

![Architecture as built](docs/figures/architecture_as_built.svg)

*Figure 1. The system as built (`docs/figures/architecture_as_built.svg`): website, core and storage on the owner's Mac; training done once, offline.*

### 3.2 Components and Responsibilities

The code is one Python package, `pid_scope`, with two parts, plus the training project. The **core** (`src/pid_scope/core/`) is the AI pipeline: one file per step, and one short function, `process_page()` in `pipeline.py`, that calls the steps in order. The **website** (`src/pid_scope/web/`) handles users, storage and screens. The website uses the core; the core never imports the website, so tests and evaluation scripts run the core directly. **`training/`** is how the model was made; the core repeats its image preparation exactly.

| Part | File | Responsibility |
|---|---|---|
| Core 1 | `prepare_image.py` | Image or PDF page → picture (300 DPI); for the detector: greyscale, short side 3,508 px, tile positions (as in training) |
| Core 2 | `detect_tags.py` | YOLO11s on every tile; boxes back to page pixels; merge the copies from overlapping tiles; keep confidence ≥ 0.25 |
| Core 3 | `read_tags.py` | OCR inside each frame; system and equipment code by pattern; empty if incomplete |
| Core 4 | `marking_export.py` | After approval: annotated PDF (marks around tag frames, class colours) and the CSV |
| Core | `models.py` | Shared data shapes: `Box`, `Item`, `FinalItem`, `Settings`, `ReadResult` |
| Web | `routes.py`, `templates/`, `static/` | Pages, JSON API, downloads, optional access code; review screen |
| Web | `drawings.py` | Upload checks, one drawing per page, retry, "delete my data", clean-up |
| Web | `worker.py` | One background thread that processes queued drawings |
| Web | `review.py` | Status and tag changes (logged), "not a tag", approval gate, reopen, export |
| Web | `db.py`, `files.py` | Five tables (sessions, uploads, drawings, items, changes); files on disk |
| Web | `app.py`, `../config.py` | Start-up, middleware, settings from `config/settings.toml` and `.env` |
| Training | `training/pid_kks/` | Data checks, labels, rescaling and tiling, split, training, threshold, whole-drawing evaluation |

### 3.3 Integration: One Drawing From Upload to Export

1. The browser posts the file to `/upload`. `drawings.py` checks type, size and page count, stores the file under a safe name, turns each page into an image, and creates one drawing per page in state **Queued**.
2. `worker.py` takes the next drawing, sets **Processing**, and calls the core's `process_page()` with the page image and the settings.
3. The core prepares the page, finds the tag frames and reads their codes. It returns the items (class, box, confidence, KKS code) and the time.
4. The worker stores every item as **Include**, with its first status kept, and sets **In review**. Any error sets **Failed** with a message; the user can retry.
5. On the review screen every change is a `PATCH /api/items/{id}` call that saves at once and writes a change-log row.
6. `POST /approve` passes only with the missed-tags confirmation. `POST /export` calls the core's `export_drawing()`, which writes the marked PDF and the CSV.

The website and the core meet in two functions only (`process_page` and `export_drawing`) and exchange plain data objects from `models.py`.

---

## 4. Implementation Details

### 4.1 Technologies and Why

| Need | Choice | Reason |
|---|---|---|
| Web server and API | FastAPI on Uvicorn | Kept from the architecture (ADR-002) |
| Pages | Jinja templates + one JavaScript file | Enough for upload, review and export; nothing to build (W1) |
| Database | SQLAlchemy 2.1; PostgreSQL 18 (Homebrew) for the demo, SQLite for tests | PostgreSQL kept from ADR-003; one code path for both |
| Tag detector | Ultralytics YOLO11s, PyTorch on the Mac GPU (MPS) | Small, fast, well-documented detector; fine-tunes on a few thousand boxes |
| OCR | RapidOCR with PP-OCRv5 mobile models (ONNX Runtime) | The runtime selected in Phase 4 (PaddleOCR itself was too slow on the Mac) |
| PDF and images | PyMuPDF, Pillow, NumPy | Render pages, draw marks on the original PDF |
| Labelling | Label Studio (local) | Free, runs locally, so the drawings stay on the Mac; YOLO export |
| Training hardware | RunPod A100 GPU, rented by the hour | About 13 minutes per run instead of 1.5–3.5 hours on the Mac |
| Packaging | uv with a lock file | Same versions on every machine |

### 4.2 Building the Model

The model was built step by step, with the owner deciding every choice; each step is a dated YOLO entry in `history.md`.

- **Labels.** 50 GT drawings were loaded into Label Studio. A script pre-annotated the tag frames from the drawing's line structure and set the class by reading the code ("starts with AA" → Control Valve). The owner reviewed and corrected all 50 drawings; 74% of the boxes are the script's unchanged, 673 were drawn or fixed by hand (mostly the air-intake drawings). Pipe tags without a closed frame are not boxed.
- **Understanding the data.** Drawings range from 3,500 to 19,000 px wide, and tags from 45 to 500 px: the drawings were scanned at different resolutions. A visual check of all 50 drawings found related pages and redraws (for example drawing 27 redraws drawing 1, and drawing 40 contains drawings 42 and 43), grouped so they never cross sets.
- **Preparation.** Each drawing is shrunk so its short side is 3,508 px (never enlarged), then cut into 1,024 px tiles with at least 256 px overlap (larger than the largest tag, 207 px). A tag cut by a tile edge is kept if 60% is visible, otherwise painted white, so the model never sees an unlabelled piece. Two merged boxes on drawing 8 were split.
- **Split by drawing:** 35 train, 8 validation, 7 test, so no related page or template family crosses sets and each set has dense, medium and sparse drawings. The split suggested in the hand-off would have leaked (drawing 40 in train, 42/43 in test) and was changed.
- **Training.** YOLO11s from COCO weights, 1,024 px input, no flips or rotations (text must not be mirrored), light scaling, all empty tiles kept so the model learns what to ignore; early stopping. On the A100, mixed precision gave NaN losses and was turned off.
- **Label check with the model.** The first model disagreed with some labels. Reading those tags showed 18 label errors in train and validation (class from the pre-annotation script, not caught in review); the 5 test drawings were checked by hand **without** the model, finding 5 more. All 23 (0.9% of boxes) were fixed and the model retrained (run `fixed`, best epoch 35 of 55).
- **Threshold** chosen on validation only: real tags all had confidence ≥ 0.85, false alarms ≤ 0.36. Missing a tag is worse than an extra box the user can exclude, so 0.25 was chosen.
- **Whole-drawing prediction:** tiles are predicted, boxes moved back to the drawing, and copies from overlapping tiles merged (whole boxes over cut ones, then by confidence). This is the same code path the system uses.

### 4.3 Finding and Reading Tags in the System

`detect_tags.py` repeats the training preparation exactly; `tests/core/test_same_as_training.py` checks the tile positions, the rescaled pixels and the settings against the training code, and that the system finds exactly the tags of the scored validation run. Uploading the company PDFs (rendered at 300 DPI) gave the same tags as the training images on the 7 test drawings (419 of 420 boxes).

`read_tags.py` cuts each tag out with a small margin, resizes it to 48–160 px height, and reads its text lines with RapidOCR. A line like `MBV21` is the system code ([plant digits] 3 letters + 2 digits) and `AA421` the equipment code (2 letters + 3 digits); OCR confusions such as O/0, I/1, S/5, B/8 are corrected by position. The system code is found first, so it is never taken for an equipment code. If either part is missing the tag stays empty and the user types it.

### 4.4 Review, Approval and Export

The review screen draws a box per tag in its class colour (excluded tags grey and dashed, the selected one amber), with filters, a list showing each tag's code, zoom around the cursor, and centring of the selected item. Each change is saved at once; the item keeps its first status (FR-09) and the system's reading of the code (FR-14). Approval needs the missed-tags confirmation. Export draws a mark around the frame of every Include tag on a copy of the original page; pixel boxes are converted to PDF points from the ratio of image width to page width, and the page's stored rotation is respected, so marks land on the frames (checked on a company PDF stored rotated by 270°).

### 4.5 Data Model

Five tables: `user_session` (anonymous cookie session), `upload` (the user's file name and the safe stored name), `drawing` (page, state, error, time, versions, export state), `item` (class, confidence, KKS as read, current KKS, box, first status, current status, changed-by-user and hidden flags) and `change` (item, field, old value, new value, time). Every query filters by the session.

### 4.6 Error Handling, Logging and Security

- **Inputs:** type, size, page count and readability are checked before anything is stored; a broken file leaves nothing behind.
- **Processing:** any exception, including a missing model file, ends with the drawing Failed and a readable message; a drawing interrupted by a restart is marked Failed at start-up; the user can retry.
- **Logging:** start-up, each drawing's processing and final state, clean-up runs, and errors with their stack trace.
- **Security and confidentiality:** the system runs on the owner's Mac and is reachable only on the local network; an optional shared access code and a signed session cookie protect it; secrets live in `.env` (never in git); uploaded files get server-chosen names; the company drawings and the model file are excluded from git.

---

## 5. Testing and Evaluation

### 5.1 Method

Two kinds of checking are kept apart. **Tests** (`tests/`) check that the code works, pass or fail; where a test does not need the real model, a stand-in is used. **Evaluation** (`evaluation/`) measures how good the system is on the company drawings; it holds numbers only, because the drawings are confidential. The test drawings were labelled and checked without the model and used once.

### 5.2 Automated Tests

`uv run pytest` runs 54 tests in about 17 seconds (`evaluation/results/tests_run.txt`).

| Folder | Tests | What they check |
|---|---|---|
| `tests/core/` | 27 | Same preparation and same tags as training; KKS parsing from OCR lines; marking and export (class colours, rotated PDF pages, capped page size, CSV columns) |
| `tests/web/` | 25 | Upload limits, processing, review, approval gate, reopen, export, retry, delete my data, clean-up, session isolation, access code, PostgreSQL-safe tables, missing model file, one end-to-end journey |
| `tests/performance/` | 2 | 6 users on A1 drawings while a drawing is processing; the whole core on an A1 page |

**End-to-end test** (`test_end_to_end.py`): a 2-page PDF goes through the real worker thread and the real core (rendering, rescaling, tiling, moving boxes back, merging, OCR), with only the YOLO model replaced by a stand-in that finds one tag per tile. The test checks the box positions, excludes a tag, types a code, approves, exports, and checks the CSV and the number of marks.

Tests that need the company drawings or the model file are skipped when those are missing, so a fresh copy of the repository passes (52 passed, 2 skipped).

### 5.3 Failure-Case Testing

| Case | Expected behaviour | Test |
|---|---|---|
| Wrong file type, too large, broken, too many pages | Rejected with a message; nothing stored | 4 tests in `test_upload_and_processing.py` |
| Second upload while one is processing | Refused with a message | `test_one_upload_at_a_time` |
| Model file missing | Drawing Failed with a clear message; site keeps running | `test_missing_model_file_fails_the_drawing_with_a_clear_message` |
| Detector error, then retry | Drawing Failed; Retry works | `test_detector_failure_fails_the_drawing_and_retry_works` |
| Unexpected error, server restart | Drawing Failed, not a crash | `test_unexpected_error_ends_in_failed_drawing_not_a_crash`, `test_restart_marks_interrupted_drawing_failed` |
| Unreadable or incomplete KKS text | Tag left empty for the user | `test_read_tags.py` (incomplete code, nothing readable) |
| Export with an unresolved status | Refused | `test_unresolved_items_block_the_export` |

### 5.4 Performance

`tests/performance/test_speed.py` runs a real server. Six users each review and export an A1 drawing (9,934 × 7,016 px, 120 tags) while a seventh drawing is processing:

| Measure | Result | Target |
|---|---|---|
| All 198 actions, 95th percentile | 0.64 s | < 3 s (NFR-02) |
| Approve + export, slowest | 1.36 s | < 3 s (NFR-15) |
| Whole core per drawing (detection + OCR), company drawings | about 5 s; 18.6 s on the densest (225 tags) | ≤ 180 s (NFR-03) |
| Peak memory, two largest drawings | 2.85 GB | ≤ 24 GB (NFR-12) |

### 5.5 AI Evaluation

**Data.** 50 company GT drawings, 2,577 hand-checked tag boxes in 2 classes, split by drawing: 35 train, 8 validation (402 tags), 7 test (406 tags). The threshold and every setting were chosen on validation; the test set was run once, on 18 November, with the settings frozen.

**Metrics.** A box matches a label when they overlap with IoU ≥ 0.5. *Precision* and *recall* count a match only with the right class (YOLO's usual definition); *found*, *boxes that are tags* and *correct class* are the reading-test definitions of the earlier phase (match regardless of class, then class accuracy), so both phases can be read side by side. mAP is COCO-style.

| Whole drawings, threshold 0.25 | Validation | **Test (used once)** |
|---|---|---|
| Precision / recall (right class) | 0.995 / 1.000 | **0.862 / 0.892** |
| mAP50 / mAP50-95 | 1.000 / 0.991 | **0.881 / 0.723** |
| Tags found, any class | 100% | 96.8% |
| Found boxes that are tags | 99.5% | 93.6% |
| Correct class of found tags | 100% | 92.1% |

Per drawing (Appendix A): on **5 of the 7 test drawings, all 264 tags were found with the right class**, with 3 false alarms.

**KKS reading** (8 validation drawings; the test drawings were not used): 399 of 404 tags (98.8%) were read as a complete code. There is no typed answer key for the text, so correctness was checked in two ways: a random sample of 40 tags checked by eye was read correctly, and the read code was compared with the detector's class (a valve tag must have an `AA` code). Of the 4 disagreements, 2 were OCR misreads ("AA" read as "AR") and 2 were correct readings of pump tags (`AP001`, `AP002`) that the labels — and so the detector — call valves.

**Earlier approach, for comparison** (Gemini 3.8 Flash on 5 unseen synthetic drawings, symbols rather than tags): 97.4% of symbols found, 90.4% of boxes real, 94.0% correct class, 15 s and $0.07 per drawing; with the criteria, 81.1% of items correctly assisted and 0.7% false Exclude. These numbers are on different drawings and a different task, so they show that both approaches met the reading targets, not which is better; the YOLO system is the one that works on the company's drawings.

### 5.6 Failures and Their Interpretation

- **Drawing 39 (13 "missed", 14 "false alarms"):** every tag was found with the right class, but its labels cover only the top two rows of the frame while the model draws the whole frame, as the labelling rule says. Most boxes therefore overlap their label just under IoU 0.5 and count twice as errors. With IoU 0.3, 46 of 46 tags are correct. This is a labelling inconsistency, not a detection failure; the official numbers are reported as they are.
- **Drawing 45 (31 class mix-ups):** all 96 tags were found, but a third got the wrong class. Its tags are about 45 px tall, against 104–118 px on the other drawings of the same style (all in train); after rescaling the text is too small to read. The validation set had no such drawing, so only the test showed it. OCR reads the code but does not change the class, so the user sees both.
- **False alarms** are mostly framed pipe tags (`BRxxx`, not boxed by convention) and small equipment symbols; the user marks them "not a tag".
- **Remaining label errors:** the OCR check found 2 pump tags labelled as valves in the validation set; they are left as they are and reported.
- **During integration**, comparing the system's tags with the training run found no difference on the 8 validation drawings, and the PDF route matched the training images on 419 of 420 boxes.

---

## 6. Deployment

**Environment.** The system runs on the owner's MacBook Pro (Apple M4 Max), as in the architecture (ADR-024): Python 3.14 with uv, PostgreSQL 18 from Homebrew as a local service, no containers. Classmates use their own browsers on the same Wi-Fi; nothing runs in the cloud.

**Configuration.** All behaviour settings are in `config/settings.toml` (page images, detector, OCR, mark colours, website limits). Local values are in `.env`, listed without values in `.env.example`: `DATABASE_URL`, `DATA_DIR`, `ACCESS_CODE`, `SESSION_SECRET`. The model file is expected at `training/runs/fixed/weights/best.pt` (configurable); it is not in git, because it was made from company data, and is provided separately if sharing is allowed. The OCR models download once on first use.

**Execution.**

```bash
uv sync
brew services start postgresql@18 && createdb pid_scope      # once
uv run uvicorn pid_scope.web.app:create_app --factory --host 0.0.0.0
```

The same steps are in `run_local.sh`, which also starts PostgreSQL and creates the database if needed. The worker thread starts with the app; tables are created on first start. For the supervised demo the access code is set and classmates open `http://<Mac's IP>:8000`. The README covers setup, the model file, running, tests, evaluation and troubleshooting. A fresh copy of the repository installed from the README and passed all tests that do not need the confidential files.

**Earlier deployment.** Between 13 and 18 November the synthetic version was hosted on Railway with a Supabase database. It is no longer used since the project returned to confidential drawings.

---

## 7. AI-Assisted Development

| Tool | Used for |
|---|---|
| **Claude Code** | Writing the code (core, website, training package, tests, evaluation scripts); running and analysing experiments (the model ladder in the first phase; data checks, tiling, training runs on RunPod, mistake analysis and the OCR check in the final phase); drafting documentation |
| **ChatGPT** | Learning about the topics the project touches, and discussing each step to understand it and design the next one |
| **Pre-annotation script** (written with AI help) | Proposed the tag boxes and classes in Label Studio; the owner reviewed and corrected every drawing |

**How generated work was checked.**

- **Decisions stayed with the owner.** Every model choice, split, training setting, threshold and scope change was decided by the owner and recorded with its reason in `history.md`, including failed experiments. The YOLO work followed a learning-first routine: for every step, the idea, the assumptions, how each was checked, the owner's choice among options, then the result.
- **Assumptions checked with numbers.** Each training step listed its assumptions and checked them (for example: every tag fully inside at least one tile; no group crossing sets — tested on a deliberately broken split to prove the check works).
- **The test set protected.** It was labelled and checked without the model, never used for tuning, and run once; a guard refuses to run it without `--final`.
- **The model as a second reviewer, with limits.** Model disagreements helped find 18 label errors in train and validation; the test labels were checked by hand only, so the test stayed independent.
- **Same behaviour in training and in the system.** Tests prove the system prepares drawings and finds tags exactly as the scored training run.
- **Errors found in generated work** were fixed and recorded, for example a first attempt to split two merged boxes that cut at the wrong place, a progress monitor that never reported, the NaN losses from mixed precision, an OCR parsing bug that took system codes for equipment codes, and reserved PostgreSQL column names (first phase).
- **Cost control:** every paid cloud run was approved by the owner with its expected cost.

---

## 8. Limitations and Future Improvements

**Known issues and limits**

- **Class on very small tags.** On drawing 45 (about 45 px tags) a third of the classes were wrong. OCR reads the code but does not correct the class.
- **Label consistency.** Drawing 39 follows a different box rule, and 2 validation tags are still mislabelled; one box rule should be checked across all labels.
- **Small test set from one plant.** 7 test drawings; other drawing styles and plants are untested. ST drawings are out of scope.
- **Untagged items** are not found, and there is no Manual Add (FR-10), box editing (FR-11) or type change (FR-13).
- **No selection criteria:** the user makes every scope decision. The time saved therefore comes from finding and reading the tags, not from deciding.
- **One worker thread, one Mac.** Drawings are processed one at a time; the system depends on the owner's machine.
- **No formal user study** (E3) and no three-approach comparison (E2).

**Technical trade-offs**

- Fine-tuning on 50 drawings gave a detector that works on the company's drawings, where pretrained models and the cloud model could not be used — at the price of hand labelling and a model tied to the GT drawing style.
- Dropping the criteria made the system simpler and safer (nothing is excluded silently), at the price of leaving every decision to the user.
- Server pages and a thread kept the system small and easy to explain, at the price of a less rich review screen.

**Future improvements**

1. Let the KKS code decide or check the class (`AA…` → valve), and flag tags where code and class disagree.
2. Keep small-tag drawings at a higher resolution.
3. Label more drawings (other systems, the ST drawings once their standard is fixed) and test on a fresh set.
4. Bring back selection rules on the KKS code (for example by equipment type), as suggestions the user confirms.
5. Build Manual Add and box editing, then run the manual vs AI-assisted review study on real drawings.

---

## 9. Individual Contributions

This is an individual project; all work was done by Faisal Alansari, with AI tools used as described in Section 7.

| Area | Responsibility | Evidence |
|---|---|---|
| Problem and scope | Defined the problem; decided every scope change (synthetic phase, return to GT drawings, ST out of scope, criteria dropped, local run) | `history.md` |
| Data and labels | Labelled 50 GT drawings in Label Studio (reviewing every pre-annotated box), fixed the 23 label errors, checked the test labels without the model | `training/annotations_v2.json`, `training/labels/` |
| Model | Decided the split, the model size, the training settings, the cloud GPU, the threshold, and when to run the test; analysed the test result | `history.md` (YOLO entries), `training/`, `evaluation/` |
| First phase | Planned the model ladder and targets, chose the model and settings, confirmed the decision labels | Git tag `gemini-final`, `history.md` |
| System | Specified the core and website behaviour, reviewed the code and tests, tested the website by hand and requested the changes (for example class colours on the review screen) | `src/`, `tests/` |
| Documentation | This report, the deviations, the README and the guides | `Architecture_Deviations.md`, `README.md`, `docs/`, `training/README.md` |

During the defense the owner can explain the core step by step from `pipeline.py`, every training step from `history.md`, and every decision with its reason.

---

## Appendix A: Evaluation Details

**Test set per drawing** (model `fixed`, threshold 0.25, whole drawings; `evaluation/results/yolo_rescore.txt`):

| Drawing | Tier | Tags | Correct | Class mix-ups | False alarms | Missed |
|---|---|---|---|---|---|---|
| 2 | low | 26 | 26 | 0 | 1 | 0 |
| 3 | medium | 68 | 68 | 0 | 0 | 0 |
| 20 | high | 96 | 96 | 0 | 1 | 0 |
| 21 | medium | 71 | 71 | 0 | 1 | 0 |
| 22 | low | 3 | 3 | 0 | 0 | 0 |
| 39 | medium | 46 | 33 | 0 | 14 | 13 |
| 45 | high | 96 | 65 | 31 | 10 | 0 |
| **All** | | **406** | **362** | **31** | **27** | **13** |

Per class (test): Control Valve AP50 0.906 / AP50-95 0.775; Instrument DCS AP50 0.857 / AP50-95 0.671.

**Training run** `fixed`: YOLO11s, input 1,024 px, batch 16, mixed precision off, early stopping (patience 20) at epoch 55, best epoch 35; 1,363 training tiles (553 without tags), 294 validation tiles. Curves and settings: `evaluation/results/yolo_training_*`.

**Reproduce.**

```bash
uv run python -m evaluation.rescore_yolo     # the numbers above, from the saved predictions
uv run python -m evaluation.ocr_check        # KKS reading on validation (needs the drawings and the model)
uv run pytest -s tests/performance           # speed
```

**Earlier phase.** The Gemini results (Section 5.5) come from the reading and decision tests on the public **PID2Graph** dataset, which provides the 12 OPEN100 power-plant P&IDs and the synthetic P&IDs with graph answer keys (symbol boxes, classes, connections), kept with their scripts, labels and results in the git tag `gemini-final`.

## Appendix B: Repository Map

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The pipeline, one file per step (guide: `docs/core_guide.md`) |
| `src/pid_scope/web/` | The website |
| `training/` | How the model was made: `pid_kks/` (one command per step), labels, split lists (`training/README.md`) |
| `evaluation/` | Measured results, numbers only, and the scripts that repeat them |
| `tests/` | Automated tests (core, web, performance) |
| `config/settings.toml` | All settings |
| `docs/figures/architecture_as_built.svg` | Figure 1 |
| `Architecture_Deviations.md` | Every deviation from the graded architecture |
| `history.md` | Dated log of every decision and experiment, including the YOLO training log |
| `README.md`, `run_local.sh`, `.env.example`, `pyproject.toml`, `uv.lock` | Setup, running and dependencies |
| `SUBMISSION.md` | Where each item of the required submission package is |
