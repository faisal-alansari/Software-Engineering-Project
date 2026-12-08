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

### 2026-11-08 | Per-Model Study on One Simple Drawing

**Category:** Experiment

**Status:** Planned

**Summary:** The owner decided to study each AI model in the project on its own, by testing it on one simple P&ID, to see how accurate each one is (for example, how often the OCR reads the KKS numbers).

**Reason:** The models did not work well in the Phase 4 tests, and it was not clear which model caused which errors.

**Outcome / Next Direction:** How the study is run is being discussed. No tests run yet.

### 2026-11-09 | OCR Tested Alone on G2 Against a KKS Answer Key

**Category:** Result

**Status:** Successful

**Summary:** The first per-model test checked only the OCR on drawing G2 (Drainage System), against an answer key of 17 KKS boxes (14 equipment tags, 3 title-block system fields). The OCR found all 14 equipment tags and read every character correctly. 13 of 14 came out as one complete KKS; for the last one, both lines were read correctly but not joined, because the two lines are slightly offset. No wrong KKS was produced anywhere on the page.

**Reason:** To see whether the OCR itself was responsible for the weak Phase 4 KKS result.

**Outcome / Next Direction:** On G2, reading KKS is not the problem; the remaining gap is joining two-line tags. G2 was also a Phase 4 drawing, so this result is optimistic. The next models are still to be tested.

### 2026-11-09 | RF-DETR Tested Alone on G2 Against a Symbol Answer Key

**Category:** Result

**Status:** Successful

**Summary:** The valve/instrument detector was tested on G2 against an answer key of 9 valves and 4 instruments. With the Phase 4 settings it found 8 of 9 valves and none of the 4 instruments, with 4 false boxes. Image size turned out to matter: valves are found well on a sharper image, while instruments (larger round symbols) are only found on a smaller copy of the page. Running the detector twice (one setting for valves, one for instruments) found all 13 symbols with 2 false boxes. Fittings were not counted, and the detector labels all instruments as panel-mounted, which was not verified.

**Reason:** To see whether the detector itself caused the weak Phase 4 detection result, and whether settings alone can improve it.

**Outcome / Next Direction:** Promising, but the settings were chosen on this same drawing, so they must be confirmed on another drawing before they are trusted.

### 2026-11-09 | RF-DETR Settings From G2 Checked on G3

**Category:** Result

**Status:** Inconclusive

**Summary:** The two-pass detector settings tuned on G2 were checked on G3 (Fuel Oil System, page 5), using the department's 35 marks as a rough reference because G3 has no answer key yet. On G2 this rough reference gave the same numbers as the owner's answer key. On G3 the tuned settings found 17 of 21 valves and 5 of 9 instruments, against 18 of 21 and 3 of 9 with the Phase 4 settings. The gain seen on G2 mostly did not carry over.

**Reason:** To check whether settings chosen on one drawing work on another.

**Outcome / Next Direction:** Instruments remain the main weakness of the detector; valve detection is reasonable on both drawings. Settings should be chosen across several drawings, not one.

### 2026-11-10 | Single Final Equipment-Selection Criteria

**Category:** Decision

**Status:** Selected

**Summary:** The original criteria and the updated 31-rule draft were merged into one final version, `equipment_selection_criteria_final.md`, which is now the only criteria for the project. The project owner decided every conflict between the two versions. Main changes: relief and safety valves, physical field switches, sight glasses and hydraulic trip valves are Include. Check valves, terminal boxes, alarms/controllers and not-installed, optional or spare items are Exclude. Drain, vent and bypass valves are Exclude unless an operating role is clearly shown, even when actuated. Instrument isolation valves are Exclude with no GT exception. Motors and built-in heaters belong to their parent item. An item that would be Include but has no readable tag goes to Review. The equipment type is taken from the KKS code first, then from the symbol, and a disagreement goes to Review. Marks are one colour, around the tag block only. The criteria are no longer labelled as a draft.

**Reason:** The two versions disagreed in many places, and the project needs one clear set of criteria with exactly one status for every item.

**Outcome / Next Direction:** The two old criteria files are superseded and will be removed by the owner. The report, phase documents and validation code still use the old rules; the required updates are listed in `criteria_final_change_list.md` and are a separate step.

### 2026-11-10 | Scope Change Considered: Public P&IDs With an LLM-Only Approach

**Category:** Proposal

**Status:** Proposed

**Summary:** For the implementation phase, the owner is considering moving to the public P&ID folder (12 OPEN100 power-plant drawings and 500 synthetic drawings, each with a graph file of symbol boxes and connections) and using only an LLM to read each drawing, follow its connections and apply the final criteria. The owner is also considering marking around the equipment symbol instead of the tag. A sample check found no KKS tags in these drawings: OPEN100 uses ISA-style tags (e.g. PT, TE, TCV, PSV), and the synthetic tags are random.

**Reason:** Public drawings can be shared and processed freely, and the implementation rubric is the next deliverable. The architecture deliverable is already graded and will not be changed.

**Outcome / Next Direction:** Not decided. The LLM is not chosen yet, and LLM-only reading of a full drawing has not been tested.

### 2026-11-10 | Use of the Two Public P&ID Sets Decided

**Category:** Decision

**Status:** Selected

**Summary:** The 500 synthetic drawings will be used only to test whether an LLM can find the symbols, place their boxes and read the connections, checked against their graph files. The 12 OPEN100 drawings will be used to measure the actual Include/Exclude decisions made with the final criteria. The criteria file stays unchanged for now.

**Reason:** The synthetic drawings have random tags and no pumps or tanks (none in all 500), so the criteria cannot be judged on them. They do provide exact symbol boxes and connections. OPEN100 contains real power-plant systems where the criteria apply.

**Outcome / Next Direction:** The owner will first run LLM-only tests. Moving to an LLM-only approach is still a proposal until those tests are done.

### 2026-11-10 | Five-Day Implementation Plan and Model Selection Approach

**Category:** Decision

**Status:** Planned

**Summary:** The implementation deliverable will be completed in five days (11–15 November 2026), following `Implementation_Checklist.md`. Models will be tested through the API from the cheapest upward, and the weakest model that meets the agreed targets will be chosen. Accuracy, time per page and cost per page are recorded for each model.

**Reason:** To avoid both an overpowered, costly model and a model too weak to give reliable results, and to finish everything the implementation rubric requires before the deadline.

**Outcome / Next Direction:** Testing starts on 11 November.

### 2026-11-10 | Fine-Tuned Object Detector Not Chosen; LLM Approach Tested Instead

**Category:** Decision

**Status:** Rejected

**Summary:** A specialized object detector fine-tuned on P&ID symbols is a valid and often more accurate option for finding symbols and placing boxes, and training data is available in the public datasets. It was not chosen.

**Reason:** A detector trained on the synthetic drawings may not work as well on real drawings. Its training labels are also coarse ("valve", "instrumentation") and would need relabelling into the finer types the criteria require (e.g. actuated, relief, check). A detector would also cover only symbol finding. Tags, connections and decisions would still need separate components, and those performed poorly in the architecture tests.

**Outcome / Next Direction:** An LLM-based approach is being tested instead, because one component may handle all of these steps.

### 2026-11-11 | Model Reading Test Planned on Synthetic Drawings

**Category:** Experiment

**Status:** Planned

**Summary:** Five models will be tested for reading drawings (finding symbols, placing boxes, reading tags and connections), all through one OpenRouter account, from cheapest to most expensive: Qwen3.5 Flash, GPT-6 Luna, Qwen3-VL-30B, Gemini 3.8 Flash, and Claude Sonnet 5.5 as a ceiling model on a few drawings only. The pass targets were set before any test: at least 85% of real symbols found, at least 85% of found boxes correct, at least 90% correct class, at least 70% of connections found, at most 3 minutes and $0.10 per page. The test drawings are a fixed random sample of the synthetic set.

**Reason:** To choose the weakest model that still meets the targets, avoiding both overpaying and a model too weak to be reliable.

**Outcome / Next Direction:** First a one-drawing trial with the cheapest model, then the full model ladder.

### 2026-11-11 | Qwen3.5 Flash Fails the First Reading Trial

**Category:** Result

**Status:** Failed

**Summary:** On one synthetic drawing (227, 189 symbols), the cheapest model, Qwen3.5 Flash, ran without errors at about $0.01 and 100 seconds per page, but placed its boxes in the wrong positions. Only 5% of the real symbols were matched, and many boxes were invented, including a long row of repeated boxes. A second run with a different box-coordinate format scored 0%, so the low score comes from the model, not from the coordinate format.

**Reason:** First step of the model ladder: test the cheapest model first.

**Outcome / Next Direction:** Qwen3.5 Flash is ruled out. The next model on the ladder is GPT-6 Luna.

### 2026-11-11 | GPT-6 Luna Fails the Reading Trial

**Category:** Result

**Status:** Failed

**Summary:** On the same drawing (227), GPT-6 Luna found 53% of the real symbols, but only 33% of its boxes were correct, and it found 11% of the connections. When it named a matched symbol, the class was right 94% of the time. It cost under $0.01 and took 33 seconds per page. A fault in our reply reading had first lost one tile; it was fixed before this result.

**Reason:** Second step of the model ladder.

**Outcome / Next Direction:** Clearly better than Qwen3.5 Flash, but far from the targets. The next model is Qwen3-VL-30B, which is built for locating objects.

### 2026-11-11 | Remaining Ladder Models Fail the Reading Trial

**Category:** Result

**Status:** Failed

**Summary:** On the same drawing (227, 189 symbols, default settings: page at half size, 6 tiles):
- **Qwen3-VL-30B** failed on all 6 tiles. It took 11 minutes and cost about $0.06, most likely because its replies ran on without stopping.
- **Gemini 3.8 Flash** at first lost 4 of its 6 tiles: tags with inch marks (e.g. `4"-US-5949`) broke its JSON replies. With a fixed reply format required, it found 50% of symbols, 52% of its boxes were correct, and it found 19% of connections, at $0.08 and 31 seconds per page.
- **Claude Sonnet 5.5** (ceiling model) did best: 68% of symbols found, 65% of boxes correct, 18% of connections, at $0.16 and 19 seconds per page.

**Reason:** Completing the first round of the model ladder.

**Outcome / Next Direction:** No model meets the targets on this drawing; even the ceiling model is well below them. This points at how the drawing is shown to the models (page size, tile size) as much as at the models themselves. GPT-6 Luna and Claude were run before the fixed reply format was added.

### 2026-11-11 | Larger Image and Smaller Tiles Raise Reading Accuracy Sharply

**Category:** Result

**Status:** Inconclusive

**Summary:** On drawing 227, showing the drawing at a larger size in smaller pieces (1,024-pixel tiles instead of 1,536, page at 75% or 100% instead of 50%) improved every model tested:
- **Gemini 3.8 Flash at 75%:** 96% of symbols found, 97% of boxes correct, 96% correct class, 57% of connections, 25 seconds and $0.09 per page. It meets every target except connections (target 70%).
- **Gemini at 100%:** similar accuracy, but $0.14 per page, over the cost target.
- **GPT-6 Luna** rose from 53% to 83% of symbols found (at 100%, $0.03 per page), still below target.

**Reason:** The first round suggested that symbols were too small for the models at half size.

**Outcome / Next Direction:** How the drawing is shown to the model matters as much as which model is used. The Gemini result is from one drawing only and must be confirmed on the full 5-drawing sample. Connections remain below target for all models and may need a separate approach.

### 2026-11-11 | Gemini 3.8 Flash Confirmed for Symbol Reading on Five Drawings

**Category:** Result

**Status:** Successful

**Summary:** On the fixed sample of 5 synthetic drawings (640 symbols in total), Gemini 3.8 Flash with the page at 75% size and 1,024-pixel tiles found 94% of the symbols. 91% of its boxes were correct and 92% had the correct class, at 27 seconds and $0.08 per page, with no failed calls. Every symbol target was met. Connections reached only 40% (target 70%). On the weakest drawing (495, 77% found), many symbols were found but boxed together with their tag text, so the boxes did not overlap the answer key enough to count.

**Reason:** To confirm the one-drawing result on more drawings before choosing a model.

**Outcome / Next Direction:** Gemini 3.8 Flash at these settings is the leading candidate for finding symbols. Connections need a separate solution. Tighter boxes (symbol only, without the tag text) may raise accuracy further.

### 2026-11-11 | Gemini 3.8 Flash Selected for Finding Symbols

**Category:** Decision

**Status:** Selected

**Summary:** Gemini 3.8 Flash, with the page at 75% size and cut into 1,024-pixel tiles, is selected for finding symbols, their boxes, classes and tags. Connections will be handled separately, possibly with a stronger model.

**Reason:** It met every symbol target on 5 synthetic drawings (94% of symbols found, 91% of boxes correct, 92% correct class) at 27 seconds and $0.08 per page. No cheaper model met the targets.

**Outcome / Next Direction:** Find an approach for connections that reaches the 70% target. Check later that the symbol result holds on real (OPEN100) drawings.

### 2026-11-11 | Bigger Tiles Do Not Improve Gemini Flash Connections

**Category:** Experiment

**Status:** Failed

**Summary:** To keep more lines whole, drawing 227 was read with bigger, more overlapping tiles (15 instead of 28; 84% of the true connections fit inside one tile). Gemini 3.8 Flash found 47% of the connections, compared with 54% on the same drawing with the smaller tiles. Symbol accuracy stayed high (92% found, 86% correct) at $0.09 and 28 seconds.

**Reason:** To test whether connections were low because lines were cut between tiles.

**Outcome / Next Direction:** Cut lines are not the main cause. Gemini Flash itself does not trace lines well enough. Connections need a stronger model or line tracing in code.

### 2026-11-11 | Opus 5.5 Nearly Reaches the Connection Target With Numbered Symbols

**Category:** Result

**Status:** Inconclusive

**Summary:** A new connection step was tested: the known symbols are marked on the drawing with boxes and numbers, and the model is asked only which numbers are joined by a line. Using the answer-key symbols on drawing 227, Claude Opus 5.5 found 68% of the true connections (target 70%), and 86% of the pairs it gave were correct, in 10 seconds and $0.13 per drawing. Connections along a single line with no branch were all found (53 of 53). Connections through a branching point (a T-junction) were found 60% of the time, so the misses come almost entirely from branching lines.

**Reason:** Gemini 3.8 Flash could not follow lines well, so a stronger model was tested on lines alone.

**Outcome / Next Direction:** A model can follow these lines, but needs help at branching points. A clearer instruction about branches may close the gap. Cheaper models will be tried once the step works.

### 2026-11-11 | Clearer Branch Instruction Lifts Opus Above the Connection Target

**Category:** Result

**Status:** Inconclusive

**Summary:** A clearer instruction was added to the connection prompt: every symbol on the branches of a split line counts as connected. On drawing 227, Claude Opus 5.5 then found 72% of the true connections (target 70%, up from 68%). 80% of its pairs were correct (down from 86%), at 11 seconds and $0.13 per drawing.

**Reason:** The misses came almost entirely from branching lines.

**Outcome / Next Direction:** It passes on one drawing. It must be confirmed on the 5-drawing sample before cheaper models are tried with the same step.

### 2026-11-11 | Opus 5.5 Passes the Connection Target on Five Drawings, Narrowly

**Category:** Result

**Status:** Successful

**Summary:** On the 5-drawing sample (answer-key symbols, branch instruction in the prompt), Claude Opus 5.5 found 70.4% of the true connections, just over the 70% target. 72% of its pairs were correct, at 30 seconds and $0.21 per drawing. Results varied by drawing, from 51% (drawing 452, which has large branching networks) to 80%. Connections along a single unbranched line were found 99% of the time (172 of 173). Through branching points the rate was 66% (702 of 1,069).

**Reason:** To confirm the one-drawing result before relying on it.

