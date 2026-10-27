# Project History

### 2026-10-26 | Manual Add Equipment Added to Scope

**Category:** Scope Change

**Status:** Selected

**Summary:** Users can draw a box to add equipment the detector missed, choose its type and set Include/Exclude. Users can also move/resize any box, mark a false detection as "Not equipment" (kept, undoable), and correct a detected item's type (the rules then suggest a new status).

**Reason:** Professor's feedback point 6: the proposal's review workflow could not correct missed detections, the most important detection error.

**Outcome / Next Direction:** Moves from "future work" in the proposal to the full system. Interfaces defined in Phase 5.

### 2026-10-26 | Manual KKS/Tag Entry and Correction

**Category:** Scope Change

**Status:** Selected

**Summary:** The KKS/tag of any item can be typed or corrected at any time, and the OCR value is kept separately. A missing KKS on an Include item shows a warning at approval but does not block it.

**Reason:** Professor's feedback point 7: equipment identity matters to the VR workflow even when OCR fails.

**Outcome / Next Direction:** Open question: whether the VR team needs only the marked drawing or also a KKS list. Both are supported by the exports (annotated PDF, CSV of all items, CSV of Include items).

### 2026-10-26 | Progressive Three-Stage Equipment Selection

**Category:** Decision

**Status:** Selected

**Summary:** The final system applies type-only rules first, then nearby text/OCR, then a context-aware method, and only for items still in Review. Later stages never overturn an earlier Include/Exclude. Unresolved items stay Review. Separately, all three approaches are evaluated independently on the same held-out drawings.

**Reason:** Professor's feedback point 4: many decisions need process context, and the three approaches must be compared.

**Outcome / Next Direction:** Context-aware method to be chosen in Phase 3. Earlier "optional VLM/topology" idea superseded.

### 2026-10-26 | Equipment-Selection Rule Basis

**Category:** Decision

**Status:** Selected

**Summary:** Use the updated 31-rule criteria draft in simplified form: only rules whose evidence the system can supply are applied, everything else goes to Review. Unknown valve function goes to Review. Actuated valves are Include by type (original baseline rule), pipe fittings are Exclude by type. No GT/ST-specific rules. Each item shows its rule ID and reason. Rules stay labelled as a draft needing engineering validation.

**Reason:** Keeps the GT/ST lessons while staying feasible for one semester and avoiding forced decisions.

**Outcome / Next Direction:** Draft Include/Exclude/Review table recorded in the Phase 1 specification.

### 2026-10-26 | Evaluation Approach and Workflow Study

**Category:** Decision

**Status:** Planned

**Summary:** Reference labels come from the department's existing original/annotated P&ID pairs: marked = Include, unmarked = Exclude, with criteria-supported but unmarked items listed as annotation discrepancies. The 13 pairs used to develop the criteria are excluded from the held-out set. Target: at least 60% correctly assisted, with a false-Exclude cap set after baseline testing. False Excludes are broken down by rule, type and stage. The project owner runs the manual vs AI-assisted study on comparable drawing sets, measuring total time, correction time, missed equipment, false exclusions and output quality.

**Reason:** Professor's feedback point 5, and avoiding labelling from scratch.

**Outcome / Next Direction:** Detailed evaluation and study design in Phase 7.

### 2026-10-26 | Users, Data Handling and Performance Targets

**Category:** Decision

**Status:** Selected

**Summary:** 5–6 users (classmates and project owner) with identical permissions. Classmates take part only in the supervised multi-user demo, not in labelling or accuracy evaluation. Company drawings are allowed for development, evaluation and demo. No access control beyond anonymous sessions. Session data is deleted after 7 days of inactivity, and users can delete their own data. Targets: 95% of non-AI requests under 3 s with 6 users, designed for 10, AI processing at most 3 min per page (provisional), peak AI memory at most 24 GB.

**Reason:** Rubric requires measurable targets; confidentiality of company drawings.

**Outcome / Next Direction:** AI time and parallel job limit confirmed in Phase 4 testing. Phase 1 specification approved; Phase 2 not started.

