# Project Memory — AI-Assisted P&ID Equipment Scope Identification and Annotation System

_Last updated: 2026-10-04. Labels: **Confirmed**, **Proposed**, **Candidate**, **Optional**, **Out of scope**, **Needs domain validation**._

## 1. Project Identity

- **Final title:** AI-Assisted P&ID Equipment Scope Identification and Annotation System.
- Individual university AI-enabled Software Engineering project for **scanned P&IDs** (PDFs/images).
- **Confirmed:** existing pretrained models only; no model trained from scratch. Limited fine-tuning is an **optional fallback** only if experiments show it is necessary and feasible.
- Deliverable: `submitted_file.md`. `project_proposal.md` is the assignment brief only (never edit it).

## 2. Real Company Problem (confirmed facts)

- The company has a separate VR system where selected P&ID equipment can later be linked to VR images of physical plant equipment. Including every P&ID item increases cost, work, and visual clutter.
- Current process is manual: engineers inspect each scanned P&ID, identify equipment, read KKS/tag numbers, decide what is in the VR scope, mark selected items, and check the final drawing.
- **About 10 minutes per P&ID on average** (less for simple, more for complex drawings), based on direct workplace observation, not an external study.
- **Thousands of P&IDs** overall, and review continues until the VR project ends; cumulative effort is large (e.g., 1,000 drawings ≈ 167 hours). No station count is needed.
- KKS = identification system giving each piece of plant equipment a unique code; "KKS/tag" = the ID written next to equipment on the drawing.

## 3. External VR Company Boundary

The external VR company is **not a user** and has no access to the internal system, data, or intermediate results. In the real workflow it only receives final verified annotated P&IDs.

## 4. Users: Real World vs Semester Prototype

- **Real-world intended users (primary):** department engineers who review P&IDs and confirm or change equipment statuses.
- **Real-world stakeholders (secondary):** senior engineers and managers who may check results and change decisions. Real-world workflow only; **no roles/permissions are implemented** in the prototype.
- **Semester prototype users:** approximately **5–6 classmates**, test users under supervision. They are **not** company engineers or domain experts. Their changes are only for workflow, usability, and concurrency testing, never reference labels or AI-quality ground truth, and their approval is not engineering approval.
- **Confirmed:** no user accounts, usernames, passwords, employee IDs, names, authentication, or role-based access control. Each browser session gets an **anonymous session ID**; uploads, jobs, and results are linked to it. Target: **0 cross-session file/job/result mix-ups**.

## 5. Outputs and Structured Data

- **Main output:** the original P&ID with verified markings around verified Include items only.
- **Structured data for ALL detected equipment** (not only selected items), where available: equipment type/ID, bounding box/location, KKS/tag, initial system status, final user-confirmed status, confidence/review information, corrections. Selected items can be exported as CSV. Data stays inside the company/department.

## 6. Equipment-Selection Criteria and Terminology

- Detailed criteria: `equipment_selection.md`. Summary: **Include** physical equipment important to the main process, operation, monitoring, control, or protection; **Exclude** maintenance/isolation/minor drain-vent-bypass items and non-physical logic; **Review** context-dependent items.
- **Needs domain validation:** describe the criteria as "provided by the department and validated by domain experts before final evaluation". Formal approval is not confirmed, so do not call them "approved".
- Criteria are a company/engineering responsibility. **AI must not invent rules or criteria.**
- **Terminology (use consistently):** *equipment-selection criteria* = the department's policy; *deterministic rules* = the clear parts of the criteria written as code; *marking rules* = how a verified Include item is marked (department style). Say "initial system status", not "AI decision" (rules also contribute). "Review" = status; "review" = human activity. Say "crowded regions" and "low-confidence or unrecognized symbols" (not "unfamiliar symbols").

## 7. Review, Overrides, and Verification (confirmed rules)