**Outcome / Next Direction:** A model can meet the target, but only just, and at $0.21 per drawing; with symbol reading the total is about $0.29, above the $0.10 cost target. Since the misses are concentrated on branching networks, asking the model to list the symbols on each line network (with code forming the pairs) may raise accuracy and lower cost. Cheaper models are to be tried afterwards.

### 2026-11-11 | Line Networks Find More Connections but Add Many Wrong Ones

**Category:** Experiment

**Status:** Inconclusive

**Summary:** On drawing 227, Opus 5.5 was asked to list the symbols on each line network, with code forming the pairs, instead of listing pairs itself. It found 90% of the true connections (73–72% with pairs), but only 62% of its pairs were correct (75–80% with pairs). One wrong symbol in a network creates several wrong pairs. Replies were also longer, not shorter: 57 seconds and $0.24 per drawing, against 11 seconds and $0.13.

**Reason:** The misses with pairs were concentrated on branching networks.

**Outcome / Next Direction:** More connections found, but more wrong ones and higher cost. Overall it is not clearly better than pairs. Choosing between the two depends on how much wrong connections matter; no precision target has been set yet.

### 2026-11-11 | Correct-Connection Target Added; Pair Method Kept for Connections

**Category:** Decision

**Status:** Selected

**Summary:** A second connection target was added: at least 70% of the connections the system reports must be correct, alongside the existing target of finding at least 70% of the real ones. Under both targets, the pair method (the model lists joined pairs, with the branch instruction) is kept, and the line-network method is set aside. On 5 drawings, Opus 5.5 with pairs meets both targets narrowly (70% found, 72% correct). Line networks found 90% but only 62% were correct.

**Reason:** Wrong connections can lead the criteria rules to wrong Include/Exclude decisions, for example treating a main-line valve as an instrument isolation valve.

**Outcome / Next Direction:** Try cheaper models than Opus with the pair method, to find the weakest one that meets both targets.

### 2026-11-11 | Sonnet 5.5 Fails the Connection Test and Is Not Cheaper

**Category:** Result

**Status:** Failed

**Summary:** With the pair method on drawing 227, Claude Sonnet 5.5 found 63% of the true connections (target 70%), and 88% of its pairs were correct. It cost $0.13, about the same as Opus 5.5 on the same drawing ($0.14), because it wrote about three times as much output. It took 33 seconds.

**Reason:** To find a cheaper model than Opus for the connection step.

**Outcome / Next Direction:** Sonnet is weaker and no cheaper in practice, so Opus 5.5 remains the only model that meets the connection targets.

### 2026-11-11 | Opus 5.5 Selected for Connections

**Category:** Decision

**Status:** Selected

**Summary:** Claude Opus 5.5, using the numbered-symbols pair method, is selected for finding connections. On 5 drawings it found 70% of the real connections and 72% of its reported connections were correct. Together with Gemini 3.8 Flash for symbols, the expected cost is about $0.29 per drawing, above the original $0.10 cost target.

**Reason:** It is the only tested model that meets both connection targets. Sonnet 5.5 was weaker and cost about the same.

**Outcome / Next Direction:** The 70% targets stay unchanged. Connection accuracy will be improved further, because wrong or missed connections directly affect Include/Exclude decisions.

### 2026-11-11 | Thinking Mode Gives Opus Only a Small Connection Gain

**Category:** Experiment

**Status:** Failed

**Summary:** Opus 5.5 was tested with thinking turned on before answering, on drawings 227 and 452. The first two attempts did not actually switch thinking on: the fixed JSON reply format (added earlier for Gemini) turns off Claude's thinking on OpenRouter, so it was disabled for this model. With thinking on, the two drawings together reached 67% of connections found and 65% correct, compared with 63% and 63% without thinking. That is a small gain, within the normal run-to-run variation. Drawing 452 stayed at 51% found. Cost rose slightly, to $0.23 per drawing.

**Reason:** To help the model trace branching lines step by step.

**Outcome / Next Direction:** Thinking is not enough. The next option is for code to trace the clear lines and use Opus only for unclear ones.

### 2026-11-11 | Line Tracing by Code Far Outperforms the Models on Connections

**Category:** Result

**Status:** Successful

**Summary:** Connections were found by code that follows the drawn lines: symbols are painted out, long horizontal and vertical line pieces are kept, pieces meeting at corners and T-junctions are joined, "+" crossings are kept apart, and dashed lines are bridged. Using the answer-key symbols on the 5 synthetic drawings, it found 90% of the real connections, and 96% of its connections were correct, in about 1 second per drawing at no cost. Opus 5.5 reached 70% and 72% at $0.21 per drawing. Per drawing, between 78% and 98% of connections were found.

**Reason:** All models were weak at following branching lines. Code follows lines exactly on clean drawings.

**Outcome / Next Direction:** Code tracing is the strongest connection method so far. It has not yet been tested with Gemini's symbol boxes instead of the answer key, or on real (OPEN100) drawings. Diagonal lines are not followed.

### 2026-11-11 | Full Chain Meets All Targets on a New Drawing, Narrowly

**Category:** Result

**Status:** Successful

**Summary:** The full chain was tested on synthetic drawing 107, picked at random and not used before: Gemini 3.8 Flash finds the symbols, then code traces the lines between Gemini's own boxes. Symbols: 92% found, 85% of boxes correct, 97% correct class. Connections: 71% found and 70% correct. It took 26 seconds and cost $0.08, with no failed calls. Every target was met, the connection targets only just. Of the connections whose two symbols Gemini found, code traced 84%; 15% of connections were lost because Gemini missed a symbol at one end. About a quarter of the reported connections attach to Gemini boxes that did not match the answer key, often boxes drawn around the symbol together with its tag text.

**Reason:** To check the chosen combination end to end, on a drawing not used in development.

**Outcome / Next Direction:** The combination works without Opus, at about $0.08 per drawing. Connection accuracy is now limited mainly by symbol finding. Tighter symbol boxes (the symbol only, without its tag text) are the most promising improvement. This is one drawing; OPEN100 is still to be tested.

### 2026-11-11 | Tighter Symbol Boxes Improve the Full Chain

**Category:** Result

**Status:** Successful

**Summary:** One line was added to the symbol-reading prompt: box only the symbol's own shape, without its tag text or the pipe lines. On drawing 107, the full chain (Gemini 3.8 Flash for symbols, code for connections) improved on every measure. Symbols found rose from 92% to 97%, symbol boxes correct from 85% to 87%, and correct class from 97% to 98%. Connections found rose from 71% to 80%, and connections correct from 70% to 73%. It took 28 seconds and cost $0.07.

**Reason:** Gemini often boxed symbols together with their tag text, so those boxes did not match and their connections counted as wrong.

**Outcome / Next Direction:** The prompt change is kept. The gain is from one drawing and should be confirmed on more new drawings.

### 2026-11-11 | Full Chain Confirmed on Five New Drawings

**Category:** Result

**Status:** Successful

**Summary:** The full chain (Gemini 3.8 Flash with the tight-box prompt for symbols, code for connections) was run on 5 new random synthetic drawings (91, 9, 431, 66, 189; 505 symbols). Symbols: 98% found, 95% of boxes correct, 96% correct class. Connections: 84% found, 89% correct. It took 18 seconds and $0.07 per drawing, with no failed calls out of 140. Every target was met on the combined result. Per drawing, connections found ranged from 75% to 92%.

**Reason:** To confirm the one-drawing result on drawings not used during development.

**Outcome / Next Direction:** Gemini 3.8 Flash plus code tracing meets all targets on synthetic drawings at about $0.07 per drawing, with no need for Opus. Testing on real (OPEN100) drawings is still to come.

### 2026-11-11 | Survey of Existing P&ID Models and Products

**Category:** Result

**Summary:** A web research survey looked for ready-to-use models and commercial products for equipment detection and connection tracing on P&IDs. No verified solution does both on scanned drawings without training or human review. The best published connection result (a Relationformer, 75% edge mAP on the 12 OPEN100 plans) has no released code or weights. The one downloadable detector found covers valves and instruments only, with no pumps, tanks, vessels or heat exchangers. The Microsoft and AWS samples build a connection graph but are cloud-bound and unmeasured or weak on connections. Cognite traces connections on vector files only. Published tests of vision LLMs show good tag reading but weak connections when the model is asked to do everything in one step.

**Reason:** To check whether an existing solution could replace or strengthen the project's own reading and connection steps.

**Outcome / Next Direction:** Nothing found is a ready replacement. All published figures come from clean or synthetic drawings, none from scans. Pricing and hardware needs could not be verified. No change to the project's approach has been decided from this survey.

### 2026-11-11 | Code Line Tracing Selected for Connections; Opus Selection Superseded

**Category:** Decision

**Status:** Selected

**Summary:** Connections will be found by code that traces the drawn lines between the symbols Gemini 3.8 Flash finds. This replaces the earlier selection of Claude Opus 5.5 for connections, which is now Superseded. The selected setup is Gemini 3.8 Flash (page at 75%, 1,024-pixel tiles, tight-box prompt) for symbols, then code tracing for connections.

**Reason:** On 5 new synthetic drawings this setup met every target (connections 84% found and 89% correct), compared with 70% and 72% for Opus. It costs about $0.07 per drawing instead of about $0.29, and gives the same result every time for the same symbols.

**Outcome / Next Direction:** Test on real (OPEN100) drawings. The code does not yet follow diagonal lines.

### 2026-11-11 | Full Chain Falls Short on Real (OPEN100) Drawings

**Category:** Result

**Status:** Failed

**Summary:** The full chain was run on OPEN100 drawings 5 and 0. These pages are much smaller (about 2,600–3,200 pixels wide) than the synthetic ones (7,168), so the selected 75% page size made symbols too small: 73% found and 12% of connections. At full page size: symbols 87% found, 85% of boxes correct, 93% correct class. Connections were 39% found and 57% correct, at 17 seconds and $0.05 per drawing. Line tracing alone (answer-key symbols) reached 70% found and 89% correct, against 90% and 96% on synthetic drawings. Causes seen:
- the answer key counts many tiny "general" items (equipment nozzles, line tap points) that carry connections; Gemini found only 44% of the "general" class;
- these drawings have diagonal lines, which the code does not follow.

Valves (89%), instruments, pumps, tanks and off-page connectors (all 100%) were found well.

**Reason:** To check the setup chosen on synthetic drawings against real drawings.

**Outcome / Next Direction:** The fixed 75% page size should become a size based on the drawing (similar symbol size in pixels for every drawing). The tracer needs diagonal lines. Whether tiny nozzles and tap points matter for the Include/Exclude decisions is still to be judged.

### 2026-11-11 | Sizing Each Drawing to a Standard Width Improves OPEN100 Results

**Category:** Result

**Status:** Inconclusive

**Summary:** Instead of shrinking every page by a fixed 75%, each page is now resized to a standard width of 5,376 pixels (the synthetic drawings at 75%), so smaller drawings are enlarged. Valves and instruments are about 64 pixels on synthetic pages at the old setting but only about 39 pixels on OPEN100 pages at full size. On OPEN100 drawings 5 and 0, compared with full page size:
- symbols found rose from 87% to 92%, and correct class was 94%;
- connections found rose from 39% to 61%, and connections correct from 57% to 61%;
- symbol boxes correct fell from 85% to 79%.

It took 22 seconds and $0.07 per drawing. Drawing 0 reached 93% of symbols found and 94% correct. Drawing 5 had many extra boxes: large symbols split where tiles cut them, and small items the answer key does not count or boxes differently (thermowell taps, equipment nozzles). Valves, instruments and pumps were all found.

**Reason:** OPEN100 pages are less than half as wide as the synthetic ones, so a fixed shrink made their symbols too small.

**Outcome / Next Direction:** The standard-width setting is kept. Open issues on real drawings: joining large symbols split between tiles, diagonal lines in the tracer, and differences in how the answer key counts tiny items.

### 2026-11-12 | OPEN100 Autofix: Time-Boxed Improvement Run Started

**Category:** Experiment

**Status:** In Progress

**Summary:** A time-boxed run to bring OPEN100 drawings 0 and 5 close to the synthetic results, limited to 1 hour or $3, on branch `open100-autofix`. The scoring and targets are unchanged. Gemini's per-tile answers are now saved with each run, so changes to tile joining and line tracing can be re-scored without new model calls. Baseline for this run (standard page width, cached answers): symbols 93% found, 85% of boxes correct, 95% correct class; connections 42% found, 62% correct.

**Reason:** OPEN100 results were well below the synthetic results.

**Outcome / Next Direction:** Each experiment below is recorded as it is done.

### 2026-11-12 | Autofix 1: Missed Symbols Are Not the Main Cause

**Category:** Result

**Status:** Successful

**Summary:** On drawing 0, missed symbols explained only 38 of 359 lost connections; most were lost in line tracing. Tracing with the answer-key boxes found 71% of connections, but only 43% with Gemini's boxes, and changing tracer settings made little difference. Pictures of the lost connections showed that Gemini sometimes boxes empty pipe junctions; painting those boxes out cuts the pipe network in two.

**Reason:** To find where the connection errors come from before fixing anything.

**Outcome / Next Direction:** Remove boxes that hold no symbol drawing.

### 2026-11-12 | Autofix 2: Dropping Empty Junction Boxes

**Category:** Experiment

**Status:** Successful

**Summary:** A new step drops a box when it is small, has no tag, and contains only straight line ink. The first version, without the tag and size conditions, also dropped the two pumps (drawn with straight lines) and labelled nozzles. With the conditions, on cached answers for drawings 0 and 5, connections rose from 42% to 55% found and from 62% to 67% correct. Symbols: 92% found, 87% of boxes correct.

**Reason:** Gemini's boxes on empty junctions were cutting pipe networks.

**Outcome / Next Direction:** Kept. Next: improve the line tracer itself, which reaches only about 71% even with the answer-key boxes on these drawings.

### 2026-11-12 | Autofix 3: Light-Grey Lines and Touching Symbols in the Tracer

**Category:** Experiment

**Status:** Successful

**Summary:** With the answer-key boxes, the tracer missed two kinds of connection on OPEN100:
- thin light-grey instrument lines, lighter than the fixed ink limit;
- symbols drawn directly against each other (a nozzle on a vessel, adjacent bubbles), which the answer key counts as connected.

A fixed lighter ink limit worked on OPEN100 but broke synthetic drawing 452, whose background is mid-grey (about 192). Ink is therefore now defined as clearly darker than each drawing's own background. Touching symbols (boxes within 3 pixels) are connected. With answer-key boxes, tracing went from 70% to 90% found on OPEN100 (89% correct), with synthetic unchanged (90% / 96%). On cached Gemini answers, OPEN100 connections rose to 68% found and 67% correct.

**Reason:** The tracer reached only about 70% on OPEN100 even with perfect boxes.

**Outcome / Next Direction:** Kept.

### 2026-11-12 | Autofix 4: Joining Large Symbols Cut by Tile Edges

**Category:** Experiment

**Status:** Successful

**Summary:** Large symbols, such as the off-page connector boxes, were reported as two halves where a tile edge cut them. The joining step now combines two same-class boxes that overlap in the tiles' shared strip and line up in the same row or column. On cached answers: symbols 90% found and 90% correct (from 91% and 86%); connections 65% found and 70% correct.

**Reason:** Duplicate halves lowered symbol precision on drawing 5.

**Outcome / Next Direction:** Kept.

### 2026-11-12 | Autofix 5: Prompt Hints for Small Pipe Items Make Results Worse

**Category:** Experiment

**Status:** Failed

**Summary:** Hints were added to the symbol prompt for small items drawn on pipes (rectangles across the pipe, half-circle items, nozzle stubs), plus "give touching symbols separate boxes". In a new Gemini run on drawings 0 and 5, Gemini listed many more small items the answer key does not count. Symbol boxes correct fell to 80% and connections to 55% found and 63% correct.