### 2026-10-26 | Procrastinate Selected as Background Job Queue

**Category:** Decision

**Status:** Selected (user-approved)

**Summary:** Background processing jobs are managed by Procrastinate, a job-queue library that stores its jobs in our existing PostgreSQL database. PostgreSQL remains the main database. Alternatives compared: a custom job queue built on PostgreSQL (least dependencies, but all job handling written and maintained by us), Celery or Dramatiq with Redis (industry standard, but adds a Redis service the proposal wanted to avoid), and FastAPI in-process background tasks (jobs lost on restart and AI work competing with the web app).

**Reason:** An established library reduces custom code, implementation complexity and maintenance risk, especially since AI will write most of the code. It reuses PostgreSQL and already provides job management, retries, periodic tasks and worker support.

**Outcome / Next Direction:** Compatibility (PostgreSQL 18, Python 3.13, synchronous AI tasks) and recovery after a crash or restart must be validated in Phase 4.

### 2026-10-26 | Synchronous Export and Export Performance Clarification

**Category:** Decision

**Status:** Selected

**Summary:** Annotated PDF, CSV of all items and CSV of Include items are generated directly by the web application when requested, not as background jobs. Approved Phase 1 amendment: the 95% under 3 s target applies to normal interactive actions, and simple PDF and CSV exports should also aim for under 3 s. Large or complex annotated exports are excluded from the 3 s target and measured separately (new provisional requirement NFR-15). The criteria separating simple from large/complex exports are set during validation.

**Reason:** Export does not use AI and is usually quick, so a background job adds complexity. But a large annotated drawing may not reliably finish in 3 s, so, like AI processing, its time is measured before a target is set. Exports must not slow down other users' normal actions.

**Outcome / Next Direction:** Export time and its effect on other users measured in Phase 4. If it fails, exports move to a background job.

### 2026-10-26 | PDF-Only Uploads and PyMuPDF Without Pillow

**Category:** Scope Change

**Status:** Selected

**Summary:** Only PDF files can be uploaded; PNG, JPG and TIFF uploads are removed from the scope. The approved Phase 1 upload requirement, scope wording and the assumption about image inputs were amended. Page images for the AI and the review screen (a full-resolution image and a smaller overview) are produced with PyMuPDF only, without an extra image library.

**Reason:** All department drawings are PDFs, so image input support is unnecessary. PyMuPDF can render a page at different resolutions, which covers both display levels with exact coordinate conversion. An extra dependency is added only if Phase 3 or 4 shows a specific need.

**Outcome / Next Direction:** Coordinate accuracy between page images and the exported PDF to be checked in Phase 4.

### 2026-10-26 | Phase 2 Technology and Architecture Decisions

**Category:** Decision

**Status:** Selected

**Summary:** One codebase running as a web application and separate background workers (no separate services). FastAPI backend, PostgreSQL 18 database, React web interface with an interactive drawing canvas, Python 3.13. One processing job per drawing page; users' pages are processed in turn; no automatic retry (the user retries or reviews manually); 10-minute limit per page; the number of parallel workers starts at one and is set after Phase 4 measurements. Each anonymous session is identified by a secure browser cookie, and every data access is restricted to its own session, with automated tests. Files are kept in local storage. One page image is shared by the AI and the review screen, with an overview for zooming out. The selection rules form one shared component used by both the workers and the web application. 14 Architecture Decision Records document the choices.

**Reason:** Simplest architecture that meets the Phase 1 requirements for one developer on one laptop, without adding unproven services.

**Outcome / Next Direction:** Phase 2 approved. Open points (job-queue behaviour, time limit, export time, browser memory, coordinate accuracy, worker count) are validated in Phase 4; image resolution and model compatibility in Phase 3. Phase 3 not started.

### 2026-10-26 | Pretrained Models Only, No Fine-Tuning

**Category:** Decision

**Status:** Selected

**Summary:** No AI model will be trained or fine-tuned. Only pretrained models, and local VLMs, are used as published. Replaces the earlier "limited fine-tuning as a justified fallback".

**Reason:** Not enough data: the 69 available drawing pairs are needed for examples, rule development and evaluation.

