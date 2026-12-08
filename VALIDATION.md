# VALIDATION: P&ID Scope

**Course:** MAAI7102 Software Engineering and Programming
**Student:** Faisal Alansari (26021259)
**System:** P&ID Scope, a local web application that finds and reads equipment tags (KKS codes) on gas-turbine (GT) P&ID drawings, so an engineer can review, correct, approve and export them.

This file is the full validation record behind Section 4 of the final report. It shows, with saved and repeatable evidence, where the system meets its requirements and where it does not. No new features were added for this deliverable.

The final code is in the [`Submitted File/`](Submitted%20File/) folder of this repository. All paths below are relative to the repository root. Every command in Section 6 is run from inside `Submitted File/`.

**Evidence files** (raw outputs, not copied into this document):

| File | What it holds | Date |
| --- | --- | --- |
| [`coverage_run.txt`](Submitted%20File/evaluation/results/coverage_run.txt) | Full test suite with coverage, without private inputs | 8 Dec 2026 |
| [`tests_run_with_private_inputs.txt`](Submitted%20File/evaluation/results/tests_run_with_private_inputs.txt) | Full test suite with the private model and drawings present | 8 Dec 2026 |
| [`tests_run.txt`](Submitted%20File/evaluation/results/tests_run.txt) | Earlier full run (implementation deliverable) | 19 Nov 2026 |
| [`yolo_rescore.txt`](Submitted%20File/evaluation/results/yolo_rescore.txt) | Detector scores on validation and test drawings | 18 Nov 2026 (rescored from saved predictions) |
| [`yolo_drawings_val.json`](Submitted%20File/evaluation/results/yolo_drawings_val.json), [`yolo_drawings_test.json`](Submitted%20File/evaluation/results/yolo_drawings_test.json) | Saved labels and predictions per drawing (boxes only, no images) | 18 Nov 2026 |
| [`baseline_majority.txt`](Submitted%20File/evaluation/results/baseline_majority.txt) | Simple class baseline | 8 Dec 2026 |
| [`ocr_check_val.txt`](Submitted%20File/evaluation/results/ocr_check_val.txt) | KKS reading on the validation drawings | 19 Nov 2026 |
| [`performance_run.txt`](Submitted%20File/evaluation/results/performance_run.txt) | Six-user response time and core timing | 19 Nov 2026 |
| [`largest_drawings_run.txt`](Submitted%20File/evaluation/results/largest_drawings_run.txt) | Processing time and peak memory on the two largest drawings | 19 Nov 2026 |
| [`security_checks.txt`](Submitted%20File/evaluation/results/security_checks.txt) | Network-mode refusal without secrets; lint | 8 Dec 2026 |
| [`yolo_training_epochs.csv`](Submitted%20File/evaluation/results/yolo_training_epochs.csv), [`yolo_training_args.yaml`](Submitted%20File/evaluation/results/yolo_training_args.yaml) | Training record of the final model | 18 Nov 2026 |

All runs were on my MacBook Pro (Apple M4 Max, 36 GB memory, macOS 15), Python 3.14.4.

---

## 1. Acceptance Criteria and Traceability

### 1.1 When the criteria were set

- The requirement IDs and most targets come from my Architecture Deliverable (October 2026), before any code was written.
- The detection targets for FR-04 (at least 85% of tags found, at least 85% of boxes real, at least 90% right class) were written on 11 November 2026, before any reading test ([`history.md`, entry of 2026-11-11](Implementation%20Deliverable/history.md)). They were not changed for the final test on 18 November.
- The confidence threshold (0.25) was chosen on validation drawings only, before the test set was opened.

**Targets that changed, and why.** The proposal's O1 target ("at least 60% of items correctly assisted with a scope decision") no longer applies. The pretrained detectors in my architecture failed their validation gates in October (Section 3.5), so I changed the design: the system now finds tags and the engineer makes every scope decision. This change came from the failed gates, not from the final results. FR-06 (automatic selection) was removed for the same reason. No threshold was changed after seeing the test results. Where I show a looser view (IoU 0.3 for drawing 39), the official score is still reported unchanged.

### 1.2 Traceability matrix

Test files are under [`Submitted File/tests/`](Submitted%20File/tests/). "Simulated" means the result comes from scripted users or a stand-in, explained in Section 5.