**Reason:** The symbols Gemini missed were mostly such small pipe items.

**Outcome / Next Direction:** Prompt reverted. The box-cleaning step is now part of the real pipeline, not only the re-scoring script.

### 2026-11-12 | Autofix 6: Page Size and Tile Overlap Compared

**Category:** Experiment

**Status:** Inconclusive

**Summary:** With all fixes so far, on OPEN100 drawings 0 and 5:
- width 5,376 (the synthetic setting) gave symbols 92–95% found and 86–89% correct;
- width 4,300 (symbols the same size in pixels as on synthetic) gave about 90% found and 90–91% correct, with similar or better connections, at $0.06 per drawing;
- a larger tile overlap did not help.

Repeat runs of the same setting differed by several points. On synthetic, however, width 4,300 was clearly worse (89% of symbols found, 74% of connections), and on 2 unseen OPEN100 drawings it was slightly worse than 5,376. Estimating each drawing's symbol size from line thickness or text height was too unreliable.

**Reason:** OPEN100 symbols are smaller relative to the page than synthetic ones.

**Outcome / Next Direction:** Width 5,376 is kept as the single setting.

### 2026-11-12 | Autofix 7: More Gemini Thinking Is Worse and Costly

**Category:** Experiment

**Status:** Failed

**Summary:** Gemini 3.8 Flash with medium reasoning (width 4,300) found only 70% of symbols on drawings 0 and 5. Several replies ran out of length, and it cost $0.30 per drawing.

**Reason:** To see if more careful reading finds the small symbols Gemini misses.

**Outcome / Next Direction:** Rejected.

### 2026-11-12 | Autofix 8: Box-Cleaning Step Removed

**Category:** Experiment

**Status:** Superseded

**Summary:** A synthetic check showed the empty-box cleaning step (Autofix 2) dropping real synthetic flanges, which are drawn only with straight bars. Synthetic symbols found fell from 99% to 89%. A refined version (keep boxes with line pieces that start and end inside them) still dropped some. After the tracer improvements of Autofix 3, the step no longer helped OPEN100 either.

**Reason:** Regression check on synthetic drawings.

**Outcome / Next Direction:** The step was removed from the pipeline. Synthetic is back to 99% / 95% symbols.

### 2026-11-12 | Autofix 9: Unseen OPEN100 Drawings Reveal Over-Connection

**Category:** Result

**Status:** Inconclusive

**Summary:** The setup was tested on 2 unseen OPEN100 drawings (4 and 10, picked at random). Gemini found only 77% of symbols (86% correct); tiny nozzle and tap items ("general") were found only about 29% of the time, while valves, instruments, tanks and off-page connectors were found 92–100% of the time. Even with answer-key boxes, the tracer reported many wrong connections there (61% correct). Pictures showed pipe ends linked both to a small nozzle and to the vessel just behind it. A border-frame removal step was also added (the frame touched several off-page connectors); it helped only slightly.

**Reason:** To check whether the fixes made on drawings 0 and 5 generalise.

**Outcome / Next Direction:** A line end should belong to one symbol only.

### 2026-11-12 | Autofix 10: A Line End Belongs to the Nearest Symbol Only

**Category:** Experiment

**Status:** Successful

**Summary:** When several symbols are within reach of a line end, only the nearest now counts. With answer-key boxes, tracing correctness rose on OPEN100 0+5 from 89% to 95% (90% found), and on unseen 4+10 from 62% to 80% (found fell from 89% to 78%). Synthetic stayed at 90% / 96%. Tests were added for this and for touching symbols, the border frame, grey backgrounds and split-symbol joining (27 tests pass).

**Reason:** Pipes were joined to vessels past their nozzles.

**Outcome / Next Direction:** Kept.

### 2026-11-12 | OPEN100 Autofix: Final Result of the Time-Boxed Run

**Category:** Result

**Status:** Inconclusive

**Summary:** About 30 minutes and $2.52 of the 1-hour / $3 limits were used, stopping early because a further model experiment would have broken the $0.10-per-drawing cost target. Final setup: Gemini 3.8 Flash at width 5,376, split-symbol joining, and the improved tracer (background-relative ink, touching symbols, border removal, nearest symbol per line end). Re-scored on saved Gemini answers:

| Drawings | Symbols found / correct | Connections found / correct |
|---|---|---|
| OPEN100 0 + 5 | 94% / 88% (from 93% / 85%) | 74% / 83% (from 42% / 62%) |
| OPEN100 4 + 10, unseen | 77% / 86% | 48% / 50% |
| Synthetic, 5 drawings | 99% / 95% (from 98% / 95%) | 85% / 92% (from 84% / 89%) |

**Reason:** Bring OPEN100 near the synthetic results without changing the scoring.

**Outcome / Next Direction:** Drawings 0 and 5 came much closer, mainly in connections, and synthetic improved slightly. The unseen drawings remain far below, mainly because Gemini misses tiny nozzle and tap items, which carry many connections in the answer key. Diagonal lines are still not followed.

### 2026-11-12 | Project to Depend Only on the Synthetic Drawings

**Category:** Scope Change

**Status:** Selected

**Summary:** The owner informed the doctor by email that the project will depend only on the synthetic drawings (the 500 public synthetic P&IDs with answer keys). OPEN100 is no longer used for the Include/Exclude decision tests; those tests move to synthetic drawings. The final equipment-selection criteria will be adjusted to fit the synthetic drawings.

**Reason:** The selected reading setup meets every target on synthetic drawings, while results on the real OPEN100 drawings stayed well below them.

**Outcome / Next Direction:** First, adjust the final criteria to the synthetic drawings (no KKS, random ISA-style tags, no pumps or tanks, valves not split by kind in the answer key, symbol boxes instead of tag boxes). Then the owner labels Include/Exclude on a few synthetic drawings, and the rules engine is built and tested against those labels.

### 2026-11-12 | Return to the Setup Selected on Synthetic Drawings

**Category:** Decision

**Status:** Selected

**Summary:** With the project now on synthetic drawings only, the owner returned the work to branch `LLM-test-selection`: the setup selected on synthetic drawings before any OPEN100 work (Gemini 3.8 Flash for symbols at 75% page size, code line tracing for connections). Its synthetic result: symbols 98% found, 95% of boxes correct, 96% correct class; connections 84% found, 89% correct; 18 seconds and $0.07 per drawing. The OPEN100 branches are kept for the record but are not the base.

**Reason:** The OPEN100 changes were made for real drawings, which are now out of scope.

**Outcome / Next Direction:** Next work continues from `LLM-test-selection`.

### 2026-11-12 | Criteria Point 1: Type Found From Symbol Shape, Not KKS

**Category:** Decision

**Status:** Selected

**Summary:** First adjustment of the final criteria to the synthetic drawings. The equipment type now comes from the symbol shape first. The tag prefix is used only to confirm the shape, and the item is Review if the two disagree (S26). KKS was removed from the criteria.

**Reason:** The synthetic drawings have no KKS and their tags are random. A look at drawings 91, 9 and 431 showed that valve kinds and instrument bubble types can be told apart by shape, and each shape seems to keep the same tag prefix (e.g. `CV-` control valves with an actuator, `KL-` check valves).

**Outcome / Next Direction:** Criteria file and change list updated. The same look also found that dashed lines are marked "alternate" lines on the drawings, not signal lines, and that the drawing layout is random (no real main path, drains or bypasses). These affect points 3 and 4. Next: point 2 (rules that cannot be tested on synthetic drawings).

### 2026-11-12 | Criteria Point 2: Untestable Rules Kept and Marked

**Category:** Decision

**Status:** Selected

**Summary:** Rules for items that do not appear on the synthetic drawings (S03 not installed, S04 major equipment, S05 parts of a parent, S07 sight glasses, S11 one tag drawn several times, S24 electrical boxes, P05 supplier boundaries) stay in the criteria and are marked "Not tested on synthetic drawings".

**Reason:** They keep the system usable for real drawings later and keep the criteria in line with the architecture. They can still be checked by unit tests with made-up items; only their accuracy on drawings cannot be measured. Removing them was the alternative.

**Outcome / Next Direction:** Criteria file and change list updated. Next: point 3 (valve rules).

### 2026-11-12 | Criteria Point 3: Valves Decided by Shape Only

**Category:** Decision

**Status:** Selected

**Summary:** On the synthetic drawings, valves are decided by symbol shape only: check valve → Exclude, relief, actuated and every other valve → Include. The valve function rules (instrument isolation, drain/vent, bypass, and "function cannot be seen" → Review) stay in the policy but are marked not tested on synthetic drawings.

**Reason:** The synthetic layouts are random, so no valve has a real function the drawing can show. Keeping the function rules would have sent almost every manual valve to Review. Deciding by shape is simple, fully testable and keeps the Review rate low. Rejected alternative: defining the function rules from the traced connections (more work, uncertain on random layouts).

**Outcome / Next Direction:** Criteria updated, including a table of valve shapes and tag prefixes checked on 5 drawings. Only the check-valve shape changes a valve's status; treating `ERV-`/`RV-` shapes as relief valves rests on the tag prefix alone but does not change the result. Next: point 4 (instrument rules).

### 2026-11-12 | Criteria Point 4: Instruments Decided by Bubble Type

**Category:** Decision

**Status:** Selected

**Summary:** On the synthetic drawings, instruments are decided by the ISA bubble type. Field-mounted plain circles → Include; RO (restriction orifice) → Exclude; control-room, panel and DCS bubbles (single line, double line, circle in square) → Exclude; the two non-standard square shapes (STA, LG-10 box) → Review. The physical-switch rules are marked not tested on synthetic drawings.

**Reason:** The bubble letters on the synthetic drawings are mostly fixed by the generator, while the bubble type keeps the original idea of the criteria: field devices in, control-system functions out.

**Outcome / Next Direction:** Criteria updated. Using dashed lines to find signal lines was dropped, because the drawings state that dashed lines are alternate lines. Next: point 5 ("general" items).

### 2026-11-12 | Criteria Point 5: "General" Items Are Fittings Unless Tagged

**Category:** Decision

**Status:** Selected

**Summary:** On the synthetic drawings, untagged "general" items (end caps, flanges, small connections, reducers, insulated sections) → Exclude as fittings; the two tagged kinds with unclear meaning (`OP-` triangles, `CS-` zigzag boxes) → Review; flow arrows → Exclude as drawing information.

**Reason:** A look at about 90 general items on drawings 66, 189 and 431 showed they are almost all pipe fittings. The tagged kinds could be equipment (a heater, a flow element), so the system does not guess (P02).

**Outcome / Next Direction:** Criteria updated. Next: points 6 (random tags) and 7 (marking).

### 2026-11-12 | Criteria Point 6: Missing-Tag Rule Kept, Tags Used Only as Names

**Category:** Decision

**Status:** Selected

**Summary:** S25 stays: an item that would be Include but has no readable tag → Review. On the synthetic drawings, the random tag is only the item's name; it is not checked against a register or a format, and is otherwise used only for the prefix check (S26).

**Reason:** The synthetic tags are random, so only their presence and prefix carry information.

**Outcome / Next Direction:** Criteria updated. The answer keys have no tags, so tag reading can only be checked by hand on a few drawings. Next: point 7 (marking).

### 2026-11-12 | Check: Do the Adjusted Criteria Fit the Selected Reading Setup?

**Category:** Result

**Status:** Successful

**Summary:** The saved Gemini answers on the 5 test drawings (no new model calls) were checked against what the adjusted criteria need. Yesterday's measured results are not affected: the scoring and answer keys did not change, and code line tracing is no longer used by any decision rule. Tags were read for 99% of valves and 97% of instruments. But Gemini does not yet report the two shape facts the criteria now use (check valve or not; instrument bubble type). Half of the "general" items got a "tag" that is really pipe-size or insulation text (e.g. `6"x4"`, `INS (-20°C)`). Nine `OP-` items were called valves.

**Reason:** To make sure the criteria changes made today can be applied to the reading output.

**Outcome / Next Direction:** The criteria need either an extra shape field from the model (with a re-run of the reading test) or the tag prefix as the source of the shape facts. Owner to decide.

### 2026-11-12 | Shape Test on Drawing 91: Tag Table (C) vs Shape Matching (D)

**Category:** Experiment

**Status:** In Progress

**Summary:** Two free ways to find the valve kind and instrument bubble type were tested on drawing 91 (68 valves and instruments), using yesterday's saved Gemini answers. C looks up the tag prefix in a table (e.g. `KL` → check valve). D compares the cut-out symbol with reference pictures taken from drawings 9 and 66. C found a known prefix for all 68 symbols. C and D agreed on 90% with answer-key boxes and 85% with Gemini's boxes. In every disagreement C looks right; D mixed up similar valve shapes (ball / dot / circle-X, open bowtie / bowtie with a bar) and once called a relief valve a check valve, which would have caused a wrong Exclude. Trying other picture sizes, blur and sliding the reference around the box did not improve D.

**Reason:** The adjusted criteria need the check-valve and bubble-type facts, and the owner chose to test C and D before any paid prompt change.

**Outcome / Next Direction:** Waiting for the owner to confirm the true shapes on the check sheet. Then validate on 5 new drawings, which needs a new Gemini reading run (about $0.37).

### 2026-11-12 | Tag Table Selected for Valve Kind and Bubble Type; Shape Matching Rejected

**Category:** Decision

**Status:** Selected

**Summary:** The kind inside a class (valve kind, instrument bubble type) now comes from the tag prefix table (option C). The class still comes from the symbol shape as read by Gemini; if the two classes disagree, the item is Review (S26). Shape matching by code (option D) was rejected. Gemini's prompt and the tested reading setup stay unchanged. This revises point 1, where the tag was only a check.

**Reason:** On drawing 91, C was right in all 10 cases where C and D disagreed; D confused similar valve shapes and once turned a relief valve into a check valve (a wrong Exclude). C is free and needs no new model test.

**Outcome / Next Direction:** Criteria and change list updated. The owner's check of the drawing-91 shape sheet will serve as the answer key for the Include/Exclude decisions. The 5-drawing validation is moved into the final end-to-end evaluation, so the model run is paid once.

### 2026-11-12 | Criteria Point 7: Marks Go Around the Symbol

**Category:** Decision

**Status:** Selected

**Summary:** On the synthetic drawings, the export mark goes around the item's symbol, not its tag block. K03 (tag block) and K06 stay as policy and are marked not tested on synthetic drawings.

**Reason:** The reading step returns symbol boxes but no tag boxes, and the answer keys hold symbol boxes, so symbol marks can be checked directly.

**Outcome / Next Direction:** All seven criteria points are settled. Next: the rules engine.

### 2026-11-12 | Rules Engine Built and Tested on Drawing 91

**Category:** Result

**Status:** Successful

**Summary:** The adjusted criteria now run as code, with a rule ID and reason for every item. On drawing 91, using yesterday's saved Gemini answers (no new model cost), against truth labels drafted from the tag table (owner confirmation pending): 106 items; correctly assisted cases 86.8% (target ≥ 60%); every real Include item was Included (46 of 46); false Exclude 0%; false Include 0.9% (1 item: a duplicate box of a relief valve); Review 11.3%, mostly items the criteria send to Review on purpose (STA squares, LG boxes, OP- and CS- items). A false "tank" and a flow arrow read as a valve both went to Review, not Include.

**Reason:** To check the whole chain (Gemini reading → tag table → rules) on real model output before building marking and the website.

**Outcome / Next Direction:** The rules engine is part of the core pipeline. The false-Exclude cap (architecture OQ8) is still open. Next: marking and export.

### 2026-11-12 | Connection Tracing Taken Out of the Pipeline

**Category:** Decision

**Status:** Selected

**Summary:** Code line tracing is no longer part of the processing flow, which is now: Gemini reads the symbols, then the criteria rules decide. The tracing code, its tests and its measured result (84% of connections found, 89% correct) are kept as a record.