- Initial statuses: Include, Exclude, Review. **Review = the system is not confident enough for an automatic Include/Exclude decision and needs a human decision.** Triggers: low detection confidence, unclear OCR/KKS, ambiguous tag association, low-confidence or unrecognized symbols, poor scan quality, AI component disagreement, unclear process context, crowded regions. Prefer Review over guessing.
- Review is triggered by uncertainty, but **human oversight covers the whole result**: every initial status is editable (Include→Exclude, Exclude→Include, Review→Include, Review→Exclude).
- Initial system status is stored separately from the final user-confirmed status; the interface shows which is the system suggestion and which is user-confirmed.
- **Verified workflow:** (1) system creates initial statuses; (2) user can inspect and change any item; (3) every unresolved Review item must become Include or Exclude before approval; (4) user approves the drawing after reviewing it, including a visual check for missed equipment; (5) an approved drawing is verified; (6) only verified Include items appear in the exported annotated P&ID. Review may appear in the working preview, never in the verified export.
- **Prototype approval only means the software review workflow is complete; it is not formal engineering approval.** In real company use, final engineering verification is done by the appropriate department engineers.
- **Missed detections:** the system only classifies detected equipment. During final verification the user inspects the drawing for missed equipment; missed items are handled manually; detection recall is measured on the labeled evaluation set. Manually adding missed bounding boxes is future work only.
- Annotation uses normal software (e.g., PyMuPDF/OpenCV), not AI. Every status change updates both stored data and annotation.

## 8. Architecture and Pipeline

- **Architecture:** Browser/Web UI (anonymous session) ↔ FastAPI backend (**Proposed**) ↔ PostgreSQL (**Proposed**) + local file storage ↔ background job worker ↔ local AI pipeline.
- Uploaded/generated files live in a local data directory; the database stores file paths and metadata plus sessions, jobs, detected equipment, statuses, and corrections (no large PDFs inside PostgreSQL).
- The browser never calls AI directly; a background worker runs the pipeline and the UI polls job status. AI runs locally as Python model components; an optional VLM may run as a local model service on localhost.
- Worker/job-queue technology is decided after runtime testing. Prefer a simple local mechanism; Redis/Celery are not required.
- **Pipeline order:** preprocessing/page rendering → equipment detection → OCR/KKS extraction (where feasible) → tag-to-equipment association (where feasible) → confidence check (low/uncertain → Review) → deterministic rules for clear cases → optional contextual AI/VLM only if experiments show context is needed and useful → initial status → results stored → user review/corrections → annotation updated → verified P&ID export.

## 9. Candidate AI Components (no final selection)

- **Detection (Candidate):** RF-DETR-based P&ID symbol detector, YOLO-based, or another P&ID-specific detector. **Check class coverage against the selection criteria before comparing accuracy.**
  - Verified finding (Oct 2026): the Hugging Face RF-DETR P&ID detector (`dimtri009/rfdetr-pid-detector`) covers valves, blinds, reducers, flanges, rupture disk, sight glass, and instruments, but **not pumps, tanks, vessels, heaters, heat exchangers, compressors, or motors**.
  - Compare by: (1) required class coverage, (2) precision/recall, (3) performance on representative P&IDs, (4) runtime, (5) local resource needs, (6) reliability, (7) implementation complexity.
  - If coverage is missing: evaluate another detector, combine suitable detectors if justified, or (optional) limited fine-tuning.
- **OCR/KKS (Candidate, where feasible):** PaddleOCR / suitable PP-OCR model. A KKS parser may be used if company conventions support it, but KKS alone never decides equipment type or VR scope.
- **Tag association (where feasible):** start with geometry (distance, relative position, tag orientation, nearby boxes, leader lines); test VLM/topology methods only if geometry is not accurate enough.
- **Contextual AI (Optional):** a local VLM (e.g., Qwen3-VL) may be evaluated for context-dependent items. The requirement is the capability, not a specific model.
- **Topology (Optional, not a requirement):** verified candidates are Relationformer applied to P&IDs (arXiv:2411.13929) and DTRT (CVPR 2026). PID2Graph is a dataset/benchmark, not a model. **ConstructDrawingAI was removed:** no P&ID method by that name could be verified; do not reintroduce it.

## 10. Evaluation Plan and Metrics