| Requirement | Acceptance criterion | Test(s) | Result | Status |
| --- | --- | --- | --- | --- |
| FR-01 Upload and reject bad files | PDF/PNG/JPG only, ≤ 20 MB, ≤ 10 pages; a bad file gets a message and nothing is stored | `test_wrong_file_type_is_rejected`, `test_too_large_file_is_rejected`, `test_broken_file_is_rejected_and_nothing_is_stored`, `test_too_many_pages_are_rejected`, `test_one_upload_at_a_time` | All 5 pass | Pass |
| FR-02 Each PDF page is one drawing | A 2-page PDF gives 2 drawings | `test_each_pdf_page_becomes_a_drawing`, `test_upload_review_approve_export` | Pass | Pass |
| FR-03 Background processing with status | Drawing goes Queued → In review, or Failed | `test_upload_is_processed_and_ready_for_review` | Pass | Pass |
| FR-04 Find and classify tags | On held-out test drawings: ≥ 85% of tags found, ≥ 85% of boxes real, ≥ 90% of found tags with the right class (IoU ≥ 0.5) | [`rescore_yolo.py`](Submitted%20File/evaluation/rescore_yolo.py), `test_same_tags_as_the_scored_validation_run` | 96.8% found, 93.6% real, 92.1% right class (7 drawings, 406 tags) | Pass |
| FR-05 Read the KKS code | Each tag gets a complete code or stays empty for the user; never a guessed part | `test_kks_from_lines` (10 cases), [`ocr_check.py`](Submitted%20File/evaluation/ocr_check.py) | 399 of 404 detections complete (98.8%, validation); incomplete codes left empty | Pass |
| FR-06 Automatic three-stage selection | Rules give Include / Exclude / Review | – | Removed with the design change (Section 1.1) | Fail |
| FR-07 Initial status per item | Every item starts with a status and a stored confidence | `test_upload_is_processed_and_ready_for_review`, `test_upload_review_approve_export` | Every tag starts as Include with its confidence; no rule IDs | Partial |
| FR-08 AI failure is controlled | AI error → drawing Failed with a message; site keeps working | `test_detector_failure_fails_the_drawing_and_retry_works`, `test_missing_model_file_fails_the_drawing_with_a_clear_message` | Pass | Pass |
| FR-09 Change status; keep the first one | System status kept next to the user's; edit logged | `test_exclude_keeps_first_status_and_is_logged`, `test_only_include_or_exclude_can_be_set` | Pass | Pass |
| FR-10 / FR-11 Add a missed tag; move or resize boxes | User can add or edit a box | – | Not built (dropped for time) | Fail |
| FR-12 Mark a false detection | "Not a tag" hides it from counts and export; undoable | `test_export_files_contain_only_visible_items_and_mark_include` | Pass | Pass |
| FR-13 Change an item's class | User can change the class | – | Not built | Fail |
| FR-14 Type or correct a code | Typed code saved; system reading kept | `test_typed_tag_keeps_system_reading` | Pass | Pass |
| FR-15 Log every edit | One change row per edit | `test_exclude_keeps_first_status_and_is_logged` | Pass | Pass |
| FR-16 Preview updates after each change | Colours update at once on the review screen | Manual check in the browser on company drawings | Worked in my checks; no automated browser test and no saved record | Partial |
| FR-18 Approval gate | No approval without the missed-tag check | `test_approval_needs_the_missed_tags_check` | Pass | Pass |
| FR-19 Reopen; old export outdated | No edits after approval until reopened | `test_no_edits_after_approval_until_reopened` | Pass | Pass |
| FR-20 Export | Only Include tags marked, coloured by class; PDF + CSV; refused before approval | [`test_marking_export.py`](Submitted%20File/tests/core/test_marking_export.py) (6 tests), `test_export_needs_approval`, `test_export_files_contain_only_visible_items_and_mark_include` | All pass | Pass |
| FR-21 Retry or manual review of a failed drawing | Failed drawing can be retried | `test_only_failed_drawings_can_be_retried`, `test_detector_failure_fails_the_drawing_and_retry_works` | Retry works; no manual-only review path | Partial |
| FR-22 Delete my data | Rows and files removed at once | `test_delete_my_data_removes_rows_and_files` | Pass | Pass |
| FR-23 Delete after 7 days inactive | Old sessions removed by the worker | `test_inactive_sessions_are_deleted` | Pass | Pass |
| FR-24 Live counters | Counts shown and updated | `test_exclude_keeps_first_status_and_is_logged` (checks the counts) | Per drawing only, not per session | Partial |
| FR-25 Versions per result | Model and settings fingerprints stored on each drawing | `test_upload_review_approve_export` | Pass | Pass |
| NFR-01 Six sessions at once | 6 users work at the same time | `test_six_users_stay_fast_while_a_drawing_is_processed` | 6 simulated users, 198 actions, no errors | Pass (simulated) |
| NFR-02 Response time | 95% of actions < 3 s with 6 users | `test_six_users_stay_fast_while_a_drawing_is_processed` | p95 0.64 s (19 Nov), 0.62 s (8 Dec) | Pass (simulated) |
| NFR-03 Processing time | ≤ 3 min per drawing | [`ocr_check.py`](Submitted%20File/evaluation/ocr_check.py), [`largest_drawings_run.txt`](Submitted%20File/evaluation/results/largest_drawings_run.txt) | Mean 4.6 s (8 drawings); densest (225 tags) 18.6 s | Pass |
| NFR-04 AI jobs do not block other users | Other users stay under 3 s while a drawing is processed | same performance test, with a blocked processing stand-in | Pass with the stand-in; real inference under load not measured | Partial |
| NFR-05 Session isolation | 0 cross-session mix-ups | `test_other_session_cannot_see_or_change_a_drawing` | Pass | Pass |
| NFR-06 Controlled failures | Every failure ends as Failed; app keeps running; restart safe | `test_unexpected_error_ends_in_failed_drawing_not_a_crash`, `test_restart_marks_interrupted_drawing_failed`, FR-08 tests | Pass | Pass |
| NFR-07 No external AI service in use | No drawing leaves the Mac during use | `test_detector_disables_ultralytics_network_features`; code review: no cloud API | Local inference; library telemetry off. Training used a rented GPU once (Section 5) | Pass |
| NFR-08 Retention | 7-day deletion and immediate deletion | FR-22 and FR-23 tests | Pass | Pass |
| NFR-09 Core behaviour tests | 100% of status, annotation and export tests pass | whole suite | 55 of 55 with private inputs; 53 passed, 2 skipped without | Pass |
| NFR-11 Clean setup | A fresh copy installs and passes the tests from the README | fresh-copy check | Passed on 19 Nov ([Implementation Report §2.4](Submitted%20File/Implementation_Report.md)) | Pass |
| NFR-12 Memory | Peak memory of the AI part ≤ 24 GB | [`largest_drawings_run.txt`](Submitted%20File/evaluation/results/largest_drawings_run.txt) | Peak 2.85 GB | Pass |
| NFR-13 No crash in supervised use | App keeps running in a session | NFR-06 tests | Failures are handled, but there is no process supervisor (restart by hand) | Partial |
| NFR-14 Browsers | Works in desktop Chrome, Safari, Edge | Manual check | Checked in Chromium browsers only | Partial |
| NFR-15 Export time | Approve + export < 3 s | performance test | Slowest 1.36 s (19 Nov) | Pass (simulated) |