**Reason:** Since valves on synthetic drawings are decided by shape only, no criteria rule uses connections. Tracing was the architecture's Stage 3 method for valve function (drain, vent, bypass), which cannot be applied to the random synthetic layouts.

**Outcome / Next Direction:** Tracing would serve the valve-function rules on real drawings in future.

### 2026-11-12 | Full Loop on Two New Drawings (111, 412)

**Category:** Experiment

**Status:** Successful

**Summary:** Two drawings never used before, picked at random, went through Gemini reading and the rules engine ($0.15 in total). Reading: symbols found 98.6%, precision 92.9%, correct class 91.4%, 23 s and $0.075 per drawing (all pass). Decisions on 228 items, against truth labels drafted from the tag table and corrected by eye (owner confirmation pending): correctly assisted 77.2% (target ≥ 60%), real Include items Included 95.7%, false Exclude 1 item (0.4%), false Include 4 items (1.8%), Review 18.0%, missed 1.3%.

**Reason:** An honest end-to-end check on unseen drawings before building marking and export.

**Outcome / Next Direction:** Main error sources: (1) a new instrument prefix `GRP` not in the tag table sent 3 field instruments to Review; (2) Gemini sometimes reports one symbol twice with different classes or shifted boxes, which caused the only false Exclude (a relief valve also read as a fitting) and most false Includes; (3) zigzag boxes without a readable tag were Excluded as fittings instead of going to Review; (4) tags were sometimes attached to a neighbouring fitting, which sent it to Review (safe). Model connections were not scored, as connections are no longer used.

### 2026-11-12 | Two Fixes After the New-Drawing Test: GRP Prefix and Copy Removal

**Category:** Experiment

**Status:** Successful

**Summary:** (1) `GRP` was added to the tag table as a plain-circle field instrument. (2) A new core step removes symbols the model reported twice: across classes the copy whose class agrees with its tag prefix is kept; within a class a cut-off copy is removed; if the tag cannot settle two classes, the item goes to Review (S26). A third idea, treating two same-class boxes with the same tag as one symbol, was tried and dropped: on drawing 91 it kept a wrong box and lost the correct one. Re-scored on saved answers (no model cost): drawings 111 + 412 — correctly assisted 77.2% → 80.3%, real Include items Included 95.7% → 100%, false Exclude 1 → 0, false Include 4 → 1, Review 18.0% → 16.6%. Drawing 91 unchanged (86.7%, 100% of Includes, 0 false Excludes).

**Reason:** These were the two main error sources in the test on drawings 111 and 412.

**Outcome / Next Direction:** Kept. Because the fixes were found on drawings 111 and 412, they must be confirmed on new drawings in the final evaluation. Remaining known error: zigzag boxes with no readable tag are Excluded as fittings instead of going to Review. Next: marking and export.

### 2026-11-12 | Experiment Code Removed; Final Path Kept

**Category:** Decision

**Status:** Selected

**Summary:** With the final path chosen (Gemini reading → copy removal → criteria rules), the code used only for experiments was removed: model-based connections, code line tracing, the connection test, the shape test (tag table vs shape matching), the OPEN100 label sheets, and the settings of the rejected models. Everything was first committed and kept under the git tag `experiments-final`. All results, summary tables and this history stay unchanged for the report.

**Reason:** To keep the maintained code small and organised.

