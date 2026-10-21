# Architecture Deliverable: End-to-End Execution Checklist

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System  
**Assignment:** Technical Architecture Deliverable  
**Purpose:** A step-by-step working checklist to complete the architecture assignment with an LLM, from reviewing the proposal to final submission.  
**Status:** Not started. All checkboxes are intentionally unchecked.  
**Primary authority:** `Architecture_Deliverable_Rubric.md`  
**Other project sources:** `project_proposal.md`, `doctor_feedback.md`, `equipment_selection.md`, `Memory.md`

> **Assignment boundary:** This is an **implementation-ready technical architecture**, not the complete final application. The rubric requires **at least two small, reproducible technical validation artifacts with actual observed results**. Do not mark a system feature as implemented merely because it has been designed. Do not present estimated performance as a measurement.

> **Change control:** The proposal is the baseline, not a set of finalized implementation decisions. The professor suggested **Manual Add Equipment** and **manual KKS/tag entry or correction**, which differ from the original minimum scope. Evaluate and explicitly document the new scope and the change in the traceability table. Do not silently treat proposals, candidates, or suggestions as confirmed decisions.

## How to use this checklist with an LLM

1. Work through the phases **in order**. Some later phases will require revisiting earlier decisions.
2. In each phase, ask the LLM to read the listed source files, produce the named artifact, and check the result against that phase's **exit gate**.
3. Replace `[ ]` with `[x]` **only when the artifact exists and has been reviewed**. Use a separate `BLOCKED / decision needed` note for unresolved items. Do not check boxes based on intentions.
4. For each decision, label it **Confirmed / Selected in architecture / Candidate / Optional / Needs domain validation / Assumption / Out of scope**, as appropriate.
5. Maintain one canonical set of names for components, tables, endpoints, model revisions, statuses, and deployment hosts. Reuse those names everywhere.
6. Record evidence paths, real commands, screenshots, logs, measured numbers, and limitations for technical experiments. Keep confidential P&IDs and secrets out of the repository and any external LLM or cloud service.
7. Keep architecture scope realistic for **one student, one semester, one local MacBook**. Do not add cloud infrastructure, Kubernetes, Redis, Celery, VLMs, topology extraction, or model training unless a specific validated need justifies them.

**Suggested LLM handoff message for each phase:**

```text
We are completing the Architecture Deliverable for the project
"AI-Assisted P&ID Equipment Scope Identification and Annotation System".
Use Architecture_Deliverable_Rubric.md as the grading authority, and
project_proposal.md, doctor_feedback.md, equipment_selection.md, and
Memory.md for project context. We are currently on Phase [NUMBER] of
Architecture_End_to_End_Checklist.md.

Please do only this phase. First identify facts confirmed by the sources,
open decisions, and any changes from the proposal. Then produce the exact
artifacts requested in the phase with concrete technical specifications.
Do not invent model results, experiment measurements, equipment policies,
permissions, technologies already selected, or company approvals.
If a decision is necessary, recommend the simplest viable option,
compare alternatives, and label it proposed until we select it.
Finish by listing the evidence created, the checklist items actually
completed, unresolved blockers, and the exact next action.
```

---

## Project baseline: facts to preserve

- **Problem:** Engineers manually examine scanned P&IDs, identify physical equipment and KKS/tags, decide the VR equipment scope, mark included equipment, and verify the result. Direct workplace observation estimates **about 10 minutes per drawing**, across thousands of drawings.
- **Intended output:** A **verified annotated P&ID** with markings for **verified Include equipment only**, plus structured records for all detected or manually added equipment; selected items can be exported as CSV.
- **System status values:** `Include`, `Exclude`, `Review`. All initial statuses remain editable. `Review` must be resolved before approval/export.
- **Core processing:** File/page preprocessing -> equipment detection -> OCR/KKS where feasible -> tag association where feasible -> uncertainty check -> deterministic equipment-selection rules -> context-aware analysis only if justified -> initial status -> human review/correction -> approved export.
- **Engineering policy:** Include meaningful physical process/operational/monitoring/control/protection equipment; exclude secondary maintenance/isolation/minor drains/bypasses and nonphysical control logic; send context-dependent cases to `Review`. Engineering experts must validate the policy before final engineering-quality evaluation; formal approval is **not confirmed**.
- **Users:** Engineers are the intended real-world users. Approximately **5-6 supervised classmates** are semester-prototype test users, **not domain-expert annotators**. No accounts, usernames, passwords, or role-based permissions in this prototype; use **anonymous browser sessions** and prevent cross-session mix-ups.
- **Host:** Local **16-inch MacBook Pro, Apple M4 Max, 36 GB unified memory, macOS Sequoia 15.7.9** as documented in project memory. Clients use browsers on the local network. No public/cloud deployment; confidential company files remain local.
- **Proposed software:** FastAPI, PostgreSQL, local files, background worker, local pretrained AI inference. Exact selection, versions, process interfaces, and queue implementation are not finalized by the proposal.
- **Model risk:** The assessed `dimtri009/rfdetr-pid-detector` candidate does **not** cover pumps, tanks, vessels, heaters, and several other required major classes. Do not select it as the complete detector without resolving this gap.
- **Final-project targets from proposal:** >=60% correctly assisted cases on a held-out, expert-labeled set; 5-6 simultaneous demo sessions; zero cross-session mix-ups; normal non-AI actions <3 seconds under expected load; 100% of predefined status-update and annotation-synchronization tests pass. These are **targets**, not measured achievements, and the 60% is not an architecture-assignment prerequisite.
- **Professor's additional recommendations:** Compare deterministic type rules vs type rules + nearby text vs context-aware interpretation; measure manual vs AI-assisted review effort; include a basic **Manual Add Equipment** correction; provide manual KKS/tag entry/correction if identity is necessary for the downstream VR workflow.
- **Outside scope:** Creating/modifying VR, external VR company access to internal data, cloud deployment, company-wide rollout, training a model from scratch, physical plant control, autonomous engineering approval, and unjustified advanced AI services.

---

## Phase 0 - Set up the architecture work package

**Goal:** Make the files, decisions, and evidence easy to manage across several LLM sessions.

- [ ] 0.1 Read **all five** source files fully, especially the grading table, Section 4 (A-I), and mandatory diagrams in the architecture rubric.
- [ ] 0.2 Confirm which file is the **submitted proposal baseline**, and preserve the existing source documents unchanged.
- [ ] 0.3 Create a dedicated `architecture/` workspace or equivalent folder for this assignment.
- [ ] 0.4 Create an architecture document draft with headings **A-I**, diagram section, validation section, and proposal-to-architecture traceability appendix.
- [ ] 0.5 Create `architecture/decisions/` for ADRs, `architecture/diagrams/`, `architecture/contracts/`, and `architecture/validation/` (names are suggestions, not course requirements).
- [ ] 0.6 Create a `Decision Register` with columns: ID, question, options, selected choice, status, rationale, related ADR, evidence.
- [ ] 0.7 Create an `Open Questions / Assumptions Register` with owner, resolution needed, effect on architecture, and due milestone.
- [ ] 0.8 Create a `Requirements-to-Artifacts` tracker so each rubric item points to its final location.
- [ ] 0.9 Verify the official submission **deadline, permitted format, file naming, diagrams format, and upload instructions** from the course/LMS. These details are **not specified in the provided rubric**.
- [ ] 0.10 Ensure `.gitignore` excludes company drawings, confidential evaluation files, model caches if needed, `.env`, credentials, logs containing drawing details, and local database dumps.

**Artifacts:** Work-package folder, draft report, decision register, assumptions register, rubric tracker.  
**Exit gate:** Every future deliverable has a defined storage location; all unknown course submission details are logged.

---

## Phase 1 - Translate the proposal into architecture requirements (Rubric A, 10 pts)

**Goal:** Specify what the architecture must support, what is excluded, and measurable targets.

### 1.1 Users, business flow, and scope