**Summary:** 37 rows: 27 pass (3 of them under simulated load), 7 partial, 3 fail. The 3 failures are features that were removed or not built (FR-06, FR-10/11, FR-13). They are not hidden errors in what was built.

---

## 2. Functional Testing

### 2.1 Test suite

The suite has 55 test cases in 4 levels. The website tests use a temporary SQLite database and folder per test ([`conftest.py`](Submitted%20File/tests/web/conftest.py)), so they never touch real data.

| Level | Where | Cases | What runs for real | What is replaced |
| --- | --- | --- | --- | --- |
| Unit | [`tests/core/`](Submitted%20File/tests/core/) | 28 | KKS parsing, tiling, rescaling, merging, marking, CSV | Nothing (one case needs the real model) |
| Integration | [`tests/web/`](Submitted%20File/tests/web/) except end-to-end | 24 | HTTP routes, database, worker logic, files, sessions | The detector returns 3 fixed tags; the worker runs jobs at once |
| End-to-end | [`test_end_to_end.py`](Submitted%20File/tests/web/test_end_to_end.py) | 1 | Real worker thread, real core: PDF rendering, rescaling, tiling, box mapping, merging, tag cropping, KKS parsing, review, approval, export | YOLO model and OCR engine (fixed outputs) |
| Performance | [`test_speed.py`](Submitted%20File/tests/performance/test_speed.py) | 2 | Real HTTP server, 6 clients | Generated blank pages, SQLite, a blocked processing stand-in |

### 2.2 Unit tests (core modules)