**Outcome / Next Direction:** Checked after the cleanup: 46 automated tests pass, the reading test runs in dry-run mode, and re-scoring drawings 91, 111 and 412 from saved answers gives exactly the same decisions as before. Not yet merged into `main` (owner's separate step). Next: test the reading prompt without the request for connections.

### 2026-11-12 | Reading Prompt Without the Request for Connections

**Category:** Experiment

**Status:** Successful

**Summary:** The sentence asking Gemini which symbols are joined by lines was removed from the reading prompt (and from the reply format), since no rule uses connections. Tested on the same drawings as before (111, 412; $0.14). Old prompt → new prompt: symbols found 98.6% → 99.5%, precision 92.9% → 93.0%, correct class 91.4% → 92.4%, time 22.7 s → 20.2 s, cost $0.075 → $0.068 per drawing. Decisions (with today's fixes): correctly assisted 80.3% → 79.9%, real Include items Included 100% → 98.9% (one valve with no readable tag went to Review), false Exclude 0 → 0, false Include 1 → 0, Review 16.6% → 17.0%.

**Reason:** The sentence was unnecessary, and the owner wanted to check that removing it does not make the results worse.

**Outcome / Next Direction:** No clear change in accuracy (differences are within the normal run-to-run variation of the model), and each drawing is about 9% cheaper and 2.5 s faster. The new prompt is in place; the owner decides whether to keep it. The reading test still reports connection targets, which now always fail because no connections are asked for.

### 2026-11-12 | New Reading Prompt Kept

**Category:** Decision

**Status:** Selected

**Summary:** The owner kept the reading prompt without the request for connections.

**Reason:** Same accuracy as the old prompt on drawings 111 and 412, about 9% cheaper and 2.5 s faster per drawing.

**Outcome / Next Direction:** The connection targets in the reading test (connection recall and precision) no longer apply; removing them is the owner's decision.

### 2026-11-12 | Connection Targets Removed From the Reading Test

**Category:** Decision

**Status:** Selected

**Summary:** The owner removed the two connection targets (connection recall and precision, 0.70 each) from the reading test. Connection scoring and the leftover connection handling in the reading step were removed with them. The reading summary table keeps its connection columns, empty for new runs, so earlier rows stay readable.

**Reason:** No criteria rule uses connections and the model is no longer asked for them, so these targets would always fail without meaning anything.

**Outcome / Next Direction:** The reading test now checks symbols found, found boxes that are real, correct class, time and cost. Checked: 45 automated tests pass, the dry run works, and drawings 111 and 412 re-score to the same results. Next: marking and export.

### 2026-11-12 | Final Folder Cleanup Before Merging

**Category:** Decision

**Status:** Selected

**Summary:** A check of the whole folder found only two more unused parts, which were removed: the OPEN100 option of the reading test and two code libraries no longer used after line tracing was removed. All results, labels, the criteria and the project documents were kept.

**Reason:** The owner asked to keep only what the final path uses before merging into `main`.

**Outcome / Next Direction:** Checked: 45 automated tests pass, every module loads, the dry run works, and drawings 91, 111 and 412 re-score to exactly the same decisions. The work is merged into `main`. Next: marking and export.

### 2026-11-12 | Marking and Export Built

**Category:** Result

**Status:** Successful

**Summary:** An approved drawing can now be exported: a copy of the original page as a PDF with one red mark around the symbol of every Include item, plus a CSV of all items and a CSV of Include items (file name, page, type, kind, tag, final status, position in PDF points). Export is refused while any item is still Review. Marks land correctly on PDF pages stored rotated, and image uploads become a one-page PDF. Example on drawing 111 (Review items resolved as the owner's labels say): 51 of 116 items marked, export time 0.8 s (target: under 3 s).

**Reason:** The export is the system's final output for the user (FR-20, criteria Section 6).

**Outcome / Next Direction:** Following today's decisions, the CSV has a tag column instead of KKS and marks go around the symbol. The website (upload, review, approve, export) is next.

### 2026-11-12 | Strong Model for Uncertain Items Dropped

**Category:** Decision

**Status:** Rejected

**Summary:** The planned test of "cheap model first, strong model only for uncertain items" was dropped. Uncertain items go to Review for the user to decide.

**Reason:** The owner no longer needs it: the selected setup meets all targets, and the rules already send unclear items to Review.

### 2026-11-12 | Architecture Report Not Updated

**Category:** Decision

**Status:** Selected

**Summary:** `Architecture_Report.md` will not be updated with the implementation changes. The changes are recorded in `history.md`.

**Reason:** The architecture phase is finished; the implementation report will explain the differences.

### 2026-11-13 | Cloud Hosting Allowed; Supabase PostgreSQL Selected

**Category:** Scope Change

**Status:** Selected

**Summary:** The system no longer has to run on the owner's laptop. The owner chose PostgreSQL hosted on Supabase as the database. The hosting platform for the website is not decided yet (Railway and Vercel under discussion).

**Reason:** The local-only rule (NFR-07) existed because the drawings were real and confidential. The project now uses only public synthetic drawings, so cloud hosting is allowed. PostgreSQL keeps the architecture's database choice (ADR-003).

**Outcome / Next Direction:** Choose the hosting platform, then build the website.

### 2026-11-13 | Website Scope, Hosting and Technology

**Category:** Decision

**Status:** Selected

**Summary:** The owner approved the website plan:
- **Hosting:** Railway (one app container), database PostgreSQL on Supabase, files (uploads, page images, exports) on a Railway disk.
- **Access:** one shared access code protects the site, so strangers cannot spend the model credit.
- **Build:** server-made pages with a small script instead of React; one background worker inside the app instead of the Procrastinate job queue.
- **Requirements kept:** background processing with status, rule and reason per item, change any status, tag editing, change log, "not equipment", approval gate, reopen, export, retry of failed drawings, "delete my data", per-drawing counts, version record per result.
- **Simplified:** one rules step (no stages), only Retry for failed drawings (no manual-only review), old data deleted by the app itself after 7 days.
- **Dropped for now:** drawing a new box by hand (FR-10) and moving or resizing boxes (FR-11). Changing an item's type (FR-13) only if time allows.

**Reason:** The website must be finished in one day and be easy to explain. Gemini runs in the cloud, so the server needs little power; the hosted link makes the demo and grading easy.

**Outcome / Next Direction:** Build and test the website locally, then deploy to Railway.

### 2026-11-13 | Website Built and First Live Run

**Category:** Result

**Status:** Successful

**Summary:** The website works end to end on the owner's computer: upload, background processing, review, approval and export. After testing it, the owner asked for three changes, which were made: zoom with the mouse wheel and trackpad, centring of the selected item, and one CSV export with only file name, page, type, tag and status (kind and coordinates removed). The first live run with the real model on drawing 111 took 27 s and cost $0.069: 120 items (51 Include, 43 Exclude, 26 Review, a Review rate of 22%). Error cases (bad or large file, API down, timeout, bad key, missing key, unreadable model reply) end in a clear message instead of a crash, and are covered by automated tests.

**Outcome / Next Direction:** Deployment to Railway is optional and still open. Day 4: testing and the final evaluation on new drawings.

### 2026-11-14 | Truth Labels for Drawings 91, 111 and 412 Confirmed

**Category:** Decision

**Status:** Selected

**Summary:** The owner checked the check sheets for drawings 91, 111 and 412 and confirmed the truth labels as drafted.

**Reason:** The decision scores from 12 November rest on these labels; they had not been confirmed until now.

**Outcome / Next Direction:** The 12 November decision results stand on confirmed labels. Day 4: final evaluation on new drawings.

### 2026-11-14 | False-Exclude Cap Set; Deviations File Kept

**Category:** Decision

**Status:** Selected

**Summary:** The owner set the false-Exclude cap (architecture OQ8) at **5% or less** of real Include items, before the final evaluation run. The owner also decided to keep `Architecture_Deviations.md` as the list of changes from the architecture for the report. The final evaluation will use 5 new synthetic drawings. Railway deployment: decided later.

**Reason:** The architecture requires the cap to be fixed before the final held-out run, so the target is not chosen after seeing the result.

**Outcome / Next Direction:** Run the final evaluation on 5 unseen drawings and judge it against the cap.

### 2026-11-14 | Final Evaluation on 5 Unseen Drawings

**Category:** Experiment

**Status:** Successful

**Summary:** The final evaluation ran on 5 synthetic drawings never used before (35, 130, 294, 311, 489; picked at random with seed 20261114), with Gemini 3.8 Flash and the final settings. Total cost $0.35.
- **Reading:** symbol recall 97.4%, precision 90.4%, correct class 94.0%, 15 s and $0.071 per drawing, 0 failed calls of 140. All reading targets passed.
- **Decisions (620 items):** correctly assisted 81.1% (target ≥ 60%), false Exclude 2 of 302 real Include items = 0.7% (cap ≤ 5%), Review rate 14.7%, missed 2.4%, false Include 1.0%.
- Both false Excludes came from reading errors (a gate valve whose tag was misread as a check-valve tag; a valve read as an untagged general item). Three items that should be Review became Exclude (two untagged LG boxes, one OP triangle read as inlet/outlet): the known weakness from 12 November.
- Truth labels were drafted from the tag table and corrected by eye on the check sheets (25 corrections, including the misread check-valve tag); the owner is to confirm them.

**Reason:** The architecture requires a final run on held-out drawings, judged against targets fixed before the run.

**Outcome / Next Direction:** The system meets the 60% target and the false-Exclude cap on unseen drawings. The results go into the implementation report.

### 2026-11-14 | Performance and End-to-End Tests

**Category:** Result

**Status:** Successful

**Summary:** Added an end-to-end test (2-page PDF through the real worker and core, then review, approval, export and download; network faked) and performance tests at full drawing size. With 6 users reviewing and exporting while another drawing was processing, 95% of 258 actions answered within 0.28 s (requirement: 3 s); approval plus export took at most 0.59 s. The system's own work on a full-size page, model wait excluded, took 0.24 s; the model takes about 15 s per page (requirement: 3 minutes). 84 tests pass.

**Outcome / Next Direction:** NFR-01 to NFR-04 are met in the tests. These numbers go into the report.

### 2026-11-14 | Website Deployed to Railway

**Category:** Decision / Result

**Status:** Successful

**Summary:** The owner decided to deploy. The website now runs on Railway (Hobby plan, EU West) with the database on Supabase (free plan, Frankfurt) and files on a Railway volume. Code is uploaded from the owner's Mac with the Railway tool; nothing is pushed to GitHub. The owner kept the existing OpenRouter key (to be added later) and chose not to reset the database password. The first deploy found a problem the local tests could not: two database column names are reserved in PostgreSQL. They were renamed and a test was added. After that the site started: health check passes, the access code is required, and the login page loads.

**Reason:** A live link lets graders try the system without installing it.

**Outcome / Next Direction:** Add the OpenRouter key on Railway, then run one test drawing on the live site (about $0.07, with the owner's OK). Until then, uploaded drawings fail with a "key not set" message.

### 2026-11-14 | Demo Video Cancelled

**Category:** Scope Change

**Status:** Selected

**Summary:** The instructor announced in class that the demonstration video is no longer required for the implementation submission.

**Outcome / Next Direction:** Removed from the Day 5 plan and the submission package. The live demonstration and technical defense in the rubric are unchanged.

### 2026-11-14 | Manual vs AI-Assisted Review Study Not Done

**Category:** Decision

**Status:** Selected

**Summary:** The planned study (architecture G.4.4) was not run, and no time comparison was measured.

**Reason:** The study was meant to time the department's work on its real drawings. The synthetic drawings have random layouts and connections with no engineering meaning, and the department does not use them, so timing a review of them would not show the time saved in real work.

**Outcome / Next Direction:** Recorded as deviation E3 in `Architecture_Deviations.md`. The time saving on real drawings (manual work about 10 minutes per drawing) is stated as an expected benefit, not a measured result.

### 2026-11-14 | Truth Labels for the Final 5 Drawings Confirmed

**Category:** Decision

**Status:** Selected

**Summary:** The owner confirmed the truth labels for drawings 35, 130, 294, 311 and 489, including the 25 corrections made by eye.

**Outcome / Next Direction:** The final evaluation results stand on confirmed labels.

### 2026-11-16 | Fine-Tuned Detector Test with Roboflow

**Category:** Experiment

**Status:** Planned

**Summary:** The owner plans to fine-tune a pretrained object detector on the synthetic drawings using Roboflow, then test it on the OPEN100 drawings. The work happens on a separate branch (`roboflow-tests`); the version before it is marked by the commit "before RoboFlow".

**Reason:** To compare a fine-tuned detector with the current cloud vision model and decide later which to keep. This revisits the 2026-11-10 rejection of a fine-tuned detector (ADR-015, pretrained models only).

**Outcome / Next Direction:** Not started. The current system stays unchanged until the owner decides.

> **YOLO fine-tuning log (16–18 November 2026).** The entries marked "YOLO" below come from the fine-tuning project's own log (`PID_GT_dataset/history.md`, now `training/`), copied word for word, in their original format. Paths in them (`scripts/…`, `data/…`, `runs/…`) are relative to `training/`.

### 2026-11-16 | YOLO — Setup: working rules
- **What we did:** Created `CLAUDE.md`, which sets the learning-first, step-by-step way of working, and created this `history.md` log.
- **Decisions (by Faisal):** Build and train the model one step at a time. Explain the ideas, not the code syntax. For every step, list the assumptions and check them. Faisal makes every real choice. Every step and decision is appended here.
- **Next step:** Stage 1, understanding the data.

### 2026-11-16 | YOLO — Stage 1: Step 1.1 — File and label check
- **What we did:** Ran `scripts/s1_1_inventory.py`, which counts the images and label files and reads every label line.
- **Why:** To confirm the dataset is complete and consistent before building anything on top of it.
- **Assumptions → Result:**
  1. Every one of the 50 images has exactly one label file → **held** (50/50, no orphans).
  2. Every label line has 5 values → **held** (0 bad lines).
  3. Only class ids 4 and 15 are used (1318 / 1257, total 2575) → **held** (exact match with the README).
  4. All coordinates are between 0 and 1 → **held** (0 out of range).
  5. No empty label files → **held**.
- **Results:** Boxes per drawing: min 2, median 36, max 216. The drawings are very unbalanced, so a few sheets hold a large share of the tags.
- **What we learned:** The label files can be trusted as they are. The uneven number of boxes per drawing will matter when we split.
- **Next step:** Step 1.2, image sizes and box sizes in pixels (to decide on tiling).

### 2026-11-16 | YOLO — Stage 1: Step 1.2 — Image sizes and tag sizes
- **What we did:** Ran `scripts/s1_2_sizes.py`, which reads each drawing's pixel size, converts every box to pixels, and works out what tags shrink to if the whole drawing is resized to 640 or 1280 px.
- **Why:** YOLO resizes every input to a fixed size. If the tags become too small, the model can't see them. This tells us whether we need tiling and at what scale.
- **Assumptions → Result:**
  1. Widths run from about 3,500 to 19,000 px → **held** (3509 to 19062, median 7056).
  2. Tasks 32 and 37 are portrait → **held**.
  3. Shrinking the whole drawing to 1280 px makes most tags too small → **did not hold for the frame**. At 1280 px the median tag short side is about 24 px and 0% fall under 10 px. The smallest (tasks 40, 42, 45) end up around 10–12 px, which is borderline. At 640 px, 25% fall under 10 px, so 640 is clearly too small. Open question: at about 24 px the frame is visible, but the **text inside the tag** is not. Our two classes differ only by that text (AA… versus other codes).
  4. Tags are about the same pixel size on every drawing → **did not hold**. The median tag width per drawing ranges from 59 px (task 45) to 517 px (task 46). The big sheets (13k–19k px wide) have tags of about 500 px, and the small sheets (about 5k px) have tags of about 120–185 px. Tag size grows with drawing size, so the drawings were rasterized at different resolutions.
- **What we learned:** One fixed tile size in pixels would see very different tag sizes on different sheets. We may need to rescale the drawings so tags come out at a similar size before tiling. That decision belongs to Stage 2.
- **Next step:** Step 1.3, look at real tag crops at full size and shrunk, to see what the model would actually see.

### 2026-11-16 | YOLO — Stage 1: Step 1.3 — What the model would actually see
- **Setup:** Created a `uv` project environment (Python 3.12 and Pillow), which added `pyproject.toml`, `uv.lock` and `.venv/`. Visual outputs go in `outputs/`.
- **What we did:** Ran `scripts/s1_3_tag_crops.py`. It takes one Control Valve and one Instrument DCS tag from a large sheet (task 3), a medium sheet (task 7) and the smallest-tag sheet (task 45). It shows each at full resolution and at the size it would be if the whole drawing were shrunk to 1280 px. Output: `outputs/s1_3_tag_crops.png`.
- **Why:** To see whether a model looking at a shrunk whole drawing could still find the tags and read the text that decides the class.
- **Assumptions → Result:**
  1. At full size the text is easy to read → **held**. Task 45 is tiny (58 px) but still readable.
  2. At 1280 px the frame is still visible → **mostly held**. It is clear on tasks 3 and 7 (25–48 px). On task 45 it is a 15×12 px smudge, barely a frame.
  3. At 1280 px the text is unreadable → **held for tasks 3 and 45, did not hold for task 7**. On task 7 (48 px), "AA211" and "BP001" can still roughly be read. Whether the text survives depends on the sheet.
- **Extra observations:**
  - Some instrument tags have a different shape: a rounded frame with a function letter on top (e.g. "P" over MBP32 / CP402 on task 3). Equipment tags like BP001 use the same plain rectangle as valve tags (AA211). This confirms the handoff note that, for many tags, the class can only come from the text.
  - Task 45 tags have an extra side-letter cell (e.g. "b" next to AA552).
- **What we learned:** Feeding whole drawings to YOLO is not good enough. The text is lost on large sheets, and the tags almost disappear on task 45. This supports tiling, ideally after rescaling so that tags come out at a similar pixel size. It also raises a question for Stage 2: should YOLO learn both classes, or detect a single "KKS tag" class and leave the AA / non-AA decision to OCR (as the handoff pipeline describes)?
- **Next step:** Step 1.4, class balance per drawing and the related-page groups (input for the split in Stage 3).

> **Note:** Faisal asked Claude to finish all the data-preparation steps (rest of Stage 1 and all of Stage 2) **without stopping between steps**, then report every problem and solution in one go. The decisions below were made by **Claude** and are **waiting for Faisal's review**.

### 2026-11-16 | YOLO — Stage 1: Step 1.4 — Drawing table, groups and quality checks
- **What we did:** Ran `scripts/s1_4_drawing_table.py`, which writes `data/drawings.csv` (one row per drawing: size, DPI, boxes, valve %, tier, group, style family, template, tag size). It also runs quality checks.
- **Why:** The split in Stage 3 needs to know which drawings belong together and how the classes and tiers are spread.
- **Assumptions → Result:**
  1. Classes are balanced overall and within drawings → **only overall**. It is 51% / 49% overall, but per drawing the valve share runs from 0% to 100%. Sheets 1, 2, 30, 41 and 46 have under 20% valves; sheets 14, 26 and 28 have over 80%.
  2. DPI metadata can tell us the physical sheet size → **did not hold**. Task 3 says 96 dpi, which gives an impossible 5 m sheet, and the DPI values are mixed (96–407). **We do not use DPI.**
  3. The README groups are the only related drawings → **did not hold**. The visual check (`scripts/s1_4b_compare_pairs.py`, `scripts/s1_4c_overview.py`, `outputs/overview/`) found:
     - **Task 27 is a redraw of task 1** (same GT instrumentation P&ID, Siemens and CNE versions) → new hard group G11 = [1, 27].
     - **Task 48 is the Siemens original of task 25** (same seal-air-for-burner system) → new hard group G12 = [25, 48].
     - **Task 40 contains the content of 42 + 43** (the whole air intake on one sheet) → G09 extended to [40, 42, 43].
     - **Template family:** 4, 5, 6, 15, 16, 23, 24 and 38 are the same standard hydraulic-actuator module drawn for different systems (different KKS codes, near-identical layout). This is recorded as a *soft* group (`template` column), and the decision is left to Stage 3.
     - 3 vs 11 and 40 vs 44 were checked and are **not** copies.
  4. Labels sit on the tags, including the rotated sheets 32 and 37 → **held** (all 50 checked by eye). The YOLO labels match the Label Studio JSON exactly (same counts, centre difference 0).
  5. No duplicate or tiny boxes → **held** (no boxes < 20 px, no duplicates; one slight overlap on task 1).
- **Problem: an automatic copy finder did not work.** Comparing tag "fingerprints" (small pictures of each tag) could not tell "the same tag" from "a different tag with one different digit". Two different tags on the same sheet are up to 99% alike at pixel level. The approach was dropped (script deleted) and replaced by a visual check of all 50 sheets.
- **Effect on the handoff split:** it puts 40 in train and 42/43 in test, which is **data leakage**. It also splits the hydraulic template family between train and val. The split must be revised in Stage 3.
- **Next step:** Stage 2.

### 2026-11-16 | YOLO — Stage 2: Step 2.1 — Remap classes
- **What we did:** Ran `scripts/s2_1_remap_classes.py`, which maps 4 → 0 (Control Valve) and 15 → 1 (Instrument DCS) and writes the new labels to `data/labels_2class/` with names in `data/classes_2class.txt`. The original `labels/` folder is never changed.
- **Result:** 1318 → class 0 and 1257 → class 1, 50 files. Matches.
- **Note:** a single-class "KKS tag" experiment needs no extra data, because YOLO can merge the classes at training time (`single_cls`).

### 2026-11-16 | YOLO — Stage 2: Step 2.1b — Fix two merged boxes (task 8)
- **Problem found (in Step 2.3):** two boxes on task 8 were twice the normal height (268 px against a sheet median of 136). Each one covered **two stacked valve tags** (AA329 + AA327 and AA330 + AA328). This is an annotation error.
- **Solution:** `scripts/s2_1b_fix_merged_boxes.py` splits each box at the gap between the two frames. **First attempt was wrong:** looking for "white rows" also matched the empty bottom row inside a tag, giving 81 px halves. **Second attempt:** the frame's left side line is continuous inside a tag and missing between frames. That gave halves of 128–132 px, checked by eye (`outputs/s2_1b_task8_fixed.png`). Task 8 now has 91 boxes and the total is **2577**.
- **Only the derived labels were changed.** **To do (Faisal):** fix the same two boxes in Label Studio so the source matches.
- **Also checked:** the other tall boxes (task 39 "ATM" tags, task 44 "TI" tag) are real 4-row tags, so they are correct. The task 44 box reaches a bit below the frame (loose but acceptable).

### 2026-11-16 | YOLO — Stage 2: Step 2.2 — Rescale rule
- **What we did:** `scripts/s2_2_scale_rule.py` compares rules that bring tags to a more similar pixel size.
- **Requirement:** the rule may only use information available for new, unlabelled drawings (the image size). We can't use tag sizes from the labels, and DPI is unreliable.
- **Result:** "short side → 3508 px (A3 at 300 dpi), never upscale" brings the median tag height per sheet from 45–394 px (8.8× spread) to 41–176 px (4.3× spread). The big sheets also get much smaller (fewer tiles, faster training).
- **Decision (Claude, for review):** use this rule.
- **Known weak point:** **task 40** is a 14034×9921 sheet with small tags, so its tags shrink to about 41 px. Its text is very hard to read at that size. The same will happen on any big sheet drawn with small tags.

### 2026-11-16 | YOLO — Stage 2: Step 2.3 — Tiling
- **What we did:** `scripts/s2_3_tile.py` rescales each drawing, converts it to grayscale (the input was a mix of L and RGB), and cuts it into 1024×1024 tiles with at least 256 px overlap. Output: `data/tiles/task_XX/{images,labels}` (stored **per drawing**, so the split moves whole drawings) and `data/tiles_index.csv`.
- **Rules (decided by Claude, for review):**
  - The overlap (256) must be bigger than the biggest tag. After the task 8 fix the biggest is 207 px.
  - A tag cut by a tile edge is kept, with its box clipped, if at least 60% of it is inside the tile. Otherwise the fragment is painted white, so the model never sees an unlabelled piece of a tag. A guard puts back any kept tag that a whitened fragment would have touched.
  - Blank tiles (under 0.2% ink) are skipped. Tiles with drawing content but no tags are **kept as negatives** (for example title blocks, which caused false positives before).
- **Assumptions → Result:**
  1. Every tag is completely inside at least one tile → **held** (all tags on all 50 sheets).
  2. Overlap is bigger than the biggest tag → **first did not hold** (task 8: 268 px > 256), which **led to finding the merged boxes**. After the fix it **held**.
- **Result:** 1900 tiles (1131 with tags, 769 negatives, 55 blank ones skipped), 5756 box instances (each tag appears in about 2.2 tiles because of the overlap), 1081 clipped boxes, 1949 whitened fragments. Size: 78 MB.
- **Open for Stage 4:** how many of the 769 negative tiles to use in training.

### 2026-11-16 | YOLO — Stage 2: Step 2.4 — Visual check of tiles
- **What we did:** `scripts/s2_4_check_tiles.py` draws labels on sample tiles: clipped and whitened examples, tasks 40, 45 and 32, and a negative. Output: `outputs/s2_4_tile_samples.png`.
- **Result:** boxes sit on the tags, clipped boxes at the edges are correct, and the rotated sheet looks right. On task 40 and task 45 the tags are tiny (about 30–60 px) and densely packed.
- **What we learned:** the data is ready to split. The split must respect the hard groups (now 12) and should consider the template family.
- **Next step:** Stage 3, the split. Faisal decides how to fix the handoff split's leakage (G09 = 40/42/43) and whether to keep the hydraulic template family together.

### 2026-11-16 | YOLO — Discussion: Faisal's idea of adaptive cutting + combining
- **Idea (Faisal):** Feed clear drawings to YOLO as they are. Cut only the drawings that are too big or unclear into pieces, run YOLO on each piece, then combine the results into one annotated drawing.
- **Answer:** This is doable with modest effort, and it is the planned inference method ("tiled inference + merge", Stage 6; the SAHI library does the same). The combine step: shift each tile's boxes back to drawing coordinates, then remove the duplicates that come from tile overlaps (NMS, Non-Maximum Suppression). The "is it clear enough?" test should be **tag size in pixels after YOLO's resize**, not drawing size. Tags need roughly 40 px or more for the text to survive. Under that test almost all of our drawings (about 5000 px wide) need cutting. Only small images (long side about 1024–1500 px) could go in whole.
- **Decision:** none yet. To be built in Stage 6, using the same rescale and tile rules as training.

### 2026-11-16 | YOLO — Decision: hydraulic template family split 4 / 2 / 2
- **Decision (Faisal):** Spread the 8 hydraulic-template sheets as 4 train / 2 val / 2 test, rather than keeping them all together.
- **Constraint check (Claude):** The hard groups inside the family must stay whole: G01 = [4, 5, 6], G03 = [15, 16], G06 = [23, 24], plus 38 alone. A 4/2/2 split fits exactly: **train = 4, 5, 6, 38 · val = 15, 16 · test = 23, 24** (or val/test swapped). To be confirmed in Step 3.2.
- **Caveat:** the layouts are near-identical, so val/test scores on these 4 sheets will be somewhat optimistic. It is still realistic, because future drawings will contain the same standard module. Report them separately in the evaluation.
- **Readiness check before training:** the data is verified ready (every tag fully inside at least one tile, labels aligned, no duplicate or tiny boxes, classes remapped). Machine: Apple M4 Max, 38 GB RAM, 559 GB free; training can use the Mac GPU (Ultralytics device `mps`). Known risks (not blockers): task 40's tiny tags; it is unknown whether YOLO can separate the classes by text alone; two task 8 boxes are fixed only in `data/`; the negative-tile ratio is still undecided; Ultralytics is not installed yet.

### 2026-11-16 | YOLO — Git + code reorganisation
- **What we did (Faisal's request):**
  1. Initialised git and made commit `f178c8c` ("Stages 1-2"), the restore point. `images/` (63 MB raw, never modified), `data/tiles/` and `outputs/` are git-ignored because they can be rebuilt.
  2. Merged the 11 step scripts (`scripts/s1_*.py`, `scripts/s2_*.py`) into one package, `pid_kks/`:
     - `config.py`: all paths and decided settings (groups, rescale, tile rules) in one place
     - `dataset.py`: reading drawings and label files
     - `analysis.py`: Stage 1 checks and the rescale-rule comparison
     - `labels.py`: class remap and merged-box fix, always rebuilt from the raw labels, so it can safely be run twice
     - `tiling.py`: rescale and tiles
     - `visualize.py`: all check pictures
     - `__main__.py`: one command per step, `uv run python -m pid_kks <command>` (`--help` lists them)
  3. Added `ruff` (code formatter and linter) as a dev tool; the code passes it.
- **How we checked nothing changed:** before the change we saved checksums of every derived file (1900 tiles + labels, 1900 tile labels, 50 training labels, 3 tables = 3853 files). We deleted all derived data, rebuilt it with the new code (`table` + `prepare`), and compared: **all 3853 files are byte-for-byte identical**. Every other command was run once and printed the same numbers as before.
- **Fixed on the way:** the old step 2.1b only worked if run right after 2.1 (it guessed whether the fix was already applied by counting boxes). Now `labels` always rebuilds from the raw labels and then applies the fix.
- **Next step:** Stage 3.1.

### 2026-11-16 | YOLO — Commit + Stage 3: Step 3.1 — Train / val / test, and split options
- **Commit:** `163a925` (package reorganisation) is the second restore point.
- **Concept explained:** train = what the model learns from; validation = what we use to tune settings and to choose when to stop (the model never learns from it, but our choices are fitted to it); test = touched once at the end, the honest score on unseen drawings. Data leakage = the same or copied content in two sets, which makes the scores look better than they are. Here we split by **drawing**, never by tile, and hard groups stay together.
- **Assumptions:** (1) about 70 / 15 / 15 by boxes is a good balance for 50 drawings; (2) each set should contain high, medium and low tiers; (3) the class mix (valve %) should be similar in all sets; (4) no hard group may cross sets.
- **Check of the handoff split (A):** leaks G09 (40 in train, 42/43 in test) → assumption 4 fails.
- **Proposed fix (B, Claude):** move 42 and 43 to train (with 40), move 45 to test (keeps a Doosan-style, high-tier sheet in test), and apply Faisal's hydraulic 4/2/2 (15, 16 → val; 23, 24 → test).
  - Result: train 34 sheets / 1799 boxes (70%) / valve 55%; val 8 / 372 (14%) / 40%; test 8 / 406 (16%) / 49%. No leaks. Tiers H/M/L: train 6/18/10, val 2/1/5, test 2/4/2.
  - Weak points: val has no Doosan-style sheet, and val is a bit instrument-heavy (40% valves).
- **Next step:** Faisal decides the split (Step 3.2).

### 2026-11-16 | YOLO — Stage 3: Step 3.2 — Rethinking the hydraulic 4/2/2 split
- **Faisal's concern:** the 4/2/2 split puts 2 near-copies of training sheets in test, which is a kind of cheating.
- **Claude's opinion: agree.** The 8 sheets are not exact copies (the KKS codes differ), but the layout, frame positions and surroundings are almost identical. A detector learns exactly those visual patterns, so a test score on 23/24 would partly measure memory instead of generalisation. The argument "future drawings will contain this module too" is valid, but it is better shown by a *separate* check than by mixing it into the honest test. The test set must stay clean. → **The whole template family goes to train.**
- **New option C1:** hydraulic 4, 5, 6, 15, 16, 23, 24, 38 all in train; 3 → test; 33 + 34 (G07) → val.
  - train 35 sheets / 1769 boxes (69%) / valve 53% / tiers H/M/L 6/17/12
  - val 8 sheets: 14, 30, 31, 33, 34, 35, 36, 47 / 402 boxes (16%) / valve 47% / tiers 2/3/3
  - test 7 sheets: 2, 3, 20, 21, 22, 39, 45 / 406 boxes (16%) / valve 52% / tiers 2/3/2
  - No group leaks; valve % close in all sets; every set has all tiers. Better balanced than B (val in B was 40% valves with tiers 2/1/5).
  - Rejected C2 (17 + 29 → val instead of 33 + 34): val would again be low-tier heavy (2/1/5) and instrument-heavy (43%).
- **Supersedes:** the earlier 4/2/2 decision.
- **Next step:** Faisal confirms C1, then Step 3.3 (build the split folders + `data.yaml`).

### 2026-11-16 | YOLO — Decision: split C1 confirmed
- **Decision (Faisal):** use split C1.
  - **train:** 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 23, 24, 25, 26, 27, 28, 29, 32, 37, 38, 40, 41, 42, 43, 44, 46, 48, 49, 50
  - **val:** 14, 30, 31, 33, 34, 35, 36, 47
  - **test:** 2, 3, 20, 21, 22, 39, 45
- Faisal is starting a new chat; the next one resumes at Step 3.3.
- **Next step:** Step 3.3, build the split folders and `data.yaml`, and check that no group or template crosses sets and that tiers and valve % match the numbers above.

### 2026-11-16 | YOLO — Stage 3: Step 3.3 — Split lists, data.yaml and leak check
- **What we did:** added a `split` command (`uv run python -m pid_kks split`, code in `pid_kks/split.py`, split lists in `config.SPLIT`). It writes `data/train.txt`, `val.txt`, `test.txt` (one tile image path per line) and `data/data.yaml` (where the lists are + the 2 class names), and checks the split.
- **Why:** YOLO needs to know which tiles belong to which set. The split decided in 3.2 only existed in history.md.
- **Decisions (by Faisal):** option A, list files instead of copying tiles into train/val/test folders (no duplicate data, and a split change only rewrites 3 small files). Rejected B (copied folders): a second copy of 1900 tiles that can go out of date. All 1900 kept tiles are used for now, including the 769 empty (negative) tiles; how many negatives to train on is decided in Stage 4.1.
- **Assumptions:**
  1. Every drawing is in exactly one set → **held** (50 drawings, no duplicates, none missing).
  2. No hard group or template family crosses sets → **held** (checked against both the `group`/`template` columns of drawings.csv and `config.GROUPS`). The check was also tested on a deliberately broken split (42 → test, 23 → val, 1 in two sets): it reported every problem.
  3. Numbers match Step 3.2 → **held, with one small correction.** At first train showed 1767 boxes instead of 1769: drawings.csv holds the *raw* counts, while the training labels include the task 8 fix (2 merged boxes → 4). The script now counts from the training labels → 1769. The train valve share is **52.1%**, not 53% as written in 3.2 (rounding slip in 3.2; no effect on the decision).
  4. Every tile has its label, and YOLO can read the dataset → **held.** Ultralytics 8.4.215 installed; it loaded `data.yaml` and found exactly our numbers for train and val (0 corrupt). The test set was not loaded by YOLO.
- **Results:**

  | split | drawings | tiles | with tags | empty | boxes (sheets) | box instances in tiles | valve % | tiers H/M/L |
  |---|---|---|---|---|---|---|---|---|
  | train | 35 | 1363 | 810 | 553 | 1769 | 3967 | 52% | 6/17/12 |
  | val | 8 | 294 | 187 | 107 | 402 | 878 | 47% | 2/3/3 |
  | test | 7 | 243 | 134 | 109 | 406 | 911 | 52% | 2/3/2 |

  "Box instances in tiles" is larger than the sheet boxes because tiles overlap, so a tag near a tile edge appears in 2–4 tiles.
- **What we learned:** a split can be built without copying any images. A leak check must be tested on a broken split to prove it really catches leaks. Always count from the labels the model will train on, not from an earlier table.
- **Next step:** Stage 4.1, choose the model size and training settings.

### 2026-11-18 | YOLO — Stage 4: Step 4.1 — Model and training settings, 1-epoch test run
- **Concepts explained:** epoch (one pass over all 1363 training tiles), loss (how wrong the model still is on training tiles), pretrained weights / transfer learning (start from a model trained on COCO photos, which already knows edges and shapes), early stopping and overfitting (stop when val stops improving, so the model doesn't memorise the training tiles), augmentation (small random changes so the model sees more variety).
- **Decisions (by Faisal):**
  - Model **YOLO11s** (pretrained). Rejected: 11n (likely misses small/crowded tags), 11m (slower, more overfitting risk on little data; try later if s is too weak), YOLO26s (newest but less proven; possible later comparison).
  - Augmentation: no flips, no rotation, scale 0.2 (default 0.5 would shrink 41 px tags to ~20 px), brightness 0.3, colour 0 (greyscale tiles), mosaic on (off for the last 10 epochs).
  - Keep **all 553 empty training tiles** (41%): they are full of lines and other symbols that look like tags, and teach the model what to ignore. Rejected for now: reduce to ~15%.
  - Fixed: imgsz 1024 (= tile size; the default 640 would shrink every tag), device mps, batch 8, 100 epochs with patience 20, 2 classes.
- **What we did:** settings in `config.TRAIN_SETTINGS`; new module `pid_kks/train.py`; command `train NAME [--epochs N]` (results in `runs/NAME/`, pretrained weights in `models/`; both git-ignored). Ran `train smoke --epochs 1`.
- **Assumptions:**
  1. Tags are big enough at 1024 → **held** (tag short side in tiles: median 118 px, 5th percentile 41 px, 0.2% below 32 px).
  2. The Mac GPU can train → **held** (MPS, Apple M4 Max).
  3. Batch 8 at 1024 fits in memory → **held** (10.6 GB of 38 GB).
  4. Augmentation gives realistic tiles → **held** (`runs/smoke/train_batch0.jpg`: text not mirrored, boxes on the tags, some tiles slightly zoomed out (grey border) or darkened (task 43 tile is white in the original, grey after the brightness change)). **Not yet seen:** mosaic, because with only 1 epoch it was already switched off (last 10 epochs). Check it in 4.2.
  5. Epoch time acceptable → **held** (2.1 min per epoch incl. val → at most ~3.5 h for 100 epochs; early stopping will likely end sooner).
  6. Pretrained weights help → not testable here; 493/499 weight blocks were transferred (the 6 that were not are the class outputs, which must be new for our 2 classes).
- **Results:** after 1 epoch on val: precision 0.40, recall 0.84, mAP50 0.45, mAP50-95 0.30. This is only a "the pipeline works" check, not a real result.
- **Correction:** the project venv runs **Python 3.14.4**, not 3.12 as written in the CLAUDE.md environment line (pyproject only requires ≥ 3.12). Everything works on 3.14; CLAUDE.md updated.
- **Next step:** Step 4.2, the real training run (`train baseline`), then read the loss curves.

### 2026-11-18 | YOLO — Stage 4: Step 4.2 explained + cloud GPU preparation
- **Step 4.2 explained:** the baseline run (up to 100 epochs, early stopping, best.pt chosen on val). How to read the curves: the 3 losses (box, cls, dfl) on train and val; overfitting = train loss falls while val loss rises. New terms: precision (share of drawn boxes that are real tags), recall (share of real tags found), IoU (overlap of two boxes), mAP50 / mAP50-95.
- **Cloud GPU discussion:** on the Mac a full run takes ~1.5–3.5 h. A cloud GPU mainly saves waiting time (the model is not better), and pays off most in Stage 5 when we train many runs. The drawings are real client drawings (DEWA, Jebel Ali), so uploading needs permission.
- **Decisions (by Faisal):** Faisal is allowed to upload the drawings. Use the fastest GPU of the options discussed: **RunPod A100 80 GB**. Rejected: RTX 4090 (cheaper, a bit slower), Vast.ai (private hosts, not suitable for client drawings), Colab Pro (sessions can disconnect). The baseline will run on the A100 instead of the Mac.
- **What we did (preparation only, nothing rented yet):**
  - `train` now picks the GPU itself: NVIDIA (`device 0`) if present, otherwise the Mac (`mps`); new option `--batch` (bigger GPU → bigger batch).
  - `cloud_setup.sh`: installs the project on the cloud machine, rebuilds `data.yaml` for its folder (the file holds an absolute path), checks the GPU and runs a 1-epoch test.
  - `cloud_bundle.tar.gz` (67 MB, git-ignored): all git files + the 1900 tiles; the raw drawings are not included (not needed for training). Tested by unpacking it in a new folder: `split` rebuilt the lists and `data.yaml` with the same numbers, no problems.
- **Next step:** Faisal creates the RunPod account and an A100 pod; upload the bundle, run `cloud_setup.sh`, then the baseline.

### 2026-11-18 | YOLO — Stage 4: Step 4.2 — RunPod A100 set up + GPU test, NaN problem found and fixed
- **What we did:** RunPod account (Faisal, Google sign-in, $10 credit). SSH key created on the Mac (`~/.ssh/id_ed25519`) and added in RunPod → Credentials → SSH Public Keys. Deployed 1× **A100 SXM 80 GB** (PyTorch template, 50 GB disk, $2.20/hr; Faisal confirmed). Uploaded the bundle over SSH (all 1900 tiles + labels arrived), ran `cloud_setup.sh` (torch 2.15 + CUDA 13.2, Python 3.12 on the pod).
- **Surprise:** the 1-epoch GPU test (batch 16) gave **val losses = NaN and all scores 0** (the Mac test gave mAP50 0.45). Train cls_loss also climbed during the epoch (10 → 14).
- **Diagnosis:** on NVIDIA GPUs Ultralytics uses **AMP (mixed precision)**: part of the maths in 16-bit numbers for speed. The Mac never uses it. Test with only that one change (`amp=False`): no NaN, val losses normal, mAP50 0.12 after 1 epoch. → AMP caused the NaN.
- **Fix:** `"amp": False` in `config.TRAIN_SETTINGS` (copied to the pod). Cost: ~10% slower (18.9 s vs 16.7 s per epoch).
- **Why 0.12 and not 0.45 after one epoch:** batch 16 makes 86 weight updates per epoch, batch 8 makes 171. After a single epoch the model has simply learned less; this says nothing about the final result.
- **Speed:** ~19 s per epoch on the A100 vs ~126 s on the Mac (~6.5× faster) → 100 epochs ≈ 32 min at most.
- **Next step:** Faisal decides to start the baseline run on the pod.

### 2026-11-18 | YOLO — Stage 4: Step 4.2 — Baseline run (YOLO11s, A100)
- **What we did:** `train baseline --batch 16` on the RunPod A100 (amp off). Results downloaded to `runs/baseline/` (git-ignored; `weights/best.pt` = epoch 30). Pod stopped afterwards ($0/hr). Total RunPod cost so far: **$1.39** (balance $8.61). Note: the pod sat idle ~20 min after training because my progress monitor had a bug and never reported; next time check the pod directly.
- **Run:** early stopping ended it after **50 epochs in 11 min** (~13 s/epoch); best val score at **epoch 30**.
- **Val results (best.pt, 294 tiles / 878 tag instances):**

  | class | precision | recall | mAP50 | mAP50-95 |
  |---|---|---|---|---|
  | all | 0.971 | 0.971 | 0.980 | 0.972 |
  | Control Valve | 0.953 | 0.990 | 0.979 | 0.972 |
  | Instrument DCS | 0.989 | 0.951 | 0.981 | 0.973 |

- **Assumptions:**
  1. Run finishes without crash → **held**.
  2. Train losses fall → **held** (box 0.63 → 0.23, cls 2.3 → 0.24).
  3. No strong overfitting → **held**: val losses fall fast and then stay flat; they do not rise. Train loss keeps falling slowly after epoch 30 while val stays flat = the model has learned what it can from this data.
  4. Early stopping before 100 → **held** (stopped at 50).
  5. Both classes learned → **held** (both ~0.97 mAP50-95). Confusion matrix: 21 of 460 instruments were called "valve" and 4 of 418 valves were called "instrument" (~3% class mix-up). Instruments are missed a bit more (recall 0.95), valves get a few more false alarms (precision 0.95).
  6. Mosaic pictures look right → **held** (`train_batch0.jpg`: 4 tiles per picture, text not mirrored, boxes on the tags; tags cut at the mosaic seams get small partial boxes, which is normal).
  7. Clearly better than after 1 epoch → **held** (mAP50 0.98 vs 0.45).
- **Why these scores need care (not yet a final result):**
  - Very high scores are plausible: tag frames are printed, very regular shapes, and tiles keep full resolution.
  - But val was used to choose the best epoch, so it is slightly optimistic.
  - Val is scored per **tile**, not per whole drawing. The honest result needs tiled inference + merging on whole drawings (Stage 6).
  - The confusion matrix counts 656 "background" boxes (false alarms) at its low confidence cut-off; precision 0.97 is at the best cut-off. How many false alarms remain at the confidence we would really use must be checked by looking at val predictions (Stage 5).
- **Small fix:** the end message of `train` said "100 epoch(s) took" even when early stopping ended the run sooner; it now says "training finished in X min (max N epochs)".
- **Next step:** Stage 5, look at the real mistakes on val pictures, choose the confidence threshold, decide if any tuning is worth trying.

### 2026-11-18 | YOLO — Stage 5: Step 5.1 — Mistakes on the val set
- **Concepts explained:** confidence threshold (low = fewer misses, more false alarms; high = the reverse), false positive / false negative, F1. Stage 5 plan: 5.1 mistakes, 5.2 threshold, 5.3 whole-drawing prediction scored on the val drawings, 5.4 tuning only if needed.
- **Decisions (by Faisal):** a **missed tag is worse** than a false alarm (lean to a lower threshold). Run Stage 5 on the Mac (prediction is fast and free).
- **What we did:** new module `pid_kks/evaluate.py` + command `mistakes [--conf C]`. It predicts every val tile once (saved in `runs/baseline/val_predictions.json`), matches predictions to labels (IoU ≥ 0.5), counts correct / mix-up / false alarm / missed at several thresholds, and draws one picture per mistake (`outputs/s5_1_fn.png`, `s5_1_fp.png`, `s5_1_mixup.png`; drawing code in `visualize.mistake_sheet`). Runs in ~8 s on the Mac.
- **Results (294 val tiles, 878 tag instances; tiles overlap, so one tag can count 2–4 times):**

  | conf | correct | mix-ups | false alarms | missed |
  |---|---|---|---|---|
  | 0.05 | 853 | 25 | 25 | 0 |
  | 0.10 | 853 | 25 | 15 | 0 |
  | 0.25 | 853 | 25 | 7 | 0 |
  | 0.50 | 853 | 25 | 2 | 0 |
  | 0.75 | 851 | 25 | 1 | 2 |

- **Assumptions:**
  1. Most of the 656 "false alarms" of the confusion matrix are low-confidence → **held**: only 25 at conf 0.05 and 7 at 0.25 (the matrix counts boxes down to a very low confidence).
  2. Mistakes fall into a few clear types → **held**, see below.
  3. Some "mistakes" are label errors → **held, strongly** (see mix-ups).
- **Missed tags:** **none** at any threshold up to 0.5.
- **Mix-ups (25 instances ≈ 10 different tags, all on drawings 33, 35, 36):** reading the codes with the README rule (equipment code `AA…` → Control Valve, anything else → Instrument DCS):
  - Drawings 35/36: tags like `MBV21 AA301`, `MBV31 AA306`, `MBV31 AA302`, `MBV25 AA252`, `MBV21 AA207`, `MBV24 AA281`, `MBV35 AA251` are **labelled Instrument DCS, the model says Control Valve** → by the rule the **label is wrong**, the model is right (≈ 8 tags).
  - Drawing 33: `MBA51 BB001` (a tank) is **labelled Control Valve, the model says Instrument** → by the rule the **label is wrong** (1 tag).
  - Drawing 35: `MBV23 AC` is labelled Instrument, the model says Valve → **real model mistake** (1 tag, 2 instances).
  - So of 25 mix-ups, about 23 are probably label errors and 2 are real model errors.
- **False alarms at 0.25 (7):**
  - 3 are **double boxes** on tags cut by the tile edge: the tag is found correctly (e.g. valve 0.92) and a weak second box of the *other* class (0.29–0.55) sits on the same spot. Cause: YOLO removes overlapping boxes per class only. Possible fix: class-agnostic NMS (keep only the strongest box, whatever its class).
  - 4 are real false alarms on non-tags: a nitrogen tank symbol "N₂" on drawing 33 (conf 0.89, plus its cut half in the next tile), a generator circle "G" on 36 (0.31), a cut symbol at a tile edge on 14 (0.29).
- **What we learned:** the model already reads the difference between AA and other codes quite well; YOLO alone was expected to struggle with this (handoff §1), but on val it gets it right except for 1 tag. The val score was pulled down by label errors, not by the model. Label errors of the same kind may also exist in train and test.
- **Next step:** Faisal checks the flagged labels, and decides how to handle possible label errors in train and test.

### 2026-11-18 | YOLO — Stage 5: Step 5.1b — Label check in Label Studio (read only)
- **What we did (Faisal's request):** read the annotations of tasks 1–50 through Label Studio's API in Chrome (read only, nothing changed). Compared each annotation box with the automatic pre-annotation (`kks-tag-detector-v1`).
- **Results:**
  - Label Studio matches our export exactly (e.g. task 33: 33 boxes = 22 valve / 11 instrument; 35: 123 = 63 / 60; 36: 92 = 39 / 53).
  - **1902 of 2575 boxes (74%) are the automatic pre-annotation, unchanged** (`origin: prediction`). 673 boxes are manual: task 1 (60, redrawn), tasks 40, 42, 43, 44, 45 (606, re-detected), plus single fixes on 13 (3), 20 (2), 35 (2).
  - **On no task was any box's class changed** compared with the pre-annotation. The class of every box comes from the automatic rule (read the text, "starts with AA" → valve).
  - Tasks 33, 34, 36 are 100% automatic; task 35 has 2 manual boxes.
- **What this means:** the mix-ups found in 5.1 (AA tags labelled Instrument on 35/36, BB001 labelled Valve on 33) are errors of the automatic text rule that the review did not catch. Not a deliberate labelling choice. The same kind of error can be anywhere in the 42 automatically labelled drawings, in train, val and **test** (test drawings 2, 3, 20, 21, 22, 39 are automatic; 45 is manual).
- **Next step:** Faisal decides how to clean the labels (option A/B/C from 5.1).

### 2026-11-18 | YOLO — Stage 5: Step 5.1c — Double-box fix + disagreement list (train + val)
- **Decisions (by Faisal):** option **A**: model-assisted label check on train + val, Faisal fixes in Label Studio, then retrain; test drawings (2, 3, 20, 21, 22, 39) checked by Faisal **without** the model's list, so the test stays independent. Turn on the double-box fix.
- **Double-box fix:** `config.PREDICT_SETTINGS` with `agnostic_nms=True` (on one spot keep only the strongest box, whatever its class). Val at conf 0.25: false alarms 7 → 4, nothing lost (still 853 correct, 0 missed).
- **What we did:** command `disagreements` (`evaluate.disagreements`): predicts all train + val tiles, moves every box back to whole-drawing coordinates (%), matches it to the Label Studio box, and merges the duplicates from overlapping tiles. Output: `outputs/s5_1c_disagreements.csv` (task, LS box id, label, model, conf, x%, y%) + pictures `s5_1c_class.png`, `s5_1c_missed.png`, `s5_1c_extra.png`. Runs in ~25 s.
- **Results:**
  - **Class differs: 20 tags** (train 10, val 10). Reading the codes: **18 are label errors** (AA tags labelled Instrument: 7 k7_47, 13 k13_1/11/12/20/21, 42 eFiwaqraPu, 50 k50_15, 35 k35_10/38/46/52/54, 36 k36_13/61/68; non-AA tags labelled Valve: 8 k8_80 BP001, 33 k33_2 BB001), **2 are model errors** (35 k35_41 "MBV23 AC"; 40 DDyN4OsAlA, tiny tag, probably AT003, to be confirmed).
  - **Label not found by the model: 0.**
  - **Model box without label: 14**, almost all real false alarms (tank/vessel symbols on 7 and 33, "NC" marks on 18 and 40, title block on 32, cut fragments on 4, 42, 43). One to look at: task 40 at x=68.8%, y=45.0% (tiny framed tag, maybe a BR pipe tag).
- **Caution:** on train the model has learned these labels, so some train errors may not be flagged.
- **Next step:** Faisal fixes the 18 labels in Label Studio (or lets Claude apply them through the API) and checks the test drawings himself; then rebuild labels and retrain.

### 2026-11-18 | YOLO — Stage 5: Step 5.1d — 18 label fixes applied in Label Studio
- **What we did (Faisal's request):** Claude changed the class of the 18 boxes from Step 5.1c through the Label Studio API (in Chrome, Faisal's session). First a dry run checked that every box existed and had the expected old class (all OK). Then one PATCH per annotation, only the `rectanglelabels` of those boxes changed; all other boxes untouched.
  - → Control Valve (16): 7 k7_47; 13 k13_1, k13_11, k13_12, k13_20, k13_21; 35 k35_10, k35_38, k35_46, k35_52, k35_54; 36 k36_13, k36_61, k36_68; 42 eFiwaqraPu; 50 k50_15
  - → Instrument DCS (2): 8 k8_80 (BP001); 33 k33_2 (BB001)
  - Not changed (model was wrong): 35 k35_41 (MBV23 AC), 40 DDyN4OsAlA (AT003).
- **Check:** read back all 50 tasks: still 2575 boxes; exactly 17 boxes now differ from the original pre-annotation (= the 17 fixed boxes that have a pre-annotation), and task 42's hand-drawn box eFiwaqraPu is now Control Valve (task 42: 84 valve / 70 instrument, was 83 / 71).
- **Backup of the old state:** `annotations_full.json` (the original export, unchanged).
- **Still open:** Faisal's own check of the test drawings 2, 3, 20, 21, 22, 39. Our training data (`labels/`, `data/labels_2class`) does not have the fixes yet.

### 2026-11-18 | YOLO — Stage 5: Step 5.1e — Test label check (no model), labels v2, data rebuilt
- **Faisal's request:** "check whatever is needed and tell me when we are ready for the next step".
- **Test label check, independent of the model:** new command `label-crops TASK ...` (`visualize.label_crops`) cuts every labelled tag of a drawing from the original image and groups the crops by label (`outputs/label_crops/`). Claude read every tag of the 6 automatic test drawings (2, 3, 20, 21, 22, 39) against the AA rule. **No model output was used**, so the test set stays independent.
  - Clean: 2, 3, 20, 22.
  - **5 errors**, all AA tags labelled Instrument: task 21 k21_31 (MBU46 AA151), k21_55 (MBU41 AA314), k21_61 (MBU41 AA324), k21_67 (MBU41 AA151); task 39 k39_22 (11SAM30 AA007). Confirmed on a second crop of exactly those boxes.
  - Applied in Label Studio (same method as 5.1d: dry run, PATCH, read back). Label Studio now has **23 fixes** in total (18 train/val + 5 test).
- **Labels v2:** `annotations_v2.json` = original export + the 23 fixes. Checked against Label Studio with a fingerprint of all 50 tasks (class of every box in order + sum of coordinates): **identical**. `annotations_full.json` stays as the original.
- **Code:** `labels` now takes the class of each box from `config.LABEL_STUDIO_FIXED` (annotations_v2.json); coordinates stay those of the raw YOLO export. It checks that the raw label and the Label Studio box are the same box (same count, same order, same centre), otherwise it stops. (Checked first: the order is the same on all 50 drawings.)
- **Rebuilt** `prepare` + `split`. Before/after check: exactly **23 label lines changed, class only**; all 1900 tile images and `tiles_index.csv` byte-identical. Training classes now 1339 valve / 1238 instrument. Valve share: train 53%, val 49%, test 53%.
- **Baseline re-scored on val with the corrected labels** (conf 0.25, agnostic NMS): 876 correct / 2 mix-ups (MBV23 AC, one tag in two tiles) / 4 false alarms / **0 missed** → precision 0.993, recall 0.998. (The baseline was trained on the old labels; retraining on the fixed labels is next.)
- The old cached predictions (they held the old labels) were deleted; `cloud_bundle.tar.gz` rebuilt with the fixed labels and `annotations_v2.json`.
- **What we learned:** a model can be a good second reviewer of its own training labels, but for the test set the check must be done without it. 23 of 2575 boxes (0.9%) had the wrong class; all came from the automatic pre-annotation.
- **Next step:** retrain on the fixed labels (RunPod), then Step 5.2.

### 2026-11-18 | YOLO — Stage 5: Step 5.1f — Retrained on the fixed labels (run `fixed`)
- **What we did (Faisal approved):** started the RunPod pod again. Its old A100 machine was taken, so RunPod migrated it to a new pod `8isql2k7ppr6dl` (same A100 SXM, $2.20/hr). Uploaded the rebuilt bundle, ran `split` + `train fixed --batch 16` (same settings as the baseline: YOLO11s, imgsz 1024, amp off, agnostic NMS only at prediction). Downloaded `runs/fixed/`, **stopped the pod** ($0/hr; both pods stopped). Cost ≈ **$0.46** (balance $8.03).
- **Run:** early stopping after 55 epochs (13.3 min incl. install), best epoch 35. Ultralytics val: P 1.000, R 1.000, mAP50 0.995, mAP50-95 0.987 (baseline: 0.971 / 0.971 / 0.980 / 0.972, but on the old labels).
- **Comparison on val with the fixed labels** (`mistakes --weights RUN`, agnostic NMS, 878 tag instances):

  | conf | baseline: correct / mix-up / false alarm / missed | fixed: correct / mix-up / false alarm / missed |
  |---|---|---|
  | 0.05 | 876 / 2 / 22 / 0 | 878 / 0 / 16 / 0 |
  | 0.10 | 876 / 2 / 12 / 0 | 878 / 0 / 3 / 0 |
  | 0.25 | 876 / 2 / 4 / 0 | 878 / 0 / 2 / 0 |
  | 0.50 | 876 / 2 / 1 / 0 | **878 / 0 / 0 / 0** |
  | 0.75 | 874 / 2 / 1 / 2 | 878 / 0 / 0 / 0 |

- **What we learned:** cleaning 0.9% of the labels removed the last mix-ups (also the `MBV23 AC` tag the baseline got wrong) and most false alarms (the N₂ tank is gone). From conf 0.5 to 0.75 the model is perfect on the val tiles.
- **Caution:** val is only 8 drawings, it was used for early stopping, and it is scored per tile. The honest numbers still need whole drawings (5.3) and the test set (Stage 6).
- **Code:** `mistakes` got `--weights RUN` (pictures now named `s5_1_<run>_<kind>.png`).
- **Next step:** Step 5.2, choose the confidence threshold (missed tag is worse).

### 2026-11-18 | YOLO — Stage 5: Step 5.2 — Confidence threshold analysis (model `fixed`, val)
- **Concepts explained:** threshold (too high → missed tags, too low → false alarms), the "gap" / safe zone between the lowest confidence of a real tag and the highest confidence of a false alarm, precision-recall curve, F1. The threshold is chosen on val and then frozen for the test.
- **What we did:** command `threshold [--weights RUN]` (`evaluate.threshold`): uses the saved val predictions, prints the lowest confidences of real tags per class, the highest confidences of false alarms, the safe zone and a threshold table; picture `outputs/s5_2_confidences.png` (`visualize.confidence_plot`).
- **Results:** all 878 real tag instances found with the right class; lowest confidences: Control Valve 0.910, Instrument DCS 0.853. 66 false alarms, almost all < 0.10; highest 0.356, 0.254, 0.186. **Safe zone 0.356 .. 0.853.** F1 = 1.000 for thresholds 0.40–0.80; at 0.25: 0 missed, 2 false alarms; at 0.90: 2 missed.
- **Assumptions:** (1) clear gap between real tags and false alarms → **held** (wide, ~0.5). (2) both classes equally confident → **mostly held** (instruments a bit lower, 0.853 vs 0.910). (3) the gap will be smaller on new drawings → not testable on val; choose a round value with margin.
- **Options given to Faisal:** A 0.25 (recall first, recommended), B 0.40 (lowest F1-peak value, 0 false alarms on val), C 0.50 (middle of the safe zone).
- **Next step:** Faisal chooses the threshold, then Step 5.3 (whole-drawing prediction on the val drawings).

### 2026-11-18 | YOLO — Stage 5: Steps 5.2 decision, 5.3 whole-drawing prediction, 5.4 skipped → ready for the test
- **Faisal's request:** take the recommended options and prepare everything up to the final test, then stop.
- **Decisions (recommended options, confirmed by Faisal):** threshold **0.25** (recall first; rejected 0.40 and 0.50, less margin for missed tags); final model **`fixed`**; agnostic NMS on. Frozen in `config.FINAL_CONF`, `config.FINAL_WEIGHTS`.
- **Refactor:** `tiling.rescaled_drawing(task)` is now shared by training and prediction, so prediction cuts exactly the same pixels. Checked by re-tiling everything: all 1900 tile images, all tile labels and `tiles_index.csv` byte-identical.
- **Step 5.3, whole-drawing prediction** (`pid_kks/predict.py`, command `drawings --split val`):
  - Cut the rescaled drawing into the training tiles (all tiles, also blank ones), predict each tile (conf 0.01 so mAP can be computed), move the boxes to the original drawing.
  - Merge duplicates from overlapping tiles: boxes that do not touch an inner tile edge go first (a tag is always fully inside at least one tile), then by confidence; a box is dropped if more than 50% of the smaller box lies inside an already kept box (`config.MERGE_OVERLAP`).
  - Score per drawing at the threshold (correct / mix-up / false alarm / missed), per tier, and COCO-style AP50 / AP50-95 per class (101 recall points). One picture per drawing in `outputs/s5_3_<split>/` (green correct, orange mix-up, red false alarm, magenta missed).
- **Result on the 8 val drawings (model `fixed`, threshold 0.25):** 402 tags → **402 correct, 0 mix-ups, 0 missed, 2 false alarms**; precision 0.995, recall 1.000; mAP50 1.000, mAP50-95 0.991 (valve 0.989, instrument 0.993). Per tier: high 215/215 (1 false alarm), medium 142/142 (1), low 45/45.
  - The 2 false alarms (both at tile edges): drawing 30, a rectangular equipment symbol (conf 0.36); drawing 36, a thin sliver of a cut tag next to `MBV31 AA151` that the merge rule did not absorb (overlap just under 50%). Not tuned further, to avoid fitting the merge rule to val.
- **Assumption "whole-drawing results ≈ per-tile results"** → **held** (per tile: 0 missed, 2 false alarms; whole drawings: the same).
- **Step 5.4 (tuning): skipped.** Val shows no weakness (0 missed, 0 mix-ups), so there is nothing to tune; extra runs would only fit val more.
- **Test guard:** `drawings --split test` refuses to run without `--final`, so the test set cannot be used by accident.
- **Ready for Stage 6:** one command, `uv run python -m pid_kks drawings --split test --final` (≈ 15 s on the Mac). It uses exactly the settings above, which are now frozen.

### 2026-11-18 | YOLO — Stage 6: Final test (run once) + first look at the mistakes
- **What we did (Faisal: "run the final test on the Mac"):** `uv run python -m pid_kks drawings --split test --final` at commit `070ae10`, settings frozen (model `fixed`, threshold 0.25, agnostic NMS, whole-drawing tiling + merge, IoU 0.5). Ran once, 8 s on the Mac. Predictions saved in `runs/fixed/drawings_test.json`, pictures in `outputs/s5_3_test/`.
- **Official test result (7 drawings, 406 tags):**

  | task | tags | correct | mix-ups | false alarms | missed |
  |---|---|---|---|---|---|
  | 2 | 26 | 26 | 0 | 1 | 0 |
  | 3 | 68 | 68 | 0 | 0 | 0 |
  | 20 | 96 | 96 | 0 | 1 | 0 |
  | 21 | 71 | 71 | 0 | 1 | 0 |
  | 22 | 3 | 3 | 0 | 0 | 0 |
  | 39 | 46 | 33 | 0 | 14 | 13 |
  | 45 | 96 | 65 | 31 | 10 | 0 |
  | **all** | **406** | **362** | **31** | **27** | **13** |

  **Precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723** (valve AP50 0.906 / AP50-95 0.775; instrument 0.857 / 0.671). Per tier: high 161/192 correct (31 mix-ups, all on 45), medium 172/185 (13 missed, all on 39), low 29/29.
- **Surprise → stopped and analysed (diagnostics on the saved predictions; the official numbers above do not change):**
  - **5 of 7 drawings (2, 3, 20, 21, 22): 264/264 tags correct, 0 missed, 3 false alarms.** Same quality as val.
  - **Drawing 39 — box-size disagreement, not a detection failure.** All 46 tags are found with the right class (with a looser overlap rule, IoU 0.3: 46 correct, 0 missed, 1 false alarm). The labels cover only the top two rows of the frame (system + equipment code, median height 67 px); the model draws the whole frame including the location row "11UMB/11USA" (116 px). The README says a box covers the whole frame including the location row, so the **labels on 39 are too small**. The 33 "correct" ones only just pass IoU 0.5 (median 0.53). The 13 missed + 13 of the false alarms are the same tags counted twice.
  - **Drawing 45 — real model weakness: classes on very small tags.** All 96 tags are found (class-agnostic: 96/96, 0 missed), but **31 of 96 get the wrong class** (18 valve→instrument, 13 instrument→valve), e.g. `BP052` called valve, `AA352` called instrument. Its tags are **45 px** tall; the other Doosan sheets (40, 42, 43, 44, all in train) have 104–118 px. After rescaling, the text is too small to read reliably, so the class becomes a guess. The 10 false alarms are mostly framed `BRxxx` pipe tags (by convention not boxed) and small symbols.
  - **Why val did not show this:** val had no Doosan-style sheet (noted as a weak point of the split in Step 3.1) and no sheet with 39's label style.
- **What we learned:** finding tags generalises very well (on all 7 test drawings, every tag was found somewhere). The class is the weak part on drawings with tiny text, which supports the original plan (handoff §1): YOLO finds the frame, OCR reads the code and decides the class. And: a test set can reveal label problems that train/val did not show.
- **Rule kept:** the test set was used once; nothing is tuned on it. Any improvement must be measured on new drawings (e.g. the 25 unannotated ST sheets, tasks 51–75).
- **Next step:** Stage 7 with Faisal: decide how to report (official numbers + explained diagnostics) and what to do next (label convention on 39; OCR for the class; fresh test drawings).

### 2026-11-18 | YOLO — Stage 7: Final evaluation and project close
- **Decision (by Faisal):** accept the result. A "perfect" score is not the goal; further gains would mostly fit these 50 drawings. Rejected for now: OCR for the class, higher resolution for small tags, relabelling drawing 39 (kept as future work).
- **Final model:** `runs/fixed/weights/best.pt` (YOLO11s, retrained on the 23 label fixes), threshold 0.25, agnostic NMS, whole-drawing tiling + merge (`drawings` command).
- **Official result (test, used once):** precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723 (406 tags, 7 drawings). These numbers are reported as they are; the diagnostics explain them but do not replace them.
- **Validation (whole drawings):** precision 0.995, recall 1.000, mAP50 1.000, mAP50-95 0.991.
- **Known limits:**
  1. Detection is reliable: on all 7 test drawings every tag frame was found.
  2. The class is unreliable on very small tags (~45 px, drawing 45: 31 of 96 wrong).
  3. Drawing 39's labels cover only 2 of the 3 frame rows, while the README convention (and the model) use the whole frame, so its score is pulled down by the box-size difference.
  4. Tested on 7 drawings from one plant; other drawing styles (e.g. the ST sheets) are untested.
  5. Use with a person checking the output.
- **Future work:** OCR on each found tag to decide the class from the KKS code (the original plan in the handoff notes); keep small-tag drawings at higher resolution; one clear box rule checked across all labels; a fresh test set (e.g. ST sheets 51–75 once labelled).
- **Cost:** RunPod total ≈ $1.97 of $10 (balance $8.03); both pods stopped.
- **Files:** `PORTFOLIO_SUMMARY.md` (portfolio text in Faisal's style).
- **What we learned overall:** the data (grouping, split, labels) mattered more than any training setting; a model can help find its own label errors, but the test labels must be checked without it; a test set used once shows weaknesses that validation cannot.

### 2026-11-18 | Fine-Tuned YOLO Tag Detector Trained on Real GT Drawings

**Category:** Experiment

**Status:** Successful

**Summary:** The fine-tuning test was done differently from the 16 November plan, which is now Superseded: not with Roboflow on synthetic drawings, but with Label Studio and YOLO11s on 50 real GT drawings (2,577 hand-checked KKS tag boxes, 2 classes: valve tag `AA…` and other tag). The model finds the KKS tag frames, not the symbols, and does not read the tag text. Drawings were split by drawing (35 train, 8 validation, 7 test), and the test set was used once. Validation: precision 0.995, recall 1.000. Test (406 tags): precision 0.862, recall 0.892, mAP50 0.881. Every test tag was found; the losses come from one drawing whose labels cover only part of the frame and one drawing with very small tags, where about a third got the wrong class. About 1 second per drawing on the Mac, no cost per drawing; training cost about $2. Full details are in `PID_GT_dataset/history.md`.

**Reason:** To test whether a fine-tuned detector on the real drawings works better than the cloud model, and to return to the drawings the department actually uses.

**Outcome / Next Direction:** Finding tags is reliable; the class is weak on very small tags. Compared with the current system in `Comparison_Gemini_vs_YOLO.md`.

### 2026-11-18 | YOLO Model Selected for the Final System; Return to Real GT Drawings

**Category:** Scope Change

**Status:** Selected

**Summary:** The owner decided that the final system will use the fine-tuned YOLO tag detector on the real GT drawings. This reverses three earlier decisions: pretrained models only (26 October), the rejection of a fine-tuned detector (10 November) and the synthetic-only scope (12 November).

**Reason:** The detector meets the reading targets on unseen real drawings, runs locally, needs no API key and costs nothing per drawing.

**Outcome / Next Direction:** Open points for the owner: how the two classes map to Include, Exclude and Review; whether tag reading (OCR) is added now or left as future work; whether the hosted website may hold real drawings; how decisions are evaluated without Include/Exclude labels on the GT drawings; informing the doctor of the change.

### 2026-11-19 | Gemini Replaced; Criteria Removed; GT Only; Local Deployment

**Category:** Scope Change

**Status:** Selected

**Summary:** The owner decided:
- The fine-tuned YOLO tag detector fully replaces Gemini 3.8 Flash. The Gemini code and the synthetic evaluation are saved under a git tag and removed from the code; their results stay in the report as the earlier tested approach.
- Only the company's GT drawings are used. ST drawings are out of scope.
- The equipment-selection criteria are no longer applied. Every found tag starts as Include, and the user excludes what is not wanted before export. Only two statuses remain (Include, Exclude); Review is dropped. Export marks go around the tag frame, coloured by class (blue for valves, pink for instruments).
- Tag reading (OCR) gets a short test. If it is not straightforward, KKS reading is cancelled and left as future work.
- Everything runs locally, as in the original architecture: FastAPI and PostgreSQL on the owner's machine. Railway and Supabase are no longer used.
- The YOLO fine-tuning work is merged into the main project, keeping its full commit history, and the two history files become one.

**Reason:** The ST department has no constant annotation standard, while GT does. The drawings are confidential, so they stay on the owner's machine. Without tag reading, the two classes cannot support the criteria rules.

**Outcome / Next Direction:** How the system runs locally (Docker Compose or no containers) is still to be decided. The doctor is to be told that the project returns to real GT drawings.

### 2026-11-19 | Local Run Without Containers

**Category:** Decision

**Status:** Selected

**Summary:** The system runs directly on the owner's Mac: the website with uv and PostgreSQL as a local service, as in the graded architecture (Phase 6). The Docker files and the Railway and Supabase setup were removed.

**Reason:** For the 5–6 users on presentation day there is no visible difference, but Docker on a Mac cannot use the Mac's GPU, so each drawing would be processed on the CPU only and users would wait longer.

### 2026-11-19 | YOLO Work Merged Into the Main Project

**Category:** Result

**Status:** Successful

**Summary:** The fine-tuning project now lives in `training/` inside the main project, with its full commit history; the two history files are merged into this one. The last Gemini state is kept under the git tag `gemini-final`. The detector replaced the reading step of the system. Checks: on the 8 validation drawings the system finds exactly the same tags as the scored training run; uploading the company PDFs gives the same tags as the training images on the 7 test drawings (419 of 420 boxes); a 3-page company drawing went through the website with local PostgreSQL (97, 72 and 3 tags, about 1–3 s per page), and the export marks land on the tag frames, blue for valves and pink for instruments.

**Outcome / Next Direction:** The company drawings and the model file stay out of git. Report and presentation still to be updated.

### 2026-11-19 | KKS Reading (OCR) Tested and Kept

**Category:** Experiment

**Status:** Successful

**Summary:** A short test read the KKS code inside each tag found on the 8 validation drawings (the test drawings were not used), with the same OCR runtime chosen in Phase 4. 399 of 404 tags (98.8%) gave a complete code (system + equipment). A random sample of 40 tags checked by eye was read correctly; of the rest, 2 valve codes were misread ("AA" read as "AR"). Processing, detection and reading together, takes about 6 seconds per drawing. The test also found 2 pump tags (`MBA51 AP001`, `AP002`, drawing 33) labelled as valves in the validation set, which the detector also calls valves: label errors that remain.

**Reason:** The owner's condition was to keep KKS reading only if it proved straightforward.

**Outcome / Next Direction:** Kept. The tag column is now filled automatically; a tag that cannot be read stays empty for the user to type. The class still comes from the detector.

### 2026-11-19 | Model File Kept Out of Git

**Category:** Decision

**Status:** Selected

**Summary:** The trained model file (18 MB) is not added to git or pushed to GitHub. It stays on the owner's Mac, where the demo runs; it can be added to the submission package if sharing it is allowed.

**Reason:** The model was trained on the company's drawings. Once a file is in git history it is hard to remove, and whether a file made from company data may leave the Mac is a company question.

### 2026-11-19 | Cloud Deployment Shut Down

**Category:** Decision

**Status:** Selected

**Summary:** At the owner's request, the Railway website was taken offline, the Railway Hobby subscription was cancelled (final amount $0; active until 14 December 2026, then it ends) and the Supabase `pid-scope` database was paused. Nothing was deleted; both can be restored.

**Reason:** The system now runs only on the owner's Mac; the cloud deployment of the earlier synthetic version was no longer used.

### 2026-11-19 | Doctor Informed; Submission as One Zip

**Category:** Decision

**Status:** Selected

**Summary:** The owner has informed the doctor of the return to the real GT drawings, the YOLO model and the removal of the criteria. The submission is one zip file with everything the implementation deliverable asks for, except the demonstration video, which the doctor cancelled in class. Merging into `main` and pushing to GitHub are postponed; the owner decides later. The owner fills in the course code, course name and instructor name on the report cover by hand. The public dataset of the earlier phase is PID2Graph (the OPEN100 P&IDs and the synthetic P&IDs).