- [ ] 1.1.1 Describe the observed manual baseline: P&ID inspection -> symbol identification -> KKS reading -> selection -> marking -> verification; note approximately 10 minutes/drawing as observed, not a research benchmark.
- [ ] 1.1.2 Identify intended department engineers, semester test users, project owner/operator, and downstream external VR company **without treating that company as a system user**.
- [ ] 1.1.3 Define the prototype's complete user journey, from upload to final verified export.
- [ ] 1.1.4 Record all confirmed **in-scope** and **out-of-scope** items from the proposal.
- [ ] 1.1.5 Distinguish **minimum prototype**, **full semester target**, and **architecture assignment only**.
- [ ] 1.1.6 Decide whether **Manual Add Equipment** is included in the revised architecture; document the professor's reason and corresponding proposal scope change.
- [ ] 1.1.7 Decide whether **manual KKS/tag entry and correction** are required in the revised architecture; document dependence on VR equipment identity and the professor's feedback.
- [ ] 1.1.8 Identify the minimum information the external VR workflow needs from an approved output; mark any unverified domain requirement as **Needs domain validation**.
- [ ] 1.1.9 Clarify company drawing permission, classroom demo permission, reference-label ownership, and engineering approval status; do not assume approvals exist.

### 1.2 Functional requirements

- [ ] 1.2.1 Assign IDs such as `FR-01` to individual functional requirements with clear acceptance criteria.
- [ ] 1.2.2 Specify supported PDF/image upload types, page counts, file-size constraints, and invalid-input behavior, distinguishing selected limits from limits still to measure.
- [ ] 1.2.3 Specify page rendering, preprocessing, equipment detection, initial status assignment, and structured output.
- [ ] 1.2.4 Specify OCR/KKS extraction and association **where feasible**, including missing/uncertain tag handling.
- [ ] 1.2.5 Specify all four corrections: Include -> Exclude, Exclude -> Include, Review -> Include, Review -> Exclude.
- [ ] 1.2.6 Specify manual bounding-box addition and tag correction if brought into revised scope.
- [ ] 1.2.7 Specify review of **all** items, not only items initially marked `Review`.
- [ ] 1.2.8 Specify the approval rule: unresolved `Review` blocks approval; only final verified `Include` appears in annotated export.
- [ ] 1.2.9 Specify anonymous sessions, drawing/job ownership, background processing, polling, and multi-file handling for the intended full system.
- [ ] 1.2.10 Specify CSV/structured data export, including excluded and reviewed records internally and selected items in user-facing CSV as designed.

### 1.3 Nonfunctional targets, constraints, and assumptions

- [ ] 1.3.1 Assign IDs such as `NFR-01` and specify how each metric will be measured.
- [ ] 1.3.2 Capture **5-6 concurrent supervised browser sessions** and **zero cross-session mix-ups** as proposal targets.
- [ ] 1.3.3 Capture **<3 seconds for normal non-AI actions under expected demo load**; AI processing latency is measured separately.
- [ ] 1.3.4 Specify intended workload assumptions: page counts, typical file sizes, expected jobs/hour, maximum active jobs, and expected queue depth. Label initial estimates until measured.
- [ ] 1.3.5 Specify CPU/GPU/unified-memory limits, maximum acceptable processing time, local disk capacity, and target availability during demo. Mark unmeasured values `TBD` rather than inventing them.
- [ ] 1.3.6 Define data-retention/deletion window, backup expectations, and recovery target appropriate for a supervised laptop prototype. The proposal says keep data only as needed; **no numeric retention period is confirmed**.
- [ ] 1.3.7 Record local-only processing, confidentiality, no third-party AI for company drawings, and the explicit accepted limitation of no user authentication.
- [ ] 1.3.8 Define performance/evaluation objectives: 60% held-out correctly assisted target, detection recall/precision, false Include/Exclude rates, Review rate, OCR and association metrics where feasible.
- [ ] 1.3.9 Create a requirements table: ID, requirement, source, priority, target/acceptance, responsible component, validation approach.
- [ ] 1.3.10 Review requirements for contradictions, speculative features, and scope beyond one semester.

**Artifacts:** Requirements catalogue, NFR table, scope statement, assumptions register updates.  
**Exit gate:** Every planned component and test traces to a real requirement, and open targets are explicitly identified.

---

## Phase 2 - Finalize equipment-selection logic and context strategy

**Goal:** Convert department criteria into an implementable, testable **policy design**, without pretending domain approval is complete.

- [ ] 2.1 Read `equipment_selection.md` and convert every relevant class/function into a **decision table** with columns: detected type, evidence needed, condition, initial status, reason, version.
- [ ] 2.2 Define major process equipment rules, e.g., pump/tank/heater -> usually `Include` when reliably identified.
- [ ] 2.3 Define physical field instruments/transmitters/sensors -> generally `Include`.
- [ ] 2.4 Define main process/actuated/motorized valves -> generally `Include` when their operational role is established.
- [ ] 2.5 Define instrument isolation, minor drain/vent, maintenance bypass, and nonphysical DCS/PLC/control-logic cases -> generally `Exclude`, subject to documented exceptions.
- [ ] 2.6 State clearly that **manual vs motorized alone is not the decision rule**; valve function and process context matter.
- [ ] 2.7 Define context-dependent cases such as relief valves, special drains, bypasses, auxiliary equipment, and emergency-use equipment -> `Review` unless supported evidence resolves them.
- [ ] 2.8 Separate **equipment-selection criteria**, **deterministic implementation rules**, and **marking rules**. Never let a model invent department criteria.
- [ ] 2.9 Define uncertainty triggers: detector confidence, OCR/tag association, poor scan, crowded regions, unrecognized symbols, conflicting evidence, ambiguous piping context.
- [ ] 2.10 Document comparison protocol for: **Approach A** type-only rules; **Approach B** type rules + nearby OCR text; **Approach C** context-aware method (only if justified).
- [ ] 2.11 Define comparison metrics including correct automatic decisions, false Include, false Exclude, Review, correction time, runtime, and engineering effort.
- [ ] 2.12 Keep non-implemented approaches as **evaluated / planned / rejected**, never label them production components without evidence.
- [ ] 2.13 Ask the appropriate domain expert to validate or dispute the rules and required KKS information when access is available; otherwise record the blocker.
- [ ] 2.14 Define a versioned rules file or equivalent testable specification with input fields, precedence, conflict handling, and default `Review` behavior.

**Artifacts:** Equipment policy decision table, context-approach comparison plan, rules specification, policy validation status.  
**Exit gate:** Every selected status has a defendable reason, and ambiguous cases lead to `Review` instead of guessing.

---

## Phase 3 - Choose technologies and record architecture decisions (Rubric A/B/F/G)

**Goal:** Replace tool-name suggestions with selected, justified technologies and alternatives.

- [ ] 3.1 Define an **ADR template**: ID/title, context/problem, decision/status/date, selected option + version, alternatives, reasons, trade-offs, consequences, validation evidence, revision trigger.
- [ ] 3.2 Decide the frontend technology (e.g., a minimal browser UI or a selected framework). Specify exact version, role, and why complexity is justified.
- [ ] 3.3 Decide the backend framework (proposal: FastAPI) vs at least one realistic alternative; record ADR.
- [ ] 3.4 Decide the database (proposal: PostgreSQL) vs alternatives such as SQLite; record concurrency, transactions, setup trade-offs.
- [ ] 3.5 Choose the background-worker/queue design **after checking the processing spike**. Define whether it is a local worker process, database-backed queue, or other approach. Do not add broker infrastructure automatically.
- [ ] 3.6 Choose local file storage layout for raw/processed/exports and corresponding database metadata strategy.
- [ ] 3.7 Choose P&ID page renderer and annotation libraries and versions, and explain their exact functions.
- [ ] 3.8 Choose Python runtime/dependency locking and environment isolation method; confirm supported macOS/Apple Silicon versions.
- [ ] 3.9 Choose model serving mechanism: direct in-process/native Python inference vs separate local model process/service, based on test evidence.
- [ ] 3.10 Decide whether optional Docker is used for the database or services, and document that Apple GPU model inference will run **natively on macOS**, unless a verified alternative works.
- [ ] 3.11 Decide session ID and session-isolation design for anonymous users. Explain why session access does not imply engineering authorization or identity.
- [ ] 3.12 Decide where configs, secrets, structured logs, experiment results, and selected checkpoints are stored.
- [ ] 3.13 Create an ADR for **no cloud/public deployment and no auth/RBAC**, documenting confidentiality controls and the accepted local-supervised risk.
- [ ] 3.14 Create an ADR for **AI strategy**: pretrained detectors + deterministic policy + human review, with optional context AI only behind an evidence gate.
- [ ] 3.15 Complete a technology-decision table: component, chosen product/library, pinned version, alternatives, rationale, runtime location, risk, evidence.
- [ ] 3.16 Check each choice against single-laptop memory, storage, time, cost, macOS support, and reproducibility.