**Outcome / Next Direction:** Equipment types that no pretrained model covers are handled by Manual Add and Review.

### 2026-10-26 | Equipment Detection Strategy (Provisional)

**Category:** Decision

**Status:** Selected (provisional, pending Phase 4 validation)

**Summary:** A published RF-DETR P&ID detector (`dimtri009`) finds valves, fittings and instruments. Major equipment (pumps, tanks, heaters, heat exchangers, filters, motors) is found by OWLv2 one-shot detection from a small library of example crops (3–5 per class) that the project owner cuts from the 13 unmarked drawings. Template matching and a local VLM are compared against it in Phase 4.

**Reason:** No public pretrained P&ID detector covers both major equipment and valves/instruments, and fine-tuning is excluded.

**Outcome / Next Direction:** Coverage, accuracy, time and memory tested in Technical Validation 1.

### 2026-10-26 | Local VLM Not Used as the Primary Detector or Decision-Maker

**Category:** Decision

**Status:** Rejected (as primary approach); small VLM probe planned for Phase 4

**Summary:** Using only a local VLM (e.g., Qwen3.5-9B) to find equipment and decide Include/Exclude/Review was considered and rejected as the main approach. A VLM remains the fallback for the context stage.

**Reason:** Published benchmarks show poor box accuracy and near-chance connectivity reading for small VLMs; decisions would not be traceable to rule IDs; large drawings would need too many VLM calls.

**Outcome / Next Direction:** A small VLM probe in Phase 4 adds measured evidence on the owner's drawings.

### 2026-10-26 | Text Reading and Context Method (Provisional)

**Category:** Decision

**Status:** Selected (context method provisional, pending Phase 4 validation)

**Summary:** KKS/tag text is read from the PDF's own text layer when available, otherwise with PaddleOCR. The context-aware stage uses geometric line tracing to decide manual valves (main path, instrument branch, drain/vent end), otherwise Review.

**Reason:** PaddleOCR was the proposal's candidate and supports this Mac. Line tracing is explainable and cannot invent equipment, while small VLMs perform poorly on connectivity.

**Outcome / Next Direction:** Tested on the owner's drawings in Phase 4. If line tracing is not satisfactory, a local VLM or a hybrid will be explored.

### 2026-10-26 | Drawing Sizes, Render Resolution and Data Split

**Category:** Decision

**Status:** Selected

**Summary:** Many GT drawings are A1 or larger scans at 400 DPI, contradicting the Phase 2 assumption that most drawings are A3 or smaller. Pages are rendered at their native resolution, capped at 300 DPI. Drawing use: 13 unmarked pairs for example crops and Phase 4 tests, 13 rule-development pairs for rule tests and threshold tuning, about 43 marked pairs for held-out evaluation only.

**Reason:** Avoids oversized images while keeping small tags readable; keeps evaluation drawings separate from anything used for tuning.

**Outcome / Next Direction:** Processing time and browser display for A1 pages measured in Phase 4. Only about 6 ST drawings are in the held-out set (limitation).

### 2026-10-26 | Instrument Decisions Moved to the Text Stage

**Category:** Decision

**Status:** Selected

**Summary:** Instrument symbols are no longer Included by type alone. They stay Review at the type stage, and the text stage decides from the code in the instrument bubble (field codes Include, controller/alarm/switch codes Review). Panel symbols are Excluded only when confirmed as DCS or logic symbols. Phase 1 rule table amended.

**Reason:** Later stages never overturn earlier decisions, so an instrument Included by type could never be sent back to Review by its controller code.

### 2026-10-26 | Phase 3 AI/ML Architecture Approved

**Category:** Decision

**Status:** Selected

**Summary:** The Phase 3 AI/ML architecture was approved: pipeline, model and OCR choices, thresholds, fallbacks, the design of the three-approach comparison and eight new decision records. Earlier phases were amended for no fine-tuning, the A1 drawing sizes and the added image-processing libraries.

**Outcome / Next Direction:** Detector, major-equipment and context-stage choices remain provisional until Phase 4 Technical Validation 1. Phase 4 not started.