| Test file | Cases | What it checks |
| --- | --- | --- |
| [`test_read_tags.py`](Submitted%20File/tests/core/test_read_tags.py) | 10 | KKS code from OCR lines: system and equipment lines, plant digits, letter/number confusions fixed by position, a side letter; incomplete or unreadable text returns empty |
| [`test_same_as_training.py`](Submitted%20File/tests/core/test_same_as_training.py) | 12 | The app prepares images exactly like training: settings, tile positions for 7 page sizes, rescaled page pixel by pixel, merge rule; Ultralytics network features are off; with the private model, the same tags as the scored validation run |
| [`test_marking_export.py`](Submitted%20File/tests/core/test_marking_export.py) | 6 | Only Include tags marked, coloured by class; correct position on rotated PDF pages and other resolutions; unresolved items block export; CSV columns; missing page is an error |

### 2.3 Integration tests (website and database)

| Test file | Cases | What it checks |
| --- | --- | --- |
| [`test_upload_and_processing.py`](Submitted%20File/tests/web/test_upload_and_processing.py) | 14 | Upload → processing → In review; PDF pages; upload limits; failures, retry, restart; delete my data; 7-day clean-up; missing model |
| [`test_review_and_export.py`](Submitted%20File/tests/web/test_review_and_export.py) | 7 | Status changes, first values kept, edit log, typed codes, approval gate, reopen, export rules |
| [`test_access_and_isolation.py`](Submitted%20File/tests/web/test_access_and_isolation.py) | 2 | Another session cannot see or change a drawing; access code required |
| [`test_database_tables.py`](Submitted%20File/tests/web/test_database_tables.py) | 1 | No column name clashes with PostgreSQL system names (tests use SQLite, the app uses PostgreSQL) |

### 2.4 End-to-end test of the main workflow

[`test_upload_review_approve_export`](Submitted%20File/tests/web/test_end_to_end.py) follows the full user journey: upload a 2-page PDF → wait for In review → check box positions on the page → exclude a tag → type a code → approve with the missed-tag check → export → check the CSV and the number of marks on the PDF. It uses the real worker thread and the real core. Only the YOLO model and the OCR engine are replaced with fixed outputs, so the test is repeatable and needs no private files.

The workflow was also run by hand in the browser on real company drawings with the real model. There is no automated browser test (Section 5).

### 2.5 Negative tests

| Case | Expected behaviour | Test | Result |
| --- | --- | --- | --- |
| Wrong file type | Rejected with a message | `test_wrong_file_type_is_rejected` | Pass |
| File over 20 MB | Rejected | `test_too_large_file_is_rejected` | Pass |
| Broken file | Rejected; nothing stored | `test_broken_file_is_rejected_and_nothing_is_stored` | Pass |
| More than 10 pages | Rejected | `test_too_many_pages_are_rejected` | Pass |
| Second upload while one is processing | Refused | `test_one_upload_at_a_time` | Pass |
| Model file missing (unavailable dependency) | Drawing Failed with a clear message; site keeps working | `test_missing_model_file_fails_the_drawing_with_a_clear_message` | Pass |
| Detector raises an error | Drawing Failed; Retry works | `test_detector_failure_fails_the_drawing_and_retry_works` | Pass |
| Unexpected error in processing | Failed drawing, not a crash | `test_unexpected_error_ends_in_failed_drawing_not_a_crash` | Pass |
| Server restart during processing | Interrupted drawing marked Failed at start-up | `test_restart_marks_interrupted_drawing_failed` | Pass |
| Retry a drawing that did not fail | Refused | `test_only_failed_drawings_can_be_retried` | Pass |
| Unreadable or incomplete code | Left empty, not guessed | `test_kks_from_lines` (3 cases) | Pass |
| Status value that is not allowed | Refused | `test_only_include_or_exclude_can_be_set` | Pass |
| Export before approval, or with unresolved items | Refused | `test_export_needs_approval`, `test_unresolved_items_block_the_export` | Pass |
| Missing page during export | Error | `test_missing_page_is_an_error` | Pass |
| No access code / other session's drawing | Refused | `test_access_code_is_required`, `test_other_session_cannot_see_or_change_a_drawing` | Pass |
| Network mode without secrets | Refuses to start | Manual command, [`security_checks.txt`](Submitted%20File/evaluation/results/security_checks.txt) | Pass (exit code 1) |
| **Timeouts** | – | **Not tested** | See below |

**Timeouts.** Inference runs locally and makes no network calls, so there is no remote service that can time out during use. But there is also no time limit on one drawing: if the AI part hangs, the worker waits until the app is restarted, and then the drawing is marked Failed. This is not tested, and it is listed as a limitation.