**Artifacts:** ADR collection, final/pending technology stack matrix, decisions register.  
**Exit gate:** No important software service is named without a role, justified selection, deployment location, and known version or explicit pending experiment.

---

## Phase 4 - Technical validation artifact #1: equipment-detector feasibility (Rubric I + D)

**Goal:** Produce **real measured evidence** for AI feasibility and detector class coverage, not a fabricated benchmark.

- [ ] 4.1 Write the experiment question: *Can a locally runnable pretrained detector identify the equipment categories required by the VR selection policy on representative scanned P&IDs?*
- [ ] 4.2 Define a small authorized test set. Record source, drawing/page count, scan style/quality, and any permission or public-data limitation.
- [ ] 4.3 Make a **required-class matrix** from `equipment_selection.md`, including pumps, tanks/vessels, heaters, instruments, operational valves, and relevant excluded items.
- [ ] 4.4 Record the candidate detector's **exact checkpoint/model revision**, class list, runtime, weights source, license/use restriction if relevant, and dependencies.
- [ ] 4.5 Check required-class coverage **before** trusting headline model-card accuracy. Explicitly report RF-DETR candidate gaps.
- [ ] 4.6 Determine whether one alternative detector, a justified combination, or optional limited fine-tuning is required. Do not claim a missing class is detected if the checkpoint has no class label for it.
- [ ] 4.7 Document clean setup commands, versions, Python environment, model download/loading procedure, and input files used.
- [ ] 4.8 Run the model **locally** on permitted drawings; capture a small set of detection overlays or structured outputs.
- [ ] 4.9 Record actual detected types, confidence, bounding boxes, missing classes, false detections, and failure examples. Do not infer ground-truth accuracy without labels.
- [ ] 4.10 Measure wall-clock model-load time, page inference time, peak memory and CPU/GPU use where measurable; state measurement tool and device.
- [ ] 4.11 When reference labels exist, calculate per-class precision/recall and overall detection measures on the tested set. Otherwise describe observed examples without invented percentages.
- [ ] 4.12 Test at least one meaningful edge case if data is available: low-resolution, rotated, small symbol, or crowded region.
- [ ] 4.13 Compare viable candidates against coverage, quality, latency, memory, reliability, and implementation effort.
- [ ] 4.14 Write the **limitations**: sample size, class coverage, domain mismatch, label availability, company/public drawing distinction.
- [ ] 4.15 State the design implication: selected detector/pipeline, need for multi-model approach, or unresolved constraint and mitigation. Update the AI ADR accordingly.
- [ ] 4.16 Save reproducible code/commands, observed output, sanitized overlays/logs, environment info, and the experiment report.

**Artifacts:** `validation/01_detector_feasibility.md`, code/commands, model/class matrix, measured evidence.  
**Exit gate:** Another engineer is able to rerun the spike; the report separates **facts measured**, **estimates**, and **still unverified** claims.

---

## Phase 5 - Technical validation artifact #2: backend-to-storage/worker integration (Rubric I + C/E)

**Goal:** Prove at least one meaningful software integration path without building the whole application.

- [ ] 5.1 Write the experiment question: *Can the selected local backend, database, and worker mechanism create, persist, process, and retrieve a session-scoped job?*
- [ ] 5.2 Choose the **smallest runnable spike** that tests the risk: FastAPI -> database CRUD, plus worker/job state passing if implemented.
- [ ] 5.3 Record host, OS/runtime, DB version, dependency versions, environment configuration, ports, and startup prerequisites.
- [ ] 5.4 Write a minimal schema for sessions, uploads/drawings, jobs, and a sample equipment result or status.
- [ ] 5.5 Create documented setup commands and a sanitized sample file/request; avoid any confidential drawing in a published test artifact.
- [ ] 5.6 Send a real API request to create an upload/job and record the actual HTTP status/body.
- [ ] 5.7 Query the database to prove the file/job belongs to the proper anonymous session and the expected fields persist.
- [ ] 5.8 Execute one simple background task or equivalent message-passing step; observe queued -> running -> succeeded, where selected design supports those states.
- [ ] 5.9 Exercise a controlled error such as invalid file, database unavailability, worker error, or invalid job ID; record the observed response.
- [ ] 5.10 If feasible, issue requests under two independent sessions to test absence of cross-session data access; document actual behavior without claiming full load validation.
- [ ] 5.11 Measure and record observed request latency/job runtime for the spike, with test conditions. Do not generalize beyond sample size.
- [ ] 5.12 Capture commands, minimal code, test data description, logs or screenshots, database observation, and cleanup procedure.
- [ ] 5.13 Write limitations: no full AI model, limited workload, only two sessions, mocked data if used, no production-security claim.
- [ ] 5.14 State architecture impact: feasibility of chosen backend/database/queue, transaction needs, interface changes, or risks to resolve.

**Artifacts:** `validation/02_api_database_worker.md`, runnable minimal spike, real outputs and results.  
**Exit gate:** Both rubric-mandated validation reports now have question, setup, commands/code, **observations**, limitations, and design implication. One is not merely a second written proposal.

---

## Phase 6 - Specify system context, components, and responsibilities (Rubric B, 15 pts)

**Goal:** Turn the high-level proposal into a complete, concrete software structure.

- [ ] 6.1 Define the **system boundary** around the local host and its controlled browser access; identify external humans and downstream file recipient.
- [ ] 6.2 Identify the frontend, API/backend, session/job management, processing worker, PDF renderer/preprocessor, detector, OCR/tag association, rule engine, optional context analyzer, review/annotation/export logic, database, file store, and logging.
- [ ] 6.3 Mark which modules are **logical modules in one process** vs independent runtime services. Avoid unnecessary microservices.
- [ ] 6.4 Write a **component specification table**, one row per actual component: exact technology/version; responsibility; runtime host/process; interfaces; input; output; dependency; normal operation; failure behavior.
- [ ] 6.5 Assign ownership of each job state transition, data write, annotation update, and export operation to exactly one component.
- [ ] 6.6 Show browser <-> API, API <-> database, API <-> files, API <-> worker/queue, worker <-> models, worker <-> results store with **real protocols/mechanisms**.
- [ ] 6.7 Identify synchronous interactions (e.g., CRUD/status change) and asynchronous processing (AI/PDF jobs) with reasons.
- [ ] 6.8 Show where logs/metrics are emitted and stored; avoid an unexplained floating `Monitoring` box.
- [ ] 6.9 Mark relevant trust boundaries: browser/local network, API/session authorization checks, trusted processing code, local confidential file store, optional external dependencies only for permitted/public data.
- [ ] 6.10 Show the **external VR company only as recipient of the final verified annotated file** in real-world context, never a caller of internal APIs.
- [ ] 6.11 Verify no component is named generically `AI Engine`, `Cloud`, `Database`, or `Worker` without a concrete role and technology.
- [ ] 6.12 Review consistency between components, deployment, API list, data model, and AI pipeline.

**Artifacts:** System context description, component inventory/specification, boundary map.  
**Exit gate:** Every box in the component diagram has a corresponding specification row; no unnamed interfaces or undefined responsibility.

---

## Phase 7 - Design the precise review workflow and states

**Goal:** Specify the behavior another engineer needs to implement, including corrections and failure cases.