- **Dataset (plan, not fixed):** approximately **40–50 P&IDs initially**, more if suitable data is available; record the approximate number of labeled equipment items. Reference labels come from engineering/domain validation where available. Classmates' corrections are never labels. Company P&IDs stay local; if unavailable for an experiment, public/non-confidential P&IDs may be used, but those results are not presented as company performance.
- **Fair split:** a tuning/baseline part and a separate **held-out subset** for final reported results. Never tune and report on the same drawings.
- **Headline metric:** a *correctly assisted equipment case* is a reference-labeled item whose initial system status is the correct Include or Exclude. Review items and missed detections do not count. **Initial target: at least 60% on the held-out set.** False Include rate, false Exclude rate, and Review rate are calculated over the same items and reported separately, so sending everything to Review cannot meet the target.
- The 60% is a practical starting target (about 60 of 100 decisions handled automatically already removes meaningful repetitive work), not a published benchmark or guaranteed company result.
- "Include/Exclude/Review agreement" is **not** a separate headline metric (removed to avoid overlap).
- Other metrics (thresholds after baseline testing): detection precision/recall, OCR/KKS accuracy, tag-association accuracy. Break results down by equipment type, drawing style/source, and scan quality (bias concern = technical input categories, not people).
- Published benchmark or model-card accuracy is never treated as company accuracy.

## 11. Objectives and Success Criteria

Five measurable objectives (proposal Section 3), matched one-to-one by Success Criteria (Section 13):

1. **Detection and scope classification:** correctly assisted cases (≥60% held-out), false Include rate, false Exclude rate, Review rate, detection precision/recall.
2. **KKS/tag extraction and association, where feasible:** OCR/KKS accuracy and tag-association accuracy; thresholds after baseline. Not required for the minimum prototype.
3. **Uncertainty and human review:** Review rate, false Include rate, false Exclude rate, failed AI processing → controlled error or Review instead of crash. **No status-update tests here.**
4. **Structured results and verified outputs:** 100% predefined status-update tests, 100% predefined annotation-synchronization tests, only verified Include items in the final annotated P&ID.
5. **Reproducible local multi-user web app:** approximately 5–6 simultaneous prototype users, 0 cross-session mix-ups, normal non-AI web/API actions **under 3 seconds under the expected demo load** (tables: "<3 seconds under the expected demo load"; AI processing time measured separately), background AI jobs not blocking normal use, setup reproducible from README plus dependency/configuration files.

- **Minimum success:** one clear/simple scanned P&ID → detect equipment → apply criteria → Include/Exclude/Review (uncertain → Review) → structured output such as CSV. KKS extraction, final annotation, and multi-user operation are not required.
- **Full project success:** all Testing-table targets met, plus the Expected Final Product deliverables listed in the proposal.
- No full automation required. Never use a generic "90% of tests pass" target.

## 12. Testing, Monitoring, and MLOps Decisions

- **Testing:** the master pass/fail table lives in the Testing Strategy. Automated tests (pytest) where practical; mock AI outputs where useful; database tests use session records (not users); approval must be blocked while Review items remain. Multi-user test = supervised classmate session plus a simple load/concurrency script where useful (no heavy load testing).
- **Monitoring (lightweight, local logs):** only values observable during use: response time, AI time per page, job waiting time, active/completed job counts, processing throughput (jobs completed over time), active sessions, failed jobs, API/DB errors, availability during sessions, CPU/GPU/memory, Review rate, low-confidence rate, correction rate, input quality. Label-based metrics are **evaluation-set metrics**, re-measured after each model/prompt/threshold/preprocessing change. Classmates' corrections are workflow signals only.
- **MLOps (lightweight):** Git for code, configuration, and deterministic rules; Git tags for stable versions; prompts versioned if a VLM is used; evaluation sets versioned (`eval_set_v1`, …) with a manifest including the tuning/held-out split; fine-tuning data versioned the same way if ever used; company P&IDs never in Git; models identified by exact checkpoint/revision. README, pinned dependencies, `.env.example`. Docker optional (e.g., database); AI runs natively on macOS because Docker on a Mac normally cannot use the Mac GPU. Updates are tested as candidates with the same evaluation, then dev → test → tagged demo release; keep the previous Git tag, model checkpoint, and configuration for rollback; criteria changes create a new rule version plus regression tests. Important experiments are logged so results trace back to code, model, data, and configuration; MLflow optional, JSON/CSV log acceptable.

## 13. Deployment, Environments, and Cost (confirmed)