### 2026-10-27 | Phase 4 Technical Validation Plan Approved

**Category:** Decision

**Status:** Planned

**Summary:** Phase 4 runs both experiments in full. Technical Validation 1 tests all seven planned AI parts (two detectors, template matching, a local VLM probe, OCR, line tracing, environment) on 3–5 rule-development drawing pairs, using the marks in the annotated copies as the reference, plus a short local check by the owner. Technical Validation 2 tests the web application, database and background jobs, including failure cases, export timing, worker count, coordinate accuracy and browser memory. Pass/fail limits were fixed before any test. Target time per A1 page set at 7 minutes instead of 9.5.

**Reason:** Evidence is needed before the provisional AI and job-queue choices are confirmed. Fixing limits in advance avoids adjusting them after seeing results. 9.5 minutes was too close to the roughly 10 minutes an engineer spends per drawing.

**Outcome / Next Direction:** Drawings stay confidential: the AI assistant does not view drawing images, and only numbers go into the submission. The held-out evaluation set is not used. Exemplar crops are proposed by a script and approved by the owner.

### 2026-10-27 | Exemplar Crops Selected by the AI Assistant

**Category:** Decision

**Status:** Selected

**Summary:** The owner allowed the AI assistant to view the exemplar candidate crops, which show only small pieces of the drawings, and to choose the exemplars itself. 24 exemplars were chosen from the unmarked drawings (pumps, motors, tanks, filters, heaters, heat exchangers). The full drawings and the review regions are still not viewed by the assistant.

**Reason:** The candidate crops contain no confidential content, and this saves the owner's time.

### 2026-10-27 | Technical Validation 2: Web Application, Database and Background Jobs

**Category:** Experiment

**Status:** Successful

**Summary:** The selected web framework, database and job queue were tested together, including failure cases. All 9 scenarios passed on the first run: results saved and retrieved; no stray records after a failed upload; invalid files rejected; a failed drawing is not retried automatically, but the user's retry works; a hung drawing is stopped at the time limit; a crashed worker's drawing is marked Failed 37 s after restart; other sessions cannot see a user's data; a stopped database gives a clear error. With 6 users, an AI process and continuous exports running, normal actions stayed under 0.25 s, and exports took about 0.1 s. A full-resolution A1 drawing displayed smoothly in the browser using under 1 GB.

**Outcome / Next Direction:** The Phase 2 technology and job-handling decisions are supported by measurements. A process supervisor is needed to restart a worker after a time-out (Phase 6).

### 2026-10-27 | Technical Validation 1: AI Models on Real Drawings

**Category:** Experiment

**Status:** Failed (partly)

**Summary:** The provisional AI choices were tested on five rule-development drawings, using the marks in the annotated copies as the reference. Time and memory targets were met easily (A3 page under 1 minute, A1 page about 1.3 minutes, 4.4 GB). The valve detector finds valves with reasonable precision but missed about half of the marked valves and instruments and failed on one ST drawing style. No training-free method found major equipment: OWLv2, template matching and the local VLM all produced mostly wrong boxes. The planned OCR library was far too slow on this Mac (8.6 minutes for one page); the same models through a lighter runtime took under 1 minute with the same results. The line-tracing context method made mostly wrong decisions. Two parallel workers slowed each page by 1.6 times. Precision was judged by the AI assistant with the owner's permission.

**Reason:** Phase 3 left these choices provisional until real drawings were tested.

**Outcome / Next Direction:** Gates for timing, memory, environment and coordinates passed; gates for the detector, major equipment, text coverage and line tracing failed. Proposed changes (keep the valve detector, add major equipment manually, change the OCR runtime, turn off or replace line tracing, one worker) await the owner's decision.

### 2026-10-27 | Phase 4 Results Accepted; Failed AI Tests Kept Open

**Category:** Decision

**Status:** Selected