- [ ] 7.1 Define drawing lifecycle states, e.g., uploaded, processing, ready_for_review, verified, export_failed; select names as an architecture decision.
- [ ] 7.2 Define job states and transitions, including queued, running, succeeded, failed, and any retry/cancel behavior actually supported.
- [ ] 7.3 Define whether `Review` belongs to an **equipment item** and `verified` belongs to a **drawing**; do not conflate statuses.
- [ ] 7.4 Specify how initial system status stays distinct from the final user-confirmed status and who modified the record (anonymous session ID, not verified human identity).
- [ ] 7.5 Specify every supported status transition and whether a previous status/decision reason is retained.
- [ ] 7.6 Specify **Manual Add Equipment**, including coordinates, page, equipment type, status, tag field, authoring source, and annotation behavior, if included in revised scope.
- [ ] 7.7 Specify manual KKS/tag correction, invalid tag handling, confidence/association provenance, and preserving original OCR suggestion, if included.
- [ ] 7.8 Specify how annotations update after Include -> Exclude, Exclude -> Include, manual addition, tag correction, and deletion/correction of an added item.
- [ ] 7.9 Specify what the UI shows for `Review`, missed detections, low-confidence predictions, and uncertain tag matching.
- [ ] 7.10 Specify the approval invariant: **any unresolved Review -> approval denied**. Approval also requires user visual verification for missed items.
- [ ] 7.11 Specify the export invariant: **only final verified Include items are marked on the P&ID**; `Review` never enters verified output.
- [ ] 7.12 Define failure behavior for upload rejection, PDF render failure, detector/OCR failure, job timeout, DB write failure, corrupted annotation, and interrupted export.
- [ ] 7.13 Define duplicate-submit, repeated approval, stale UI update, and simultaneous-edit policies.
- [ ] 7.14 Specify how the same results are exported as structured data/CSV without losing equipment identity and corrections.

**Artifacts:** Workflow/state specification, review/edit rules, failure/edge-case table.  
**Exit gate:** Success and failure paths are explicit; a developer does not need to invent item or job state behavior.

---

## Phase 8 - Define all interfaces, protocols, and data contracts (Rubric C, 15 pts)

**Goal:** Make every integration implementable from explicit caller/consumer contracts.

- [ ] 8.1 Choose API protocol and versioning convention (e.g., versioned JSON REST); state why it fits the laptop/local-web architecture.
- [ ] 8.2 Draft the endpoint inventory (final names/paths selected by the architecture): create session, upload drawing, create/start job, read job status, list/get results, update equipment status, add equipment, edit KKS/tag, approve drawing, export PDF/CSV, health check.
- [ ] 8.3 Remove or mark endpoints for features excluded from the revised scope. Avoid publishing contracts for speculative features as required implementation.
- [ ] 8.4 For **each major endpoint**, document method, path, caller, server module, purpose, request content type, request schema, response schema, HTTP codes, authentication/session behavior, timeout, retry, idempotency, error cases, and contract version.
- [ ] 8.5 Provide realistic **request and response JSON examples** for upload/job, equipment result, status update, manual add, tag correction, and approval/export where relevant.
- [ ] 8.6 Define the canonical **equipment record schema**: item ID, drawing/page ID, type, bbox and coordinate system, detector/source, confidence, initial status, final status, reason, KKS/tag, OCR/association confidence, timestamps, rule/model versions.
- [ ] 8.7 Define image/page geometry contracts: original page dimensions, rendered resolution, cropping/tiling, normalized or pixel coordinates, bbox order, rotation mapping back to PDF.
- [ ] 8.8 Define the **worker job payload/result** with identifiers, paths/URIs, model/rule revisions, timeout, retry policy, status, structured error, and expected output schema.
- [ ] 8.9 Define AI module function calls or local-service contracts separately from public HTTP APIs.
- [ ] 8.10 Define typed validation for uploads, status values, box coordinates, KKS/tag text, and AI confidence ranges.
- [ ] 8.11 Define session isolation on **every read, edit, approval, and export**: object IDs alone must not grant access across sessions.
- [ ] 8.12 Document how anonymous session tokens/IDs are created, conveyed, expired, and protected against guessing or accidental disclosure; explicitly state **no user login**.
- [ ] 8.13 Specify conflict handling for two requests changing the same item: optimistic version/check, serialization, or clearly justified chosen policy.
- [ ] 8.14 Specify accepted duplicate/retry semantics for upload/create-job, item correction, approval, and export.
- [ ] 8.15 Set measured or defensible timeouts for synchronous endpoints vs queued AI work; distinguish estimates from values obtained in spikes.
- [ ] 8.16 Define standard error schema (error code/message/request ID, validation details without leaking confidential paths or internal traces).
- [ ] 8.17 Define response/HTTP behavior for invalid file, session mismatch, nonexistent job, unresolved Review, worker failure, DB failure, and export failure.
- [ ] 8.18 Show at least one end-to-end **sequence diagram with a failure branch**, e.g., upload -> persist -> enqueue -> worker -> model -> store -> poll -> review -> approve -> export; include invalid upload or failed AI.
- [ ] 8.19 Cross-check that each arrow on the component/sequence diagrams has a matching contract or specified direct function interface.
- [ ] 8.20 Confirm API examples are internally consistent with data table keys and status values.

**Artifacts:** Endpoint/interface matrix, API example contracts, internal AI/job schemas, failure-inclusive sequence diagram.  
**Exit gate:** A developer knows what to send, what to expect, which failures occur, and how session access is enforced.

---

## Phase 9 - Specify the AI/ML architecture (Rubric D, 15 pts)

**Goal:** Describe the real selected model(s), input/output semantics, pipeline, uncertainty, resources, and fallback.

- [ ] 9.1 Select detector only after reviewing Experiment #1; record checkpoint/revision, framework/runtime, class list, input sizes, platform support, and model-loading strategy.
- [ ] 9.2 Explicitly map **required equipment classes -> selected detector coverage**. Document unresolved gaps and handling of missed classes.
- [ ] 9.3 Specify source PDF rasterization, DPI, rotation correction, image normalization, tiling/crops/overlap, and coordinate transform back to drawing pages.
- [ ] 9.4 Specify detection thresholds, class mapping, non-maximum suppression/deduplication or other postprocessing chosen for the actual model.
- [ ] 9.5 Define structured detection output (class label, box, score, page reference, version) and invalid-box/output checks.
- [ ] 9.6 Decide whether OCR/KKS automation is in current architecture, planned conditional, or postponed; avoid implying it is guaranteed by the proposal.
- [ ] 9.7 If OCR is in scope, select the actual OCR checkpoint/library/version, input regions, preprocessing, output schema, confidence threshold, and text cleanup.
- [ ] 9.8 If tag association is in scope, specify geometric matching, maximum distance, relative position, conflict resolution, duplicate tags, and ambiguous/unmatched outcomes.
- [ ] 9.9 Specify how deterministic rules receive type, nearby text, tag, confidence, and context information; include precedence and default `Review`.
- [ ] 9.10 Define quantitative and qualitative criteria to compare A) type rules, B) type + nearby text, C) context-aware analysis.
- [ ] 9.11 Add optional local VLM/topology **only if evidence justifies it**; otherwise explicitly record `not selected`, its cost/complexity, and how ambiguous items reach human Review.
- [ ] 9.12 If a VLM is selected, specify exact checkpoint/revision, local runtime, image crop/context, prompt template/version, context/token limits, expected JSON fields, evidence references, output validation, and hallucination/prompt-injection controls.
- [ ] 9.13 Explain why RAG, embeddings, vector stores, fine-tuning, and topology extraction are **not applicable/not selected** unless this architecture actually relies on them.
- [ ] 9.14 Define AI fail-safe behavior: missing class -> not silently Included; uncertainty -> Review; invalid model output -> controlled failure or Review; never invent KKS or equipment.
- [ ] 9.15 Define manual recovery when equipment is missed or tag extraction fails, if manual add/tag correction are in revised scope.
- [ ] 9.16 Specify per-page execution pipeline with inputs, outputs, versions, and error boundaries for each stage.
- [ ] 9.17 Specify model memory/CPU/GPU expectations, inference concurrency, queueing, page limits, and known performance bottlenecks on the M4 Max.
- [ ] 9.18 Clearly distinguish observed processing times/resource usage from estimates and remaining `TBD` constraints.
- [ ] 9.19 Specify how models/rules/thresholds are versioned and recorded with each processing job.
- [ ] 9.20 Include an **AI execution diagram** with explicit preprocessing -> detector -> OCR/association (if used) -> confidence/rules/context -> validated output -> review/fallback.
- [ ] 9.21 Explain the human-in-the-loop safety rationale and how verified output differs from raw AI suggestions.