### 2.6 Test summary and coverage

| Run | Cases | Passed | Failed | Skipped | Evidence |
| --- | --- | --- | --- | --- | --- |
| 8 Dec 2026, without private inputs (as anyone can run it) | 55 | 53 | 0 | 2 | [`coverage_run.txt`](Submitted%20File/evaluation/results/coverage_run.txt) |
| 8 Dec 2026, with the private model and drawings | 55 | 55 | 0 | 0 | [`tests_run_with_private_inputs.txt`](Submitted%20File/evaluation/results/tests_run_with_private_inputs.txt) |
| 19 Nov 2026, earlier suite with private inputs | 54 | 54 | 0 | 0 | [`tests_run.txt`](Submitted%20File/evaluation/results/tests_run.txt) |

The 2 skips need the fine-tuned model and the company drawings, which are confidential and not in Git. The skip is explicit, with its reason printed. One test was added after 19 November (`test_detector_disables_ultralytics_network_features`), which is why that run has 54 cases.

**Coverage** (line coverage with `pytest-cov`, application package `pid_scope`, run without private inputs):

| Module group | Statements | Missed | Coverage |
| --- | --- | --- | --- |
| `core/` (detection, reading, marking, pipeline) | 249 | 19 | 92% |
| `web/` (routes, worker, review, database, files) | 576 | 29 | 95% |
| `config.py` | 36 | 13 | 64% |
| **Total** | **861** | **61** | **93%** |

The per-file table is in [`coverage_run.txt`](Submitted%20File/evaluation/results/coverage_run.txt). The lowest file is `config.py` (64%): the missed lines are error messages for bad environment settings, which are checked by hand (network-mode refusal) rather than by tests. Coverage does not include the browser JavaScript or the training package.

---

## 3. AI Component Evaluation

### 3.1 What is evaluated

- **Detector:** YOLO11s, fine-tuned from COCO weights on company GT drawings. Two classes: *Control Valve* (KKS code `AA…`) and *Instrument DCS* (every other tag). Each page is scaled to a 3,508 px short side and cut into 1,024 px tiles with 256 px overlap; copies of the same tag are merged. Confidence threshold 0.25, class-agnostic NMS. Training record: [`yolo_training_args.yaml`](Submitted%20File/evaluation/results/yolo_training_args.yaml), [`yolo_training_epochs.csv`](Submitted%20File/evaluation/results/yolo_training_epochs.csv) (best epoch 35, early stop at 55).
- **Reader:** RapidOCR 3.10 (PP-OCRv5 mobile) inside each tag frame, then a KKS pattern check ([`read_tags.py`](Submitted%20File/src/pid_scope/core/read_tags.py)).

### 3.2 Data

- 50 company GT drawings with 2,577 tag boxes, labelled in Label Studio. A script made the first boxes; I reviewed every drawing. 74% of the boxes are unchanged from the script. Later checks corrected 23 wrong classes (0.9%).
- Split **by drawing**, with related pages kept together: 35 training, 8 validation (402 tags), 7 test (406 tags).
- All choices (model, threshold, merge rule) were made on validation. The test set was scored **once**, on 18 November 2026, with all settings frozen.

### 3.3 Metrics

A predicted box matches a label when IoU ≥ 0.5.
- **Found:** share of labelled tags matched by any box (any class).
- **Real boxes:** share of predicted boxes that match a tag.
- **Right class:** share of found tags with the correct class.
- **Precision / recall:** YOLO's usual definition, where a match also needs the right class. **mAP50** and **mAP50-95** are COCO-style.

### 3.4 Results

From [`yolo_rescore.txt`](Submitted%20File/evaluation/results/yolo_rescore.txt) (whole drawings, threshold 0.25):

| Measure | Validation (8 drawings) | **Test (7 drawings, used once)** | Target (FR-04) |
| --- | --- | --- | --- |
| Tags found | 100% | **96.8%** | ≥ 85% |
| Real boxes | 99.5% | **93.6%** | ≥ 85% |
| Right class | 100% | **92.1%** | ≥ 90% |
| Precision / recall | 0.995 / 1.000 | **0.862 / 0.892** | – |
| mAP50 / mAP50-95 | 1.000 / 0.991 | **0.881 / 0.723** | – |
| AP50 Control Valve / Instrument DCS | 1.000 / 1.000 | 0.906 / 0.857 | – |