**Summary:** The owner approved Phase 4. Text reading switches to a lighter runtime (RapidOCR with the mobile PP-OCRv5 models) because the planned PaddleOCR library was far too slow on this Mac. One background worker is used. The time target is confirmed for A3 pages, with a 7-minute target for A1 pages. Large exports need no separate time target. The validated job-handling methods and the full-resolution drawing display are kept. The detector, major-equipment and line-tracing choices are not changed: they stay provisional with their failed test results. No further experiments are run before submission.

**Reason:** Measured evidence from both technical validations. The owner prefers to discuss the failed AI tests with the professor before abandoning the detection models or making manual addition the main solution.

**Outcome / Next Direction:** The failed tests are documented honestly in the deliverable. After submission, the owner discusses them with the professor, investigates the causes and decides the next technical steps.

### 2026-10-27 | Last Write Wins for Simultaneous Edits

**Category:** Decision

**Status:** Selected

**Summary:** If the same item is edited at the same time (for example, from two browser tabs), the later edit is kept. Both edits stay in the change log. A version check that rejects the older edit was considered and not chosen.

**Reason:** It is simpler, and with only a few users, conflicting edits are unlikely.

**Outcome / Next Direction:** Part of the Phase 5 interface design.

### 2026-10-27 | Phase 5 Interfaces, Workflow and Data Approved

**Category:** Decision

**Status:** Selected

**Summary:** The owner approved how the parts of the system communicate, how a drawing moves through review, and how data is stored and deleted. Main decisions:
- Drawing states are Queued, Processing, Failed, In review, Approved and Exported. "Saved for later" simply means the drawing stays In review.
- Reopening an approved drawing keeps the export records but deletes the old files, so an outdated drawing cannot be sent by mistake.
- Exports are per drawing page. The CSV shows only the final status.
- After a type correction, the rules' new suggestion is applied directly, and the user can still change it.
- An upload with any invalid file is rejected as a whole.
- A user can delete a single uploaded file. Deleting data is always allowed, even while a drawing is being processed.
- The system records review timing so the owner can download it for the manual vs AI-assisted study.

**Reason:** Gives another engineer complete contracts and storage rules while keeping the design simple for a few users on one laptop.

**Outcome / Next Direction:** Diagrams are left to Phase 8. Ports, backups and security hardening move to Phase 6. Phase 6 not started.

### 2026-10-27 | One Single-Page PDF per User at a Time

**Category:** Scope Change

**Status:** Selected

**Summary:** Each user uploads one single-page PDF at a time. A new upload is accepted only after the user's previous drawing has finished processing. This replaces the earlier limit of up to 5 files with up to 10 pages each.

**Reason:** All of the owner's drawings are single-page PDFs, and it keeps the shared queue short during the multi-user demo. The owner first remembered processing as slow. The measured time with the selected text-reading runtime is under 1.3 minutes per page, so 6 users with one page each wait at most about 8 minutes.

**Outcome / Next Direction:** Amends the upload requirement and the Phase 5 upload interface once Phase 6 is approved.

### 2026-10-27 | Plain HTTP on University Wi-Fi, Network Access Only During Supervised Sessions

**Category:** Decision

**Status:** Selected

**Summary:** Classmates connect over plain HTTP on the university Wi-Fi. The system is reachable from the network only during supervised test and demo sessions; the rest of the time it is reachable only from the laptop itself. Encrypted HTTPS was considered and not chosen. No backup of session data is kept.

**Reason:** Simplest setup for a short supervised demo. The owner accepts the risk that, during a session, others on the same Wi-Fi could reach the site or read unencrypted traffic.

**Outcome / Next Direction:** Recorded as an accepted risk in the Phase 6 security design. Whether the university Wi-Fi allows devices to reach each other must be checked before the demo.

### 2026-10-27 | Phase 6 Deployment, Security and Lifecycle Approved

**Category:** Decision

**Status:** Selected

**Summary:** The owner approved how the system runs, is protected, monitored and released:
- Everything runs directly on the laptop with no containers. A process manager restarts the web application and the AI worker if they stop, and the database runs as a local service.
- There are separate development, testing and demo setups. The demo runs from a fixed release version.
- Monitoring uses simple log files and a summary command with warning limits.
- Automated tests run on GitHub on every change, without drawings or models. AI tests run only on the laptop.
- A new demo version is released only if all tests pass, AI changes do not make results worse on the held-out drawings, and the owner approves. Rolling back means returning to the previous version.
- Experiments are recorded as small result files in Git.