**Artifacts:** AI model selection record, class coverage matrix, pipeline contracts/diagram, context comparison specification, fallback policy.  
**Exit gate:** The AI design is specific enough to run, evaluate, and debug, without promising unsupported classes or invented model performance.

---

## Phase 10 - Specify data and persistence architecture (Rubric E, 10 pts)

**Goal:** Ensure every uploaded drawing, equipment decision, revision, and exported artifact has a reliable data home.

- [ ] 10.1 Create the data inventory: uploads, rasterized pages/crops, detections, OCR candidates, tag associations, rule decisions, user corrections, annotated preview, verified export, evaluation manifests, model metadata, logs.
- [ ] 10.2 Classify each artifact as **raw, processed, training (if applicable), evaluation, or output**; separate directories/namespaces as appropriate.
- [ ] 10.3 Define a logical entity/ER diagram with tables appropriate to chosen scope: sessions, drawings/files, pages, processing jobs, equipment, corrections/status history, tag data, exports, and configuration/model revision references as needed.
- [ ] 10.4 Specify fields/types/nullability, primary and foreign keys, relationships, unique constraints, and indexes for frequent session/job/drawing/equipment queries.
- [ ] 10.5 Ensure all session-owned drawings/jobs/results/exports are associated with the correct session and the API verifies this association.
- [ ] 10.6 Define normalized schema for each equipment item, including initial/final status, confidence, rule/AI version, manual creation source, optional KKS, bbox and page.
- [ ] 10.7 Preserve the original AI/OCR suggestion and subsequent user correction without overwriting the audit history needed by the prototype.
- [ ] 10.8 Store large PDF/image files in **local file storage**, not as large PostgreSQL blobs, unless a change is explicitly justified.
- [ ] 10.9 Define directory structure, safe generated filenames, relative/absolute path strategy, file hashes if selected, and path traversal prevention.
- [ ] 10.10 Define atomicity/transaction boundaries for upload + DB record, status change + correction history, approval + export metadata, and worker finalization.
- [ ] 10.11 Explain DB/file consistency if a save succeeds in one location but fails in the other, including cleanup/reconciliation.
- [ ] 10.12 Define schema migrations, schema versions, backup/restore method, and recovery checks.
- [ ] 10.13 Document retention/deletion rules for uploaded PDFs, processed files, caches, evaluation assets, corrections, and exports; choose concrete periods only after deciding them.
- [ ] 10.14 Define how confidential source drawings remain local, who has access during supervised demo, and how data is removed at the end of approved use.
- [ ] 10.15 Draw a **data-flow diagram** showing file transformations, DB metadata, user edits, approval, export, and sensitive-data boundaries.
- [ ] 10.16 Confirm API/AI JSON schemas align exactly with database types, identifiers, coordinate system, and state transitions.

**Artifacts:** ER diagram, DFD, schema dictionary, storage layout, transaction/retention policies.  
**Exit gate:** Every stored field and produced file has an owner, schema/path, lifespan, consistency rule, and access path.

---

## Phase 11 - Specify exact local deployment and infrastructure (Rubric F, 10 pts)

**Goal:** Document a clean-checkout deployment another engineer could reproduce on the selected host.

- [ ] 11.1 Confirm actual host specifications, macOS version at validation time, Apple Silicon architecture, installed disk capacity, and available resources; do not assume the memory-file OS version is unchanged.
- [ ] 11.2 List **every process/service** deployed on the laptop: frontend host, API process, PostgreSQL, worker, local model runtime (if separate), file store, local logs.
- [ ] 11.3 Record precise software/runtime versions and the method used to install each dependency.
- [ ] 11.4 Draw host/process/container placement showing local clients, Wi-Fi/LAN, host interfaces, internal calls, database and file paths.
- [ ] 11.5 Define ports and binding addresses, including LAN-exposed web port, loopback-only database/model ports, and firewall/local-access assumptions.
- [ ] 11.6 Explain protocol on every deployment connection, including HTTP/HTTPS decision for supervised LAN, SQL connection, IPC/queue if used, and disk file access.
- [ ] 11.7 Document whether any service uses Docker; if so, exact image/tag, bind mounts/volumes, environment values, and health checks.
- [ ] 11.8 Keep AI inference native on macOS for Apple GPU access unless verified another configuration works; document CPU fallback if selected.
- [ ] 11.9 Define environment separation for **dev / test / stable demo** via separate configs, databases, and data folders on the same host.
- [ ] 11.10 List required `.env` names, non-secret default examples, secret-handling policy, and per-environment overrides. No real secrets in docs.
- [ ] 11.11 Define clean-checkout instructions: clone -> dependencies -> DB init/migrate -> prepare model weights -> configure storage -> start DB -> start worker -> start backend/frontend -> health checks -> sample request.
- [ ] 11.12 Document startup order, shutdown order, readiness/liveness/health checks, and how failures appear in logs or API status.
- [ ] 11.13 Define persistent data directories/volumes, disk-space checks, export permissions, and local backups.
- [ ] 11.14 Define baseline capacity/concurrency: web sessions, expected queue rate, maximum worker jobs, memory budget, and behavior when overloaded. Explain which values depend on further load measurements.
- [ ] 11.15 Document cost model: existing machine, open-source tools, no cloud/API fees, plus development and engineering validation effort.
- [ ] 11.16 Draw the **deployment diagram** with OS, host, processes/containers, CPU/GPU, RAM, network, actual selected ports and file/DB storage.

**Artifacts:** Deployment specification, setup/startup guide, environment/config matrix, deployment diagram.  
**Exit gate:** Someone reading the report knows exactly where components run and how to start, verify, stop, and restore the system.

---

## Phase 12 - Reliability, scalability, security, and observability (Rubric H, 5 pts)

**Goal:** Specify realistic protections and useful operational signals, not generic security/monitoring statements.

### 12.1 Reliability and scaling

- [ ] 12.1.1 Define expected workload and resource bottlenecks: PDF page rendering, model memory, OCR, disk writes, DB connections, and concurrent uploads.
- [ ] 12.1.2 Set selected AI worker concurrency, bounded queue capacity, saturation behavior, and job scheduling policy; support initial settings with resource measurements or mark as provisional.
- [ ] 12.1.3 Define timeouts and retry/backoff per step; identify operations that **must not** be retried blindly (status changes, approval, duplicate exports).
- [ ] 12.1.4 Define behavior on worker crash, model-load failure, corrupted drawing, DB down, disk full, and laptop restart; decide how stuck jobs are detected and recovered.
- [ ] 12.1.5 Define state/DB consistency and idempotency across worker re-execution, repeated API submissions, and export creation.
- [ ] 12.1.6 Define backup/restore procedure and a modest recovery objective suited to a single supervised demo laptop.

### 12.2 Security and responsible AI

- [ ] 12.2.1 Draw explicit trust boundaries: network/browser vs API, AI outputs vs trusted application rules, local sensitive file storage, and downstream verified-file delivery.
- [ ] 12.2.2 Document **no authentication or RBAC in the semester prototype** as a deliberate limitation; do not falsely call anonymous sessions authenticated users.
- [ ] 12.2.3 Document session-token privacy and per-session authorization checks protecting files, jobs, results, approval, and exports.
- [ ] 12.2.4 Specify file MIME/content checks, file size/page caps, malformed-PDF handling, safe path use, and antivirus/sandbox claims only if actually selected.
- [ ] 12.2.5 Define how secrets and DB credentials stay out of repository/logs; limit network-bound ports and file permissions.
- [ ] 12.2.6 Ensure confidential P&IDs, crops, OCR text, and model prompts are **not sent to external AI APIs**.
- [ ] 12.2.7 Validate model/OCR/VLM output as **untrusted structured data**. If a VLM is used, address prompt injection embedded in drawings and invented equipment/KKS/connectivity.
- [ ] 12.2.8 Preserve human verification as an approval requirement; prototype approval is **not formal engineering approval**.