Per test drawing:

| Drawing | Tags | Correct | Wrong class | False alarms | Missed |
| --- | --- | --- | --- | --- | --- |
| 2 | 26 | 26 | 0 | 1 | 0 |
| 3 | 68 | 68 | 0 | 0 | 0 |
| 20 | 96 | 96 | 0 | 1 | 0 |
| 21 | 71 | 71 | 0 | 1 | 0 |
| 22 | 3 | 3 | 0 | 0 | 0 |
| 39 | 46 | 33 | 0 | 14 | 13 |
| 45 | 96 | 65 | 31 | 10 | 0 |
| **All** | **406** | **362** | **31** | **27** | **13** |

**What this means.** On 5 of the 7 test drawings, all 264 tags were found with the right class, with 3 false alarms. Two drawings explain most of the loss:
- **Drawing 45:** all 96 tags were found, but 31 had the wrong class. Its tags are about 45 px high, against 104–118 px on similar drawings, so the text is too small after scaling. The validation set had no drawing like this, so only the test showed it. This is a real weakness of the model.
- **Drawing 39:** the labels cover two rows of a three-row frame, while the model boxes the whole frame, as the labelling rule says. So 13 correct boxes overlap their labels just under IoU 0.5 and count as both missed and false alarms. With IoU ≥ 0.3, all 46 tags match. This is a labelling problem, but I report the official score unchanged.
- Most other false alarms are framed pipe tags (`BR…`) and small symbols; the user marks them "not a tag".

### 3.5 Comparison with baselines

| Baseline | Data | Result | Fine-tuned system | Evidence |
| --- | --- | --- | --- | --- |
| **Majority class** (simple rule, fixed on validation: every tag is *Instrument DCS*) | Same 7 test drawings, 406 tags, given every tag for free | Right class for **47.0%** (191 of 406) | **92.1%** of found tags, and **89.2%** (362 of 406) of all tags found with the right class | [`baseline_majority.py`](Submitted%20File/evaluation/baseline_majority.py), [`baseline_majority.txt`](Submitted%20File/evaluation/results/baseline_majority.txt) |
| **Non-AI: template matching** (architecture phase) | 5 company tuning drawings, major equipment | Precision 0.021 (about 4 of 190 boxes correct) | – (different task) | [Architecture Report, Phase 4](Architecture%20Deliverable/architecture_deliverable/Architecture_Report.md) |
| **Pretrained detector: RF-DETR P&ID weights**, no fine-tuning | 5 company drawings (GT and ST), valve and instrument symbols | Recall 0.484, precision 0.622; 0 of 42 correct on a heavy-line ST sheet | 96.8% found, 93.6% real (test) | [Architecture Report, Phase 4](Architecture%20Deliverable/architecture_deliverable/Architecture_Report.md) |
| **Like-for-like:** first YOLO11s run, trained on the labels before correction | Same validation tiles (878 tag instances), threshold 0.25 | 2 class errors, 4 false alarms, 0 missed | 0 class errors, 2 false alarms, 0 missed | [`history.md`, Stage 5 entries of 2026-11-18](Implementation%20Deliverable/history.md) |

The majority-class baseline is the fair, same-data comparison: the class decision of the model is far better than a fixed rule (92.1% against 47.0%). The pretrained and template-matching rows measure symbols, not tags, on other drawings, so they are not a direct ranking. They show why I moved to fine-tuning.

### 3.6 KKS reading

From [`ocr_check_val.txt`](Submitted%20File/evaluation/results/ocr_check_val.txt) (8 validation drawings; the test drawings were not used for reading):
- **399 of 404 detections (98.8%)** were read as a complete KKS code. The other 5 stayed empty for the user to type.
- *Complete* does not mean *correct*. There is no typed answer key for the text. I checked correctness in two ways: a random sample of 40 codes checked by eye (all correct; a manual check, not saved as a file), and an automatic comparison of code and class (a valve must have an `AA` code). This comparison flagged 4 tags: 2 were OCR misreads (`AA` read as `AR`), and 2 were correct readings of pump tags that the labels call valves.

### 3.7 How wrong AI outputs are detected and handled