- Local prototype on the project owner's **16-inch MacBook Pro (Nov 2024), Apple M4 Max, 36 GB unified memory, macOS Sequoia 15.7.9**. Other devices are browser clients over the local network. **Not publicly deployed; no cloud.**
- About 5–6 classmates use it simultaneously during supervised testing/demo. **The project owner personally provides the demo P&IDs.**
- FastAPI and PostgreSQL (**Proposed**) run locally.
- **Environments:** development, testing, and production/demo (stable tagged version, fixed config), separated on one laptop by separate `.env`/config files, separate PostgreSQL databases, and separate data directories.
- **Scalability/reliability:** background jobs keep AI away from normal actions; safe number of parallel AI jobs decided after runtime testing; extra jobs queue; failures are logged and shown while the app keeps running. A larger deployment would need stronger internal hardware or more workers.
- **Future company use (not implemented):** the same architecture could run on an internal company machine/server.
- **Cost:** existing MacBook, open-source software/models, no paid cloud or external AI API. Main cost: development time plus engineer/domain-expert time for labeling and verification.

## 14. Governance, Privacy, and Responsible AI

- AI is **decision support, not an autonomous decision-maker**. The project owner is responsible for development, configuration, testing, integration, and maintenance; in the real world, department engineers own final engineering decisions.
- **Local-first data policy:** confidential P&IDs and engineering data stay on the host laptop and are never sent to external AI services. Any LLM/VLM processing confidential data must run locally. External/public AI services may only receive public/non-confidential data, and only if experiments ever require it.
- **Privacy:** no personal data is collected; the main concern is confidentiality. Data is stored locally on the MacBook, kept only as long as needed for development, testing, and demonstration, and the owner can delete it. Company drawings are used only under the company's permission and handling requirements. Anonymization: there is no personal data to anonymize (do not justify this with "processing is local"). No authentication is an accepted prototype limitation; access is controlled through the local, supervised setup.
- **Responsible AI:** human oversight over all results; UI shows suggestion vs confirmed status and confidence; bias = performance differences across technical inputs; main misuse risk = over-relying on AI without review (the approval step reduces it). **Safety:** the app does not control plant equipment; a wrong output could mis-mark or omit an item from the proposed VR scope, so human verification is required before final output.

## 15. Scope and Limitations

- **In scope:** the pipeline and review workflow above (KKS where feasible, contextual AI only where useful, multiple files in the final system), model comparison, accuracy/runtime/resource measurement, plus the engineering parts: local multi-user web prototype with anonymous sessions, background jobs, structured local storage, automated tests, logging/monitoring, reproducible setup.
- **Out of scope:** building/modifying the VR application; actual VR-equipment linking; VR company access to internal software/data; user accounts, authentication, role-based permissions; cloud deployment; controlling plant equipment; full company-wide rollout; training from scratch; fully autonomous decisions or AI-created rules; forcing automation on very difficult drawings; processing every company P&ID this semester; topology extraction unless experiments justify it.
- **Limitations:** detector class coverage; scan quality; P&ID styles/symbol conventions; OCR on small/overlapping text; ambiguous KKS association; missed detections; contextual AI errors; dependence on suitable P&IDs and reference labels; no authentication (local supervised access only); one laptop limits parallel AI jobs.

## 16. Proposal Document State and Open Items

- `submitted_file.md`: 13 numbered sections plus a Limitations subsection; Section 1 includes "Project Type: Individual Project".
- **The user deliberately removed the References section.** Do not add references, citation markers, URLs, footnotes, or a bibliography. Candidate technologies may be named without citations.
- **Open items needing the user/company:** company permission to use company P&IDs (including showing them in the classmate demo); who provides reference labels for the evaluation P&IDs; whether the criteria are formally approved; (optional) the tools currently used to view/mark drawings.

## 17. Proposal Writing Voice

Write in the user's simple, natural student English (`my-voice` skill), without jargon or a DevOps/MLOps tone, but with senior-level reasoning: tools only for real needs, no overengineering, realistic for one semester. Do not overclaim; separate confirmed decisions, proposals, pending experiments, and domain-validation items.

## 18. Guiding Principles

Use conventional software where it is sufficient and AI only where it adds practical value. Prefer human Review over unsupported guessing. Keep confidential data local. Test changes before adoption. Demonstrate a complete engineered system, not only AI inference.