### 12.3 Observability and incident response

- [ ] 12.3.1 Define local structured logs for request IDs, job IDs, session-safe identifiers, stage timing, errors, model/rule versions, and corrections without leaking confidential content.
- [ ] 12.3.2 Define runtime metrics: API latency, AI/page latency, queue wait, queued/active/completed/failed jobs, throughput, CPU/GPU/memory, disk usage, and session count.
- [ ] 12.3.3 Define AI operational signals: `Review` rate, low-confidence rate, corrections, scan-quality issues, count by equipment class/status.
- [ ] 12.3.4 Distinguish **production/demo operational signals** from **ground-truth evaluation metrics** requiring expert-labeled data; classmates are not a source of true labels.
- [ ] 12.3.5 For every important metric define **measurement location/tool, unit, sampling, warning threshold or trigger, and concrete response**. `TBD after baseline` is permitted only where justified.
- [ ] 12.3.6 Describe how operators inspect logs, identify failed jobs, free storage, recover DB/files, and rollback a faulty model/configuration.

**Artifacts:** Failure/recovery matrix, trust-boundary/security design, monitoring table, backup plan.  
**Exit gate:** Each critical failure has a designed response and each operational target has an observable signal/action.

---

## Phase 13 - DevOps, MLOps, and lifecycle architecture (Rubric G, 10 pts)

**Goal:** Design reproducible releases and safe AI changes, using lightweight local tools.

- [ ] 13.1 Define repository organization for backend, frontend, rules, models/config manifests, tests, diagrams, experiments, and docs.
- [ ] 13.2 Define Git branch/tag strategy and stable demo release naming. Preserve the previous release for rollback.
- [ ] 13.3 Pin Python/frontend/library versions and model revisions; specify dependency lock and environment setup.
- [ ] 13.4 Define automated checks to run locally or via a chosen CI tool (unit, contract, DB integration, state/annotation regression, security checks appropriate to project).
- [ ] 13.5 Define build or reproducible-install artifacts and how each release records Git commit, dependency lock, and database schema version.
- [ ] 13.6 Define separate development, test, and stable-demo configurations and approval before promoting changes.
- [ ] 13.7 Define model checkpoint naming, verified source/revision, storage, cache policy, and loading configuration.
- [ ] 13.8 Version preprocessing parameters, detection/OCR thresholds, class mappings, equipment-selection rule version, and VLM prompts **only if applicable**.
- [ ] 13.9 Define evaluation dataset manifest with source permission, file ID, label version, drawing/style, and **tuning vs held-out split**.
- [ ] 13.10 Ensure company P&IDs and confidential ground-truth labels are not committed to Git or sent externally.
- [ ] 13.11 Define experiment tracking fields: timestamp, Git commit, model revision, dataset version/split, config/prompt/rule version, metrics, latency/resources, failure notes, conclusion.
- [ ] 13.12 Choose simple CSV/JSON experiment logs or an explicitly justified MLflow installation; no extra service by default.
- [ ] 13.13 Define **DevOps release gates** for code/API/schema compatibility, migrations, regression tests, startup health, and rollback readiness.
- [ ] 13.14 Define **MLOps release gates** for detector class coverage, held-out evaluation, false Include/Exclude trade-offs, Review rate, OCR accuracy where feasible, latency/memory, and failure fallback.
- [ ] 13.15 State that changes to models, prompts, thresholds, preprocessing, or rule policy require re-evaluation before promotion.
- [ ] 13.16 Define software rollback vs AI/config rollback separately, including DB migration/compatibility considerations.
- [ ] 13.17 Describe lifecycle when data/style drift signals worsen: inspect inputs -> reproduce -> evaluate candidate -> compare -> approve/reject -> tag release.
- [ ] 13.18 Draw the **DevOps/MLOps lifecycle diagram** from source change through test, AI evaluation, release, monitoring, and rollback.

**Artifacts:** DevOps/MLOps pipeline description, version/experiment strategy, release/rollback gates, lifecycle diagram.  
**Exit gate:** A change to either code or AI behavior is reproducible, testable, attributable, and reversible.

---

## Phase 14 - Complete test/evaluation specifications and acceptance gates

**Goal:** Show how design requirements are verified now and later; do not mistake a test plan for passed implementation tests.

- [ ] 14.1 Create a **test traceability matrix** mapping `FR`/`NFR`/risk IDs -> test type -> input -> expected result -> pass/fail condition -> evidence stage.
- [ ] 14.2 Specify unit tests for file validation, status rules, confidence handling, bbox normalization, OCR/tag matching if used, and annotation decisions.
- [ ] 14.3 Specify API contract tests for schemas, HTTP errors, timeouts, session mismatch, and idempotent/repeated operations.
- [ ] 14.4 Specify DB integration tests for session/drawing/job ownership, foreign keys, status history, and transaction failure.
- [ ] 14.5 Specify worker integration tests with **mock AI outputs**, including successful job, invalid output, timeout, queued work, and worker failure.
- [ ] 14.6 Specify workflow tests for all four status changes, manual add/tag correction if selected, and preview-to-storage synchronization.
- [ ] 14.7 Specify approval test: any unresolved `Review` blocks approval; verified export contains only final Include marks.
- [ ] 14.8 Specify upload-to-export end-to-end test for at least a sample drawing; distinguish future full-system test from architecture spike actually run.
- [ ] 14.9 Specify supervised **5-6 session** concurrency/load test, including file/job/result isolation and non-AI response time <3 seconds.
- [ ] 14.10 Specify CPU/GPU/memory, AI/page latency, queue depth, and worker-concurrency performance tests under MacBook conditions.
- [ ] 14.11 Specify engineer-labeled AI evaluation plan (initially ~40-50 P&IDs proposed if available) and record actual count, labels, selection process, and permissions.
- [ ] 14.12 Define **held-out evaluation split** and ensure thresholds are not tuned on the same drawings used to report final quality.
- [ ] 14.13 Define correctly assisted cases precisely: labeled equipment with a correct **initial Include/Exclude** status; `Review` items and missed detections do **not** count.
- [ ] 14.14 Include separate false Include, false Exclude, Review, detection precision/recall, and OCR/tag association measures where supported.
- [ ] 14.15 Include breakdown by equipment class, drawing style/source, and scan quality, not demographic categories.
- [ ] 14.16 Design comparison A/B/C (type-only, nearby text, context-aware) with the same examples/labels and a fair runtime/accuracy comparison.
- [ ] 14.17 Design manual-only vs AI-assisted review comparison on same/comparable drawings: **total completion time, correction time, missed equipment, false exclusions, output quality**.
- [ ] 14.18 Define reference-label owners. **Classmates' corrections are not engineering ground truth**.
- [ ] 14.19 Specify response to failure: unexpected output/low confidence -> `Review` or controlled error, never app-wide crash.
- [ ] 14.20 Mark each item as **Planned / Executed / Passed / Failed / Blocked** and attach only real evidence to executed tests.
- [ ] 14.21 Cross-check measurable test targets against Proposal Sections 3, 8, 10, and 13 without changing definitions silently.

**Artifacts:** Test strategy and traceability, AI evaluation protocol, manual-vs-assisted study protocol, acceptance gate table.  
**Exit gate:** Tests cover requirements and failure paths; expected future results are clearly separated from observed validation evidence.

---

## Phase 15 - Produce and cross-check the 7 required diagram perspectives

**Goal:** Deliver all views explicitly required by the rubric. Diagrams may be combined only if **all perspectives remain readable and complete**.

### D1. System context
- [ ] D1.1 Show engineers/prototype browser users, owner/operator, internal application boundary, and external VR company receiving **only verified files**.
- [ ] D1.2 Label user actions, file inputs, approved outputs, and all boundary crossings.
- [ ] D1.3 Confirm no external VR-company API/account/access is invented.