| Risk | How it is caught or handled | Where / test |
| --- | --- | --- |
| Weak or false boxes | Boxes under 0.25 confidence are dropped; the user marks a false box "not a tag", which removes it from counts and export | `detect_tags.py`; `test_export_files_contain_only_visible_items_and_mark_include` |
| The same tag found in two tiles | Merge step keeps the whole box over a cut copy | `test_merge_keeps_the_whole_box_over_a_cut_copy` |
| App and training prepare images differently (silent accuracy loss) | Tests compare settings, tile positions and rescaled pixels with the training code; with the model, the same tags as the scored run | `test_same_as_training.py` |
| Wrong or partial code | Each line must match the KKS pattern; common letter/number confusions fixed by position; a code missing a part is left **empty, never guessed** | `read_tags.py`; `test_kks_from_lines` |
| Wrong class | The code is shown next to the class (an `AA` code on an instrument is visible); the user can exclude or correct | review screen; `ocr_check.py` reports disagreements |
| Missed tag | Approval requires confirming a missed-tag check (but a missed tag cannot be added yet) | `test_approval_needs_the_missed_tags_check` |
| Any AI result changed by the user | System values kept next to user values; every edit logged | `test_exclude_keeps_first_status_and_is_logged`, `test_typed_tag_keeps_system_reading` |
| AI part fails or model missing | Drawing marked Failed with a message and Retry; the website keeps working. There is no second model as a fallback | `test_detector_failure_fails_the_drawing_and_retry_works`, `test_missing_model_file_fails_the_drawing_with_a_clear_message` |
| Result from an unknown model version | Model file and settings fingerprints stored on each drawing | `test_upload_review_approve_export` |

The main safety rule is that the system makes no scope decision itself. Every tag starts as Include, and the engineer reviews and approves every drawing.

---

## 4. Non-Functional Testing

| NFR | Measure | Result | Target | Evidence |
| --- | --- | --- | --- | --- |
| NFR-02 Response time | 95th percentile of 198 actions by 6 users | 0.642 s (19 Nov); 0.618 s (8 Dec). Median 0.010 s; slowest 1.76 s | < 3 s | [`performance_run.txt`](Submitted%20File/evaluation/results/performance_run.txt), [`tests_run_with_private_inputs.txt`](Submitted%20File/evaluation/results/tests_run_with_private_inputs.txt) |
| NFR-15 Export time | Approve + export, slowest of 6 | 1.36 s | < 3 s | [`performance_run.txt`](Submitted%20File/evaluation/results/performance_run.txt) |
| NFR-03 Processing time | Detection + reading per drawing | Mean 4.6 s (8 validation drawings); 18.6 s on the densest (225 tags); 5.8 s on the largest page (18,728 × 9,356 px) | ≤ 180 s | [`ocr_check_val.txt`](Submitted%20File/evaluation/results/ocr_check_val.txt), [`largest_drawings_run.txt`](Submitted%20File/evaluation/results/largest_drawings_run.txt) |
| Throughput | Drawings per minute | One drawing at a time. About 13 per minute **estimated** from the 4.6 s mean; not measured separately | – | derived |
| NFR-12 Resource use | Peak memory of the process on the two largest drawings | 2.85 GB | ≤ 24 GB | [`largest_drawings_run.txt`](Submitted%20File/evaluation/results/largest_drawings_run.txt) |
| NFR-06 Recovery after failure | Restart during processing; detector error then retry; unexpected error | Drawing marked Failed at start-up; Retry works; no crash | All controlled | `test_restart_marks_interrupted_drawing_failed` and the FR-08 tests |
| NFR-05 Isolation | Second session tries to open and change a drawing | Refused | 0 mix-ups | `test_other_session_cannot_see_or_change_a_drawing` |
| Security: access | Request without the access code | Refused | Refused | `test_access_code_is_required` |
| Security: network mode | Start in network mode without `ACCESS_CODE` and `SESSION_SECRET` | Refuses to start (exit code 1) | Refuse | [`security_checks.txt`](Submitted%20File/evaluation/results/security_checks.txt) |
| NFR-07 Confidentiality | Library network features and telemetry during use | Off (checked by test) | Off | `test_detector_disables_ultralytics_network_features` |
| Security: input | Wrong, broken or too-large files | Rejected before processing; nothing stored | Rejected | FR-01 tests |
| Code quality | Ruff lint | All checks passed | No errors | [`security_checks.txt`](Submitted%20File/evaluation/results/security_checks.txt) |

**How the load test works.** [`test_speed.py`](Submitted%20File/tests/performance/test_speed.py) starts a real HTTP server with SQLite. Six scripted users open, change, view and export generated blank A1 pages (9,934 × 7,016 px) with 120 generated tags each, while a blocked reader stands in for a drawing being processed. So it measures the website and export, not real AI inference under load or PostgreSQL. This is why NFR-02 is marked "Pass (simulated)".