**Reason:** Keeps the system simple to run and maintain on one laptop, while keeping confidential drawings off GitHub and making every release traceable and reversible.

**Outcome / Next Direction:** Nothing is run yet, because the application is not built; setup and recovery are specified as planned tests. Phase 7 (testing and evaluation plan) not started.

### 2026-10-27 | Evaluation and Study Design Decisions

**Category:** Decision

**Status:** Planned

**Summary:**
- The AI is evaluated over every item marked in the department's annotated copies, plus every detection that matches no mark (counted as Exclude). Equipment missed by both the annotation and the detector cannot be counted; this is stated as a limitation.
- The maximum acceptable false-Exclude rate and the way to measure KKS accuracy stay open. They will be decided after discussing the Phase 4 test results with the professor.
- The held-out evaluation, the three-approach comparison and the manual vs AI-assisted study run after the system is built.
- In the study, the manual condition uses the same system with the AI turned off. The study uses two matched sets of 5 drawings.
- The main web workflow gets automated browser tests.

**Reason:** No labelling from scratch is needed, and the comparison stays fair because both study conditions use the same tool. Decisions that depend on the failed Phase 4 tests wait for the professor's input.

**Outcome / Next Direction:** Detailed in the Phase 7 testing and evaluation plan.

### 2026-10-27 | Phase 7 Testing and Evaluation Plan Approved

**Category:** Decision

**Status:** Planned

**Summary:** The owner approved the plan for verifying the system:
- Software tests at ten levels, including automated browser tests, failure and security tests, and a supervised session with classmates.
- A held-out AI evaluation, in which each item gets one outcome (correct, false Include, false Exclude, Review or missed) and the 60% target applies to the final system.
- A fair comparison of the three selection approaches on the same AI outputs.
- The manual vs AI-assisted study with two matched sets of 5 drawings, done by the owner.
- Results reported with confidence ranges per drawing.
- In the study, the time spent correcting is measured from opening the review to approval.

**Reason:** Gives clear, repeatable checks for every requirement and answers the professor's points 4 and 5, without presenting anything as a result before the system is built.

**Outcome / Next Direction:** All evaluations run after implementation. The false-Exclude limit and the way to measure KKS accuracy stay open until after the professor discussion. The Phase 4 results show that the 60% target is at risk. Phase 8 (diagrams and final document) not started.

### 2026-10-27 | Fixes After an External Review of the Architecture

**Category:** Decision

**Status:** Selected

**Summary:** An independent review of the Phase 8 draft found design gaps and reproducibility problems. The owner asked for all of them to be fixed, except the open AI decisions that wait for the professor. The main changes:
- "Not installed" text or a KKS–type conflict now sends even an already-decided item (for example a pump) to Review, instead of being ignored.
- The 60% target must also be met on the marked equipment alone, so Excluding false detections cannot pass it.
- The time-limit guard now always stops a stuck worker, even if the database is down.
- An upload can now skip the AI, which the manual condition of the review study needs.
- After restoring a database backup, a new check removes references to files that no longer exist.
- The held-out set is 45 drawings, not about 43.

**Reason:** These gaps would have made the design inconsistent or the validation hard to repeat.

**Outcome / Next Direction:** The second validation was run again on a brand-new database after its two code fixes: all 10 tests passed. Phase 8 still awaits approval; the PDF and submission zip are not built yet.

### 2026-10-27 | Submission Package Without a PDF

**Category:** Decision

**Status:** Selected

**Summary:** The owner decided not to produce a PDF of the architecture report. The submission is one zip of the architecture folder: the Markdown report, the diagrams (SVG only) and the two technical validations with their code and results. The diagram source files stay outside the submission folder.

**Reason:** One picture file per diagram keeps the submission simple; the PDF was not needed.

**Outcome / Next Direction:** The zip was built and checked (88 files, about 0.5 MB, no confidential files). Phase 8 still awaits approval.