### D2. Component/container architecture
- [ ] D2.1 Show frontend, selected API/modules, background worker, selected AI runtime(s), DB, file storage, annotation/export, observability.
- [ ] D2.2 Name exact technologies and processes, and label every connection with REST/HTTP, SQL, function call, queue, or file I/O as selected.
- [ ] D2.3 Verify component responsibilities match the component table.

### D3. Sequence diagram
- [ ] D3.1 Show primary upload -> queued job -> processing -> polling -> review/correction -> approval -> export flow.
- [ ] D3.2 Include a realistic failure branch, such as corrupted PDF, model failure, session mismatch, or unresolved Review.
- [ ] D3.3 Make message names, request IDs, endpoints, and state transitions match the API contracts.

### D4. Data architecture
- [ ] D4.1 Show raw PDF, rendered pages/crops, AI/OCR results, database entities, corrections, evaluation data, and verified output files.
- [ ] D4.2 Include a logical ER/data schema view with keys and relationships; provide DFD and ER as separate diagrams if needed for clarity.
- [ ] D4.3 Show confidentiality boundaries, storage/retention, and data versioning or refer to linked tables.

### D5. AI execution
- [ ] D5.1 Show actual selected model(s), preprocess/postprocess, type/context rules, confidence checks, output schema validation, fallback to Review.
- [ ] D5.2 Show OCR/tag association and VLM only as selected, conditional, or explicitly optional, not as fabricated active components.
- [ ] D5.3 Trace bounding boxes/page coordinates and equipment/KKS identity through the pipeline.

### D6. Deployment
- [ ] D6.1 Show local Mac host with actual OS/CPU/GPU/RAM, process/container placement, storage/database, local browser clients and network.
- [ ] D6.2 Label selected ports, binding surfaces, file mounts, protocols, and any startup dependencies.
- [ ] D6.3 Do not imply public cloud deployment or Apple GPU passthrough to an unverified container setup.

### D7. DevOps/MLOps lifecycle
- [ ] D7.1 Show source/model/rule/config change, versioning, build/dependency lock, automated tests, evaluation, approval, demo release, monitoring, and rollback.
- [ ] D7.2 Distinguish code release gates from model/AI behavior evaluation gates.
- [ ] D7.3 Show how changes can be compared and reversed to stable Git/model/config versions.

### Diagram quality control
- [ ] 15.1 Use Mermaid, draw.io, PlantUML, or Lucidchart consistently and retain editable source files where possible.
- [ ] 15.2 Give every figure a number, title, legend where needed, and explanatory paragraph.
- [ ] 15.3 Inspect all diagrams at report/PDF reading size and ensure text and arrows are legible.
- [ ] 15.4 Verify all component names, endpoints, data fields, port numbers, versions, statuses, and trust boundaries match the written specification.
- [ ] 15.5 If diagrams are combined, create a coverage matrix proving all **seven** required perspectives are still present.

**Artifacts:** Seven diagram perspectives (possibly more than seven figures), editable source files, diagram coverage matrix.  
**Exit gate:** Every mandatory perspective is present, technically labeled, readable, and consistent with the report.

---

## Phase 16 - Assemble the final architecture report and traceability table

**Goal:** Consolidate all work into an implementation-ready, gradeable submission.

- [ ] 16.1 Set the final title, project identity, architecture version/date, and a short overview of the real engineering problem and prototype boundary.
- [ ] 16.2 Write **Section A**: requirements, target NFRs, constraints, selected decisions/ADRs, trade-offs and assumptions.
- [ ] 16.3 Write **Section B**: system context, architecture, component responsibilities and dependencies.
- [ ] 16.4 Write **Section C**: complete interface contracts, sync/async decisions, request/response examples and failure-inclusive sequence.
- [ ] 16.5 Write **Section D**: selected AI model(s)/runtime, class coverage, pipeline, context strategy, validation and fallback.
- [ ] 16.6 Write **Section E**: data flow, ER/schema, integrity, artifact separation, versioning and retention.
- [ ] 16.7 Write **Section F**: deployment diagram, host/process/port/memory details, startup and recovery instructions.
- [ ] 16.8 Write **Section G**: DevOps/MLOps workflow, versioning, evaluation gates, release approval, rollback.
- [ ] 16.9 Write **Section H**: concurrency, bottlenecks, trust boundaries, reliability, security, monitoring metrics/actions.
- [ ] 16.10 Write **Section I**: two technical validation artifacts with tested question, setup, commands, observed results, limitations, and consequences.
- [ ] 16.11 Add a **Proposal-to-Architecture Traceability Table** with: proposal item/commitment, requirement ID, finalized architecture choice, artifact/diagram/ADR, change vs proposal and reason.
- [ ] 16.12 Cover proposal changes explicitly: **Manual Add Equipment**, **manual tag correction**, AI detector/model choice, possible context strategy, worker technology, OCR feasibility, and revised scope.
- [ ] 16.13 Map each professor-feedback item to the architecture response, diagram/contract, and validation or test plan.
- [ ] 16.14 Include diagram index and relevant links/reference labels, clear figure captions, table titles, and numbered sections.
- [ ] 16.15 Include a **Decision/Assumption Status** section identifying choices still pending experiments/domain validation; ensure pending items do not prevent an engineer from starting core implementation, or explain the boundary/contingency.
- [ ] 16.16 Keep the architecture written as a **design specification**, not as a claim the whole final application already exists.
- [ ] 16.17 Avoid unsupported comparisons, copied benchmark scores presented as local measurements, or made-up acceptance-test passes.
- [ ] 16.18 Verify the report remains manageable for a single-student project and does not introduce unjustified infrastructure.

**Artifacts:** Complete architecture report, ADR appendix, traceability table, feedback closure matrix, experiments and diagrams.  
**Exit gate:** Another engineer should be able to begin implementation without making major undecided architecture choices.

---

## Phase 17 - Audit against the full 100-point rubric

For each category below, locate the **exact section and artifact** in your draft; mark only when evidence is present.

| Rubric criterion | Weight | Evidence to verify | Done |
|---|---:|---|:---:|
| A. Requirements and architecture decisions | 10 | FR/NFR tables; targets; assumptions; ADR alternatives and rationale; traceability | [ ] |
| B. System architecture and component design | 15 | Detailed component diagram; technologies; responsibilities; dependencies; failure behaviors | [ ] |
| C. Interfaces, protocols and integration | 15 | Caller/consumer contract matrix; schemas; samples; auth/session, timeout/retry/idempotency/error/version; failure sequence | [ ] |
| D. AI/ML technical architecture | 15 | Real model/runtime/revision; preprocessing; resources; class coverage; AI contracts; fallback; context evaluation | [ ] |
| E. Data architecture and persistence | 10 | DFD/ER; entities, keys, constraints, transactions, versioning, retention/deletion, confidential artifacts | [ ] |
| F. Deployment, infrastructure and scalability | 10 | Host/software/ports/CPU-GPU-RAM/storage/network; clean checkout; health/startup; capacity | [ ] |
| G. DevOps/MLOps and lifecycle | 10 | Git/dependency versions; automated checks; evaluation gates; model/rule tracking; tagged releases; rollback | [ ] |
| H. Security, reliability and observability | 5 | Trust boundaries; sessions; safe input; queue/retries; backup/recovery; metrics, sources and response actions | [ ] |
| I. Technical validation and feasibility | 5 | **At least two real, reproducible technical experiments with observed outputs** | [ ] |
| Documentation, diagrams, consistency | 5 | Seven diagram perspectives; legibility; consistent names and contracts; proposal change explanations | [ ] |
| **TOTAL** | **100** | Full grading coverage | |

**Rubric-specific final checks:**