---

## 5. Limitations

### 5.1 Limitations of the system

- A missed tag cannot be added, and boxes cannot be moved or resized (FR-10, FR-11). A class cannot be changed (FR-13).
- Class errors on drawings with very small tags (drawing 45). The planned fix is to check the class against the KKS code.
- No time limit on processing one drawing (Section 2.5).
- One laptop, one drawing at a time, plain HTTP on a trusted network, no process supervisor.
- Steam-turbine (ST) drawings are out of scope.

### 5.2 Limitations of the testing

- **Small data from one plant:** 7 test drawings (406 tags). Some labels are still inconsistent (drawing 39). The results may not hold for other plants or drawing styles.
- **No user study:** whether engineers finish drawings faster is expected, not measured.
- **No automated browser tests:** the review screen (FR-16) and browser support (NFR-14) were checked by hand only.
- **OCR correctness** is checked by a 40-tag sample by eye and a code/class comparison, not by a full answer key.
- **No CI server:** tests run locally with one command.
- The private-input tests can only be repeated by someone who has the confidential model and drawings.
- **Training exception:** detection and reading run only on the Mac. The model was trained once on a rented cloud GPU (RunPod A100), with permission, using greyscale tiles and labels; this is outside the "no external AI service in use" requirement, which covers use of the system.

### 5.3 Measured results and estimates

| Measured (saved evidence) | Estimated (not measured) |
| --- | --- |
| All detection, reading, timing, memory, test and coverage numbers in Sections 2–4 | Manual effort of about 10 minutes per drawing (from observation), and the 167 hours per 1,000 drawings calculated from it |
| | Throughput of about 13 drawings per minute (derived from the measured mean) |
| | That the system saves engineers time overall |

### 5.4 Mocked or simulated components

| Where | What is replaced | Why |
| --- | --- | --- |
| Website integration tests | Detector returns 3 fixed tags; worker runs jobs at once; SQLite instead of PostgreSQL | Fast, repeatable, no private files |
| End-to-end test | YOLO model and OCR engine return fixed outputs (everything else is real) | Repeatable without the confidential model |
| Performance test | 6 scripted users; generated blank pages and tags; blocked processing stand-in; SQLite | Measures the website under load; not real inference or PostgreSQL throughput |

---

## 6. How to Reproduce

### 6.1 Environment

- macOS on Apple Silicon (tested on M4 Max, 36 GB). Other machines were not tested; without the Mac GPU the detector uses the CPU.
- [uv](https://docs.astral.sh/uv/) (tested with 0.13.5) and Python 3.12 or newer (tested with 3.14.4). `uv sync` installs the exact locked versions from `uv.lock`.
- The tests need **no PostgreSQL**: they use temporary SQLite databases. PostgreSQL 18 is only needed to run the app itself (see the [README](Submitted%20File/README.md)).
- RapidOCR may download its small models on first use (internet needed once).

### 6.2 Commands (no private files needed)

```bash
cd "Submitted File"
uv sync

# Full test suite (expected: 53 passed, 2 skipped)
uv run pytest -v -rs

# Same suite with the coverage report (pytest-cov is added only for this run)
uv run --with pytest-cov pytest -v -rs --cov=pid_scope --cov-report=term

# Lint
uv run ruff check

# Detector scores from the saved predictions (no drawings or weights needed)
uv run python -m evaluation.rescore_yolo

# Majority-class baseline
uv run python -m evaluation.baseline_majority

# Six-user response time (prints the p95)
uv run pytest -s tests/performance

# Network mode refuses to start without secrets (run with no .env file; expected: message and exit code 1)
env -u ACCESS_CODE -u SESSION_SECRET bash run_local.sh --lan; echo "exit code: $?"
```

### 6.3 Commands that need the confidential files

These need the fine-tuned model at `training/runs/fixed/weights/best.pt` and the company drawings in `training/images/` (both kept out of Git). Only an authorised person can run them.

```bash
cd "Submitted File"

# All 55 tests, including the same-tags check (needs Apple MPS) and the real-core timing
uv run pytest -v -s -rs

# KKS reading on the 8 validation drawings
uv run python -m evaluation.ocr_check
```

The training and whole-drawing evaluation commands are in the [README training guide](Submitted%20File/README.md#training-guide). Please do not run the test split again for tuning: it was used once, and running it again for choices would make the test result meaningless.