- [ ] 17.1 Re-read `Architecture_Deliverable_Rubric.md` once more, line by line against the final report, not only against this checklist.
- [ ] 17.2 Confirm every **A-I** deliverable appears as a section or clearly cross-referenced appendix.
- [ ] 17.3 Confirm **all seven mandatory diagram perspectives** are present and connections are technically labeled.
- [ ] 17.4 Confirm at least **two technical validation artifacts** include real execution, commands/code, observed evidence, limitations, and architecture impact.
- [ ] 17.5 Confirm the proposal-to-architecture traceability table explains changes and does not hide the professor's suggested additions.
- [ ] 17.6 Check that no diagram simply repeats a proposal-level workflow with unlabeled arrows.
- [ ] 17.7 Check that no `AI Engine`, generic `Cloud`, or unexplained service appears without precise technology/responsibility.
- [ ] 17.8 Check that no chosen model is asserted to support equipment classes it does not cover.
- [ ] 17.9 Check consistency of version numbers, coordinate definitions, API names, state values, worker design, and deployment services throughout.
- [ ] 17.10 Check that failed jobs, invalid AI output, lost DB connection, session mismatch, and unresolved Review are all documented.
- [ ] 17.11 Check that architecture **estimates vs measured results** are unmistakably different.
- [ ] 17.12 Check that confidential data, private tag codes, secrets, and company drawings are absent from shareable materials unless formally permitted.
- [ ] 17.13 Resolve critical blockers; list minor remaining unknowns transparently with owner, impact, and proposed resolution.
- [ ] 17.14 Ask the LLM to run a **critical rubric audit**, identifying weak/absent evidence, not awarding imaginary marks.

**Artifacts:** Rubric-to-report audit sheet, final consistency review, issue list and fixes.  
**Exit gate:** Each of the 100 possible rubric points is supported by concrete documented evidence or an explicitly identified gap.

---

## Phase 18 - Submission-ready package and final handoff

**Goal:** Produce the actual course submission in the required format, with accessible figures and authentic evidence.

- [ ] 18.1 Confirm the LMS/course format, deadline, required file name, allowed appendix/repository links, and whether a PDF or other output is required; the provided rubric does **not** state a mandatory submission file format.
- [ ] 18.2 Export the final document into the course-required format, preserving numbered sections, readable figures, tables, code blocks, and pagination.
- [ ] 18.3 Inspect the **exported** document, not merely the Markdown/source draft; confirm diagrams, page breaks, and font sizes are readable.
- [ ] 18.4 Package ADRs, diagram sources, interface contracts, experiment scripts, setup instructions, and sanitized observed results as appendices or supplemental files **if permitted**.
- [ ] 18.5 Confirm the two technical validation artifacts are discoverable from the main report and runnable from documented commands.
- [ ] 18.6 Ensure no company P&IDs, source files, OCR snippets, proprietary tag numbers, private evaluation labels, or screenshots of confidential drawings are included without permission.
- [ ] 18.7 Remove API keys, real `.env` values, DB passwords, absolute home-directory paths containing personal information, and unsupported implementation claims.
- [ ] 18.8 Verify links, captions, diagram cross-references, table references, appendices, and traceability references.
- [ ] 18.9 Do one last spell/grammar check in plain student English without changing technical meaning.
- [ ] 18.10 Freeze the final architecture version and retain a safe local backup of source/report/experiment evidence.
- [ ] 18.11 Upload the **actual** files through the required course channel (performed by the student unless an approved submission tool is available).
- [ ] 18.12 Verify successful upload by checking the course submission receipt or uploaded file listing.

**Artifacts:** Final report, allowed supplemental evidence, submitted package/receipt.  
**Final exit gate:** Required package is readable, complete, consistent, confidentiality-safe, and successfully submitted.

---

## Mandatory professor-feedback closure checklist

These items deserve special attention even though the rubric also covers them.

- [ ] **F1:** Define which equipment-selection cases depend only on equipment type and which require nearby text, piping context, neighboring devices, or engineering metadata.
- [ ] **F2:** Specify and evaluate **three approaches**: type-only rules; type + nearby text; context-aware approach. Record evidence or an honest plan when full evaluation is not yet performed.
- [ ] **F3:** Design an **engineer workflow study**: manual review vs AI-assisted review; record total time, correction time, missed equipment, false exclusions, and final output quality.
- [ ] **F4:** Address missed detector items by deciding/specifying **Manual Add Equipment**, including a user-defined bounding box, equipment type, status, and final annotation.
- [ ] **F5:** Determine minimum downstream KKS/tag identity requirements and specify manual tag entry/correction when OCR misses or misassociates equipment.
- [ ] **F6:** Explain all F1-F5 changes in the proposal-to-architecture traceability table rather than pretending the original proposal already promised them.

---

## Working templates for LLM sessions

### A. ADR (one per important architecture choice)

```text
ADR-ID / Title:
Status: Proposed | Selected | Superseded
Context / requirement IDs:
Decision and selected technology/version:
Alternatives considered:
Why selected:
Trade-offs / costs / limitations:
Impact on interfaces, data, deployment, tests:
Evidence (spike, source, or assumption):
Revisit trigger / open questions:
```

### B. Component specification (one row per real module/service)

```text
Component ID and exact name:
Responsibility:
Technology / pinned version:
Deployment host / process:
Inputs:
Outputs:
Interfaces and communication mechanism:
Dependencies:
Persistent data owned/used:
Timeout / failure / recovery behavior:
Observability:
Requirement and diagram references:
```

### C. Interface contract (each major external or internal interface)

```text
Interface ID:
Caller -> consumer:
HTTP method/path, queue topic, or direct function signature:
Protocol and sync/async rationale:
Request schema + sample:
Response schema + sample:
Session authentication/ownership check (or 'none', with reason):
Timeout:
Retry/idempotency:
Errors/status codes:
Versioning:
Linked tables/components/sequence step:
```

### D. Technical validation report (required at least twice)

```text
Artifact ID and title:
Architecture question / hypothesis:
Why this question matters:
Setup (host, software versions, input provenance):
Exact commands or code run:
Actual observed outputs (screenshots/logs/tables):
Measurements and measurement tool (if any):
Estimates (clearly separate):
Failure cases tested:
Limitations and what was not tested:
Architectural decision / change caused by the result:
Reproduction instructions and evidence paths:
```

### E. Proposal-to-architecture traceability row

| Proposal item | Requirement ID | Final architecture decision | Technical artifact | Change from proposal and justification |
|---|---|---|---|---|
| Example: Equipment detection | FR-XX | Detector and checkpoint selected **after testing** | AI diagram + ADR + validation #1 | Candidate narrowed to supported class coverage |
| Example: Review missed equipment | FR-YY | Add manual bounding-box equipment entry **if accepted** | UI/API/data contracts | Professor feedback closes detection omission gap |
| Example: KKS handling | FR-ZZ | OCR where feasible, manual correction **if accepted** | Tag schema and API contract | Professor asks to preserve downstream equipment identity |

### F. Evidence register (update continuously)

| Evidence ID | Requirement/rubric item | Artifact path | Status | Real result or planned only? |
|---|---|---|---|---|
| EV-01 | Detector feasibility, Rubric D/I | `validation/01_detector_feasibility.md` | Not started | Actual result required |
| EV-02 | Backend/DB/worker feasibility, Rubric C/E/I | `validation/02_api_database_worker.md` | Not started | Actual result required |
| EV-03 | Seven diagram perspectives | `diagrams/` | Not started | Design artifact |
| EV-04 | Traceability | Report appendix | Not started | Design artifact |

---

## Suggested final report table of contents

1. Project overview and boundaries
2. A. Architecture requirements and decisions
3. B. System architecture and component design
4. C. Interface and communication architecture
5. D. AI/ML technical architecture
6. E. Data and storage architecture
7. F. Deployment and infrastructure
8. G. DevOps/MLOps and lifecycle
9. H. Reliability, scalability, security, observability
10. I. Technical validation and feasibility (Experiment #1, Experiment #2)
11. Mandatory architecture diagrams (inline in sections or indexed appendix)
12. Proposal-to-architecture traceability table
13. Professor-feedback response / scope changes
14. Remaining assumptions and implementation handoff
15. Appendices: ADRs, schemas, commands, sanitized measurements, configuration examples (as permitted)

## Your exact starting point

**Start now with Phase 0, then Phase 1.** In the next LLM session, paste the handoff message above with **Phase 0**, provide all five source files and this checklist, and ask for the Phase 0 artifacts and blockers only. Continue sequentially. Do **not** start writing a polished report or drawing all diagrams until the requirements, core decisions, and two feasibility experiments have established the architecture.
