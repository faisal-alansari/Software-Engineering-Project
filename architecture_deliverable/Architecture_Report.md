# Architecture Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Student:** Faisal Alansari (26021259), individual project
**Deliverable:** Architecture Deliverable (implementation-ready technical architecture)

## Document Status

This is the final architecture deliverable. Every section is complete. The system itself is not implemented yet: the deployment, tests and evaluations in Sections F and G are specifications and plans. **Measured** results come only from the two technical validations (Section I). Values marked *estimate* are not measurements.

| Section | Content |
|---|---|
| A | Users, scope, workflow, functional and non-functional requirements with measurable targets, constraints, assumptions, limitations, open issues and ADR-001 to ADR-029 |
| B | Technology stack with versions, components C1–C10, communication paths, background processing, session isolation, page images and coordinates (Figure 2) |
| C | Interfaces I1–I6, the common API contract, 22 endpoints, examples, the job interface, workflow states and failure handling (Figures 3–4) |
| D | AI pipeline, models and versions, thresholds, stages, fallbacks, the three-approach comparison support and Phase 4 results (Figure 5) |
| E | Data categories, data flow, logical data model, transactions, retention, versioning and sensitive data (Figures 6–7) |
| F | Runtime topology, resources, storage, configuration, environments, setup, startup and runbook (Figure 8) |
| G | DevOps, release and rollback, MLOps, and the testing and evaluation plan (Figure 9) |
| H | Workload, capacity, security, failure recovery, backup and observability |
| I | Two technical validations with measured results, including failed gates |

**Still open or provisional** (A.11):
- The valve/instrument detector (ADR-016), the major-equipment method (ADR-017) and Stage 3 line tracing (ADR-021) failed their Phase 4 validation gates. They stay provisional until the owner discusses the results with the course instructor.
- The false-Exclude limit (OQ8) and the reference for KKS accuracy (OQ30) are decided at the same time.
- The engineering validation of the draft selection rules (OQ2) is up to the department.

## Introduction

The department prepares the equipment scope for a Virtual Reality (VR) project. Engineers review scanned P&IDs, find the equipment and its KKS/tag, decide which items belong in the VR scope according to the equipment-selection criteria, and mark the selected items on the drawing. This takes about 10 minutes per drawing, and there are thousands of drawings.

The system supports this work. It processes scanned P&IDs locally, gives each detected item an initial system status of Include, Exclude or Review, lets the user check and correct everything, and exports a verified annotated P&ID. The AI is a decision-support tool. The user makes the final decision.

This report turns the submitted proposal, updated after the professor's feedback, into an implementation-ready architecture.

### Terminology

| Term | Meaning in this report |
|---|---|
| Equipment-selection criteria | The department's criteria for what belongs in the VR scope. |
| Deterministic rules | The parts of the criteria that the system applies as fixed rules. Each rule has an ID (e.g., R02). |
| Marking rules | How a verified Include item is marked on the exported drawing. |
| Drawing | One P&ID page. Uploads are single-page PDFs, so one upload is one drawing. |
| Initial system status | Include, Exclude or Review, as suggested by the system. |
| Final user-confirmed status | Include or Exclude, as confirmed by the user. Stored separately from the initial system status. |
| Review (status) | The system does not have enough evidence for Include or Exclude, so a human decision is needed. |
| Verified drawing | A drawing that the user has approved after resolving all Review items. |
| KKS/tag | The identification code written next to equipment on the drawing. |

---

## A. Architecture Requirements and Design Decisions

### A.1 Users

![Figure 1: System context: users, external systems and the system boundary.](figures/01_system_context.svg)

*Figure 1. System context: users, external systems and the system boundary.*

| User | Description | Permissions |
|---|---|---|
| Prototype user | 5–6 users in total: classmates and the project owner. Each uses an anonymous browser session with no account. | All users have identical permissions. There are no roles. |
| Operator | The project owner. Runs, configures and maintains the system, and can delete data. | Host-level access. This is not an application role. |
| External VR company | Receives the final verified annotated P&IDs in the real-world workflow only. | No access to the system or its data. |

Classmates take part only in the supervised multi-user demonstration and testing: uploading drawings, running processing, reviewing results, exporting, and checking session isolation. They do not make engineering decisions, do not produce reference labels and do not evaluate AI accuracy.

### A.2 Scope

**In scope (full system):**

- Upload of single-page scanned P&ID PDFs, one at a time per user.
- Page rendering, equipment detection, and KKS/tag extraction and association where feasible.
- Progressive three-stage equipment selection that gives an initial Include, Exclude or Review status, with the rule ID and reason for each item.
- Human review of all items, including:
  - Manual Add Equipment for items the detector missed,
  - moving and resizing any box,
  - marking a wrong detection as "Not equipment",
  - correcting the equipment type,
  - manual KKS/tag entry and correction.
- A full change log of user edits, save-for-later, approval with checks, and reopening an approved drawing.
- Exports: annotated PDF, CSV of all items, and CSV of Include items.
- Anonymous multi-user sessions, background processing with a job queue, and local storage with retention and user deletion.
- Automated tests, logging and monitoring, and a reproducible setup.
- AI evaluation, a comparison of the three selection approaches, and a manual vs AI-assisted review study.

**Out of scope:**

- Building or changing the VR application, and performing the actual VR linking.
- Giving the external VR company access to the system.
- User accounts, authentication and role-based permissions.
- Cloud deployment and control of any plant equipment.
- Company-wide rollout and processing every company P&ID during the semester.
- Training a new model from scratch.
- Fully autonomous decisions, or AI creating new rules.
- Rules specific to a plant system type (gas turbine or steam turbine). One general rule set is used.

**Minimum prototype (fallback milestone):** one clear single-page scanned P&ID → equipment detection → Stage 1 type rules → Include, Exclude or Review (uncertain cases go to Review) → CSV output. All other features belong to the full system.

### A.3 Workflow and States

**Drawing states:**

```text
Upload → Queued → Processing → In review → Approved (verified) → Exported
                      │            ↑              │                  │
                      ↓            └── Reopen ────┴──────────────────┘
                    Failed
                      ├─ Retry → Queued
                      └─ Review manually → In review (no detected items)
```

- One PDF page is one drawing for processing, review and approval.
- The stored states are Queued, Processing, Failed, In review, Approved and Exported. A drawing and its job are created together, so a new drawing starts as Queued.
- Save for later needs no separate state: the drawing stays In review, and every edit is saved immediately.
- Reopen is an action: it returns an approved or exported drawing to In review, marks its exports as outdated, and the drawing must be approved again.
- A failed drawing can be retried, or reviewed manually by adding all equipment with Manual Add.
- The full state table is in C.6.

**Item information kept separately:**

- source: detected or user-added,
- detected type and user-corrected type,
- original box and user-adjusted box,
- OCR KKS value and user KKS value,
- initial system status, the stage that decided it, the rule ID(s), and the reason or missing evidence,
- final user-confirmed status,
- the "Not equipment" flag.

**Approval gate.** A drawing can be approved only when:

1. no unresolved Review items remain, and
2. the user has acknowledged the warnings shown. These are:
   - Include items without a KKS, and
   - "I checked the drawing for missed equipment".

### A.4 Functional Requirements

| ID | Requirement | Source |
|---|---|---|
| FR-01 | Upload one PDF at a time, with exactly one page and at most 20 MB. A new upload is accepted only when the user's previous drawing is no longer Queued or Processing. Invalid, oversized, multi-page or corrupted files are rejected with a clear message. | Proposal; refined (PDF-only; single page, because all of the owner's drawings are single-page) |
| FR-02 | Each PDF page becomes a separate drawing for processing, review and approval. | New |
| FR-03 | Processing runs in the background. The user sees the job status: Queued, Processing, Done, or Failed with a message. | Proposal |
| FR-04 | Detect equipment, with type, bounding box and confidence for each item. | Proposal |
| FR-05 | Extract KKS/tag text and associate it with items where feasible. Store the OCR value and its confidence. | Proposal |
| FR-06 | Apply progressive selection: Stage 1 type rules, then Stage 2 nearby text/OCR, then Stage 3 context-aware method. Only items still in Review move to the next stage. A later stage never turns an earlier Include into Exclude or the reverse. Conflict checks run on every item: "not installed"/"optional" text (R20/R31) or a KKS–type conflict (R23) moves an item already decided at Stage 1 to Review, with the reason. Unresolved items stay Review. | Professor feedback (point 4) |
| FR-07 | Store and show, for every item, the initial system status, the deciding stage, the rule ID(s), and the reason or missing evidence. | New |
| FR-08 | If Stage 2 or Stage 3 fails or is unavailable, the job still completes and affected items stay Review with the reason. Any AI failure ends in a controlled error or Review, never a crash. | Proposal; refined |
| FR-09 | The user can change any item's status (Include↔Exclude, Review→Include, Review→Exclude). The initial system status is kept. | Proposal |
| FR-10 | **Manual Add Equipment:** the user draws a box, chooses the type, and sets Include or Exclude. The item is flagged as user-added and appears in the export if Include. | Professor feedback (point 6) |
| FR-11 | The user can move or resize any box, detected or added. The original box is kept. | Professor feedback (point 6) |
| FR-12 | The user can mark a detection as "Not equipment". It is hidden from the drawing and export, kept in storage, and can be undone. | Professor feedback (point 6) |
| FR-13 | The user can change a detected item's type. The original type is kept, and the rules suggest a new status that the user confirms. | Professor feedback (point 6) |
| FR-14 | **Manual KKS/tag entry and correction** on any item at any time. The OCR value is kept separately. | Professor feedback (point 7) |
| FR-15 | Log every user edit with the item, field, old value, new value and timestamp. | New |
| FR-16 | The working preview clearly shows Include, Exclude, Review and user-confirmed items, and updates after every change. Stored data and preview always match. | Proposal |
| FR-17 | Save for later: the user can leave a drawing in review with Review items remaining, and return to it within the session. | New |
| FR-18 | Apply the approval gate described in A.3. | Proposal; extended |
| FR-19 | The user can reopen an approved drawing. It returns to In review, and the old export is marked as outdated. | New |
| FR-20 | After approval, export: (a) an annotated PDF with verified Include items only, each marked with a one-colour shape around the item and its tag, without covering the tag text; (b) a CSV of all items; (c) a CSV of Include items. | Proposal; extended |
| FR-21 | For a failed drawing, the user can retry processing or open it for manual-only review. | New |
| FR-22 | "Delete my data" removes the session's files, results and exports immediately. | New |
| FR-23 | Session data is deleted automatically after 7 days of inactivity. The operator can delete data at any time. | Proposal; refined |
| FR-24 | Live counters show Exclude→Include corrections per drawing, session and rule, plus the Review rate and correction rate. | Professor feedback (point 5) |
| FR-25 | Every result can be traced to the model version, rule-set version and configuration version used. | Proposal |

### A.5 Equipment-Selection Requirements

The deterministic rules are based on a simplified version of the updated equipment-selection criteria (31 selection rules and 5 marking rules). The system applies only the rules whose required evidence it can actually provide. When the evidence for a rule is missing, the result is Review (rule R22). The original criteria remain the policy authority where the updated draft is not yet approved. **All rules are a draft that still needs validation by the department's engineers.**

The table defines which decisions can be made from the equipment type alone and which need more context.

- **Stage 1:** type only.
- **Stage 2:** type plus nearby text/OCR.
- **Stage 3:** context-aware method, using neighbouring symbols, connections or the image region.
- **Engineer:** always left as Review for a human decision.

| Item (rule) | Stage 1 | Stage 2 | Stage 3 | If still unresolved |
|---|---|---|---|---|
| Pump, tank, expansion tank, vessel, heater, heat exchanger/cooler (R02) | Include | Conflict check: "not installed"/"optional" text or KKS–type conflict → Review (R20/R31, R23) | – | – |
| Operating filter, strainer or purifier (R26) | Review | Include if text confirms an operating unit | – | Review |
| Field instrument (R03) | Review: the symbol alone is not enough (see D.6) | Field codes (PT, LT, TT, FT, PI, TI, LI, FE, …) → Include. Controller, alarm or switch codes (PIC, FIC, PA, HOS, ZSC, GS, …) → Review (R24) | – | Review |
| Confirmed DCS, logic or signal symbol (R01) | Exclude | – | – | Review if ambiguous |
| Off-page connector, line ID, note, legend, title block (R16/R17) | Exclude; no equipment record | – | – | – |
| Pipe fittings: reducer, flange, blind, spectacle blind (R12) | Exclude; record kept | – | – | – |
| Actuated valve: motorized, pneumatic or solenoid (R05) | Include | – | – | – |
| Manual valve with unknown function (R04/R06/R07/R09) | Review | Text alone is not enough | Instrument-only branch → Exclude (R06). Main process path → Include (R04). Minor drain or vent end → Exclude (R07) | Review |
| Operating drain, bypass or recirculation (R08/R10) | Review | Review | Include only if the role is established | Review |
| Relief/safety or special emergency device (R11), check valve (R27), motor/driver/embedded part (R28), terminal box (R25), hydraulic trip device (R30), repeated tag identity (R29), policy/evidence conflict (R23) | Review | Review | Review | Engineer |
| Optional or not-installed equipment (R20/R31) | Review | "Not installed" text → Exclude | Review | Engineer |
| No rule with the required evidence (R22) | Review | Review | Review | Review |

The following rules never assign a status alone. They make sure each item is evaluated by its own facts:

- auxiliary service (R13),
- repeated items (R14),
- package internals (R15),
- supplier boundaries (R18),
- normally open/closed position (R19),
- a missing tag, which does not change the scope decision (R21).

Instrument symbols that are panel or auxiliary-panel mounted stay Review at Stage 1 and are Excluded (R01) only when confirmed as DCS, logic or signal symbols. The mapping from detector classes to these rows and the Stage 3 method are defined in Section D.

### A.6 Non-Functional Requirements and Measurable Targets

| ID | Area | Target | Status |
|---|---|---|---|
| NFR-01 | Concurrency | 6 simultaneous sessions complete upload → review → export. Designed with headroom for 10. | Decided |
| NFR-02 | Response time (interactive actions) | 95% of normal interactive web/API requests under 3 s with 6 sessions while AI jobs are running. Simple PDF and CSV exports also aim to finish within 3 s. | Decided; clarified 2026-10-26. Measured in Phase 4: p95 0.236 s with 6 sessions, an AI process and continuous exports (I.2) |
| NFR-03 | AI processing time | At most 3 minutes per A3-size page and at most 7 minutes per A1 page, all stages, single job. | Confirmed in Phase 4: A3 0.55–0.76 min, A1 1.27 min (I.1) |
| NFR-04 | Background processing | AI jobs never block non-AI actions. Jobs beyond the safe parallel limit wait in a queue. | Decided; limit set in Phase 4: one worker (ADR-005) |
| NFR-05 | Session isolation | 0 cross-session file, job or result mix-ups | Decided |
| NFR-06 | Failure handling | 100% of AI and processing failures end in a controlled error or Review, and the application keeps running | Decided |
| NFR-07 | Data locality | All processing and storage happen on the host machine. Drawings and results leave it only to the user's own browser session on the local network. No external AI services are used. | Decided |
| NFR-08 | Retention | Automatic deletion after 7 days of inactivity; user deletion is immediate | Decided |
| NFR-09 | Correctness | 100% of predefined status-update, annotation-synchronization and export (Include-only) tests pass | Decided |
| NFR-10 | Traceability | 100% of results record the model, rule-set and configuration versions | Decided |
| NFR-11 | Reproducibility | Clean setup from the README and the dependency/configuration files | Decided |
| NFR-12 | Resources | CPU, GPU, memory and time per page are recorded. Peak AI memory is at most 24 GB of the 36 GB available. | Decided; measured in Phase 4: 4.4 GB peak per worker (I.1) |
| NFR-13 | Availability | No crash or restart during supervised demonstration sessions | Decided |
| NFR-14 | Browser support | Current desktop Chrome, Safari and Edge. Mobile and tablet are not required. | Decided |
| NFR-15 | Export generation time | Exports must not slow other users' interactive actions below NFR-02. No separate target for large exports is needed: all measured exports (A3 and A1, 200 items) take at most 0.15 s, within the NFR-02 target. Re-measured if pages exceed about 300 items. | Closed in Phase 4 (I.2) |

### A.7 Evaluation and Acceptance Targets

- **Reference labels:** the department's existing pairs of original and annotated P&IDs. Only the original drawing goes into the system, and the output is compared with the annotated version.
  - A marked item counts as Include. An unmarked item counts as Exclude.
  - Some items are clearly supported by the criteria but unmarked in the annotation, such as an unmarked pump. These are reported separately as annotation discrepancies. They are not hidden and not relabelled.
- **Held-out set:** about 40–50 drawing pairs. The 13 pairs used to develop the updated criteria are excluded and are used only for rule development and regression tests.
- **Metrics:**
  - correctly assisted equipment cases, with a target of at least 60% for the final progressive system, both over all evaluated items and over the marked equipment alone (G.4.2),
  - false Include rate, false Exclude rate and Review rate,
  - detection precision and recall,
  - OCR/KKS accuracy and tag-association accuracy, where implemented.
- **False Excludes** are broken down by rule ID, equipment type and stage. The maximum acceptable false-Exclude rate is set after baseline testing.
- **Three-approach comparison:** type-only rules, rules plus nearby text, and the context-aware method are each evaluated independently on the same held-out drawings, together with the combined progressive pipeline.
- **Manual vs AI-assisted review study:** done by the project owner on two comparable sets of drawings, matched by complexity. It measures total completion time, correction time, missed equipment, false exclusions and final output quality.
- Classmates' actions are never used as labels or as evidence of AI accuracy.

The detailed evaluation design, including metric definitions, the comparison and the study, is in G.4.

### A.8 Deployment Constraints

- Individual, one-semester project.
- One host machine: MacBook Pro, Apple M4 Max, 36 GB unified memory, macOS. Other devices are browser clients on the local network.
- No cloud deployment and no paid external AI APIs.
- Existing pretrained models only, used as published. No model is trained or fine-tuned (ADR-015).
- Available company data: 44 GT and 25 ST pairs of original and annotated drawings, and no other drawings. Their use is fixed in D.9.
- Confidential company drawings stay on the host machine.
- The equipment-selection criteria belong to the department and are not formally approved.

### A.9 Assumptions

- A1. Company P&IDs may be used for development, evaluation and the supervised demonstration. This has been confirmed by the project owner.
- A2. The department's annotated drawings show real selection decisions, but they may be incomplete.
- A3. Manually added items take Include or Exclude only, not Review.
- A4. A job interrupted by a restart is marked as Failed and can be retried.
- A5. All department drawings are available as PDF files, so image-file inputs are not needed.
- A6. The draft rules are used as they are in the prototype. They are labelled as needing engineering validation and are not presented as company policy.

### A.10 Limitations and Accepted Risks

- There is no access control beyond anonymous sessions, even though company drawings are shown during the demonstration. This risk is accepted and reduced by the local network and supervised use.
- Sessions run over plain HTTP on the shared university Wi-Fi. During a session, others on that network could reach the site or read drawings and session cookies in transit. The owner accepts this risk. It is reduced by network access only during short supervised sessions (H.3, ADR-025).
- Session data is not backed up, so a disk failure loses current review work (ADR-026).
- The rules are not validated by engineers.
- Labels taken from the annotations may make the false Include rate look higher than it is.
- The workflow study has a single participant, who also built the system.
- No public pretrained detector covers all required equipment types, and no fine-tuning is done. Major equipment relies on one-shot detection from example crops; types without any detector are added with Manual Add. *Phase 4 result:* on five tuning drawings, the example-based methods (OWLv2, template matching) and the local VLM found major equipment with precision of at most 0.06, and the valve/instrument detector reached a mark recall of 0.48 (gates failed, I.1). Until this is resolved, missed equipment depends on Manual Add and the approval check.
- The held-out evaluation set contains only about 6 ST drawings, so ST results have low statistical weight.
- Line tracing for the context stage is sensitive to scan noise; uncertain cases stay Review. *Phase 4 result:* on the tuning drawings, 27% of marked valves were Excluded by line tracing and 1 of 8 rated decisions was correct (gate failed, I.1).
- The Phase 4 accuracy figures come from five tuning drawings, and precision was judged by the AI assistant with the owner's permission, not by an engineer.
- One laptop limits the number of parallel AI jobs.
- PyMuPDF is licensed under AGPL-3.0 or a commercial licence. This has no practical effect on the local prototype, but a future company deployment would need a licence review.
- Disputes specific to a plant system type, such as gas-turbine instrument-support valves, are not handled specifically.

### A.11 Open Issues

| ID | Open issue | Resolved by |
|---|---|---|
| OQ1 | What does the VR team minimally need: the marked drawing only, or also a KKS list? The design supports both, and a missing KKS gives a warning only. | Company confirmation |
| OQ2 | Engineering validation of the draft rule proposals | Department |
| OQ3 | Approved marking colour and style | Department |
| OQ4 | Completeness of the annotated drawing archive | Department |
| OQ5 | *Closed (Phase 4):* one worker (two in parallel slow each page by 1.6×); 3 min/page confirmed for A3, 7 min for A1 | – |
| OQ6 | Major-equipment detection. *Phase 4:* OWLv2, template matching and the VLM all failed (precision ≤ 0.06). Next step open. | Owner, after discussion with the course instructor |
| OQ7 | Stage 3 method. *Phase 4:* line tracing failed its gate (OQ21). Next step open. | Owner, after discussion with the course instructor |
| OQ8 | Maximum acceptable false-Exclude rate. *Phase 7:* kept open; it is decided with the AI next steps and must be fixed before the final held-out run (G.4.2). Phase 4 evidence: line tracing Excluded 27% of marked valves. | Owner, after discussion with the course instructor |
| OQ9 | *Closed (Phase 4):* works; a killed worker's job is detected 37 s after restart (heartbeat) | – |
| OQ10 | *Closed (Phase 4):* per-drawing watchdog marks the drawing Failed and ends the worker, which is restarted by supervisord (ADR-023) | – |
| OQ11 | *Closed (Phase 4):* all exports ≤ 0.15 s; interactive p95 0.236 s during exports and AI load | – |
| OQ12 | *Closed (Phase 4) for Chrome on the host:* one full-resolution image up to 98.6 MP uses ≤ 0.93 GB at 88–120 fps; the tile fallback is kept for weaker client machines | – |
| OQ13 | *Closed (Phase 3):* render at min(native scan DPI, 300 DPI) (ADR-022) | – |
| OQ14 | *Closed (Phase 3):* all selected AI libraries have Python 3.13 builds for Apple silicon; all models run inside the worker, with no separate model process. The in-process library check continues as OQ19. | – |
| OQ15 | *Closed (Phase 4):* jobs are deferred through the request's own database connection; a forced failure leaves no drawing or job | – |
| OQ16 | *Closed (Phase 4):* round-trip error ≤ 0.085 px at 0/90/180/270° | – |
| OQ17 | `dimtri009` on real scans. *Phase 4:* valve precision 0.66, valve/instrument mark recall 0.48; fails on one ST style. Next step open. | Owner, after discussion with the course instructor |
| OQ18 | Exact KKS pattern used in the company's drawings | Rule-engine implementation, from the 13 rule-development pairs |
| OQ19 | *Closed (Phase 4):* both run in one process, but PaddlePaddle is too slow on this Mac; RapidOCR selected (ADR-019) | – |
| OQ20 | *Closed (Phase 4):* A1 page 1.27 min for the full pipeline (D.10); separate A1 target of 7 min (NFR-03) | – |
| OQ21 | Line-tracing reliability. *Phase 4:* not reliable (27% of marked valves Excluded; 1 of 8 rated decisions correct) | Owner, after discussion with the course instructor |
| OQ22 | *Answered (Phase 4):* no usable text layer on the test drawings; the "≥ 20 words" rule must be replaced by a KKS-based rule at implementation | Implementation |
| OQ23 | *Closed (Phase 6):* custom header and origin check on write requests (H.3) | – |
| OQ24 | *Closed (Phase 6):* port 8000 for API and UI, plain HTTP, UI served by FastAPI (F.1, ADR-025) | – |
| OQ25 | *Closed (Phase 6):* no session-data backup; database dump before migrations (H.5, ADR-026) | – |
| OQ26 | *Closed (Phase 6):* JSON log lines and a metrics file (H.6, ADR-027) | – |
| OQ27 | *Closed (Phase 6):* `pid-admin delete-session` and `purge-all` (G.1) | – |
| OQ28 | *Closed (Phase 7):* total completion time = upload → approval; correction time = first review opened → approval (G.4.4) | – |
| OQ29 | Does the university Wi-Fi let devices reach the laptop (no client isolation)? Fallback: a phone hotspot. | Check before the first supervised session (F.5) |
| OQ30 | Reference for KKS and tag-association accuracy (for example, owner-typed KKS on a subset of held-out drawings). Until decided, KKS coverage is reported (G.4.2). | Owner, after discussion with the course instructor |

### A.12 Architecture Decision Records (ADRs)

ADR-001 to ADR-022 were accepted on 2026-10-26, and ADR-023 to ADR-029 on 2026-10-27 (Phase 6). Each lists the selected option, the alternatives considered, the trade-offs and rationale, and how it is validated. Phase 4 results (2026-10-27) are added to each validated ADR as *Phase 4 result*. Requirement-level scope decisions are listed in the Traceability Table.

**ADR-001 — Modular monolith with separate worker processes.**
- *Decision:* one Python codebase running as an API server process and one or more background worker processes, sharing PostgreSQL and the file store. The AI pipeline runs inside the worker.
- *Alternatives:* separate services (API, worker, AI model server over HTTP).
- *Rationale / trade-offs:* simplest to build, test and deploy for one developer; slow AI work cannot block interactive requests (NFR-02, NFR-04). Less independent scaling, which 6–10 users do not need. A Stage 3 method needing its own model process would require a new ADR (OQ14).
- *Validation:* Technical Validation 2 (API → database → job).
- *Phase 4 result:* confirmed; API, worker and database worked together in all nine scenarios (I.2).

**ADR-002 — FastAPI on Uvicorn.**
- *Decision:* FastAPI 0.162 with Pydantic 2.14 schemas, served by Uvicorn 0.54.
- *Alternatives:* Django (heavier, includes admin and ORM); Flask (validation and schemas written by hand).
- *Rationale / trade-offs:* typed request/response schemas and generated OpenAPI documentation support the interface contracts in Section C. CPU-heavy synchronous work shares Python's interpreter lock (OQ11).
- *Validation:* Technical Validation 2.
- *Phase 4 result:* confirmed; one Uvicorn process kept interactive p95 at 0.236 s during exports and AI load (I.2).

**ADR-003 — PostgreSQL 18 as the single database.**
- *Decision:* PostgreSQL 18 stores all application data and the job-queue tables.
- *Alternatives:* PostgreSQL 17 (equivalent here); SQLite (only one writer at a time).
- *Rationale / trade-offs:* the API and the workers write concurrently; one database to back up. A database server must run on the host.
- *Validation:* Technical Validation 2.
- *Phase 4 result:* confirmed with PostgreSQL 18.6 (Homebrew) on the host; a stopped database gives 503 and recovery works (I.2).

**ADR-004 — Procrastinate as the background job queue (project owner's decision).**
- *Decision:* Procrastinate 3.10 on the existing PostgreSQL. One job per drawing; first-in-first-out order with at most one job waiting per session (FR-01), so sessions take turns; no automatic retry; 10-minute limit per drawing; hourly cleanup as a periodic task; the drawing record, not the job record, is the status shown to users.
- *Alternatives:* a custom PostgreSQL job table (`SELECT … FOR UPDATE SKIP LOCKED`); Celery or Dramatiq with Redis; FastAPI in-process background tasks.
- *Rationale / trade-offs:* an established library reduces custom code and maintenance and adds no new service; retries, periodic tasks and worker handling are built in. The system depends on the library's behaviour and on its running synchronous AI code in a thread.
- *Validation:* Phase 4 checks compatibility, stalled-job recovery, the time limit and transactional queueing (OQ9, OQ10, OQ15).
- *Phase 4 result:* confirmed (I.2). Procrastinate 3.10 with psycopg 3.3 and Python 3.13 runs synchronous tasks. Jobs are deferred through the request's own connection, so drawings and jobs are created atomically. Stalled jobs are found by heartbeat at worker start and every 10 s; a killed worker's drawing was Failed 37 s after restart. The time limit is enforced by a per-drawing watchdog that marks the drawing Failed ("timed out") and ends the worker process, which supervisord restarts (ADR-023).

**ADR-005 — N worker processes with models loaded once.**
- *Decision:* each worker process runs one job at a time and loads the models at startup. N = 1 initially; the final N comes from Phase 4 measurements (OQ5).
- *Alternatives:* one process with a thread pool; a new process for every job.
- *Rationale / trade-offs:* predictable memory (about N × model size, within the 24 GB limit of NFR-12) and simple failure isolation; throughput limited by one laptop.
- *Validation:* Technical Validation 1 (memory and time per page).
- *Phase 4 result:* N = 1. One worker peaks at 4.4 GB; two parallel workers slowed each page by 1.6× (gate: 1.5×), because OCR competes for the CPU (I.1).

**ADR-006 — React + TypeScript single-page application with react-konva.**
- *Decision:* React 19.3 and TypeScript built with Vite 8.3; react-konva 19.3 / Konva 10.9 for drawing, moving and resizing boxes; TanStack Query 5 for server data and polling; React Router 7; Node.js 24 LTS for building.
- *Alternatives:* server-rendered pages (Jinja2 + HTMX) with plain Konva.js; Streamlit or Gradio; plain `fetch` instead of TanStack Query.
- *Rationale / trade-offs:* the standard way to build an interactive canvas that stays in sync with stored data (FR-10, FR-11, FR-16); adds TypeScript and a build step.
- *Validation:* Phase 4 browser memory and clarity check (OQ12).
- *Phase 4 result:* React 19.3, react-konva 19.3 and Konva 10.9 hold one page image of up to 98.6 MP at ≤ 0.93 GB renderer memory and 88–120 fps in Chrome (I.2).

**ADR-007 — Polling for job status.**
- *Decision:* the browser polls about every 2 s, only while the session has queued or processing drawings.
- *Alternatives:* Server-Sent Events; WebSocket.
- *Rationale / trade-offs:* plain REST and simple to test; up to about 2 s delay, which is acceptable for jobs lasting minutes.
- *Validation:* included in the NFR-02 latency measurement.

**ADR-008 — Anonymous cookie sessions with application-layer isolation.**
- *Decision:* a server-generated 256-bit token in an `HttpOnly; SameSite=Lax` cookie, renewed for 7 days on each visit; only its SHA-256 hash is stored. A session-scoped data-access layer requires the session ID for every user-facing query. Another session's resources return 404. Automated cross-session tests.
- *Alternatives:* token in the URL; token in browser localStorage; PostgreSQL Row-Level Security instead of, or in addition to, application-layer scoping.
- *Rationale / trade-offs:* simple and well understood, and the token cannot be read by page scripts. Isolation depends on the data-access layer being used everywhere, which the tests check. Clearing cookies loses access to a session; its data is deleted after 7 days.
- *Validation:* cross-session tests and the supervised multi-user demonstration (NFR-05).
- *Phase 4 result:* in the integration test, every tested route returned 404 for another session's resources (I.2).
- *Note:* the cookie cannot be marked `Secure`, because the system runs over plain HTTP (ADR-025). Write requests also need a CSRF header and a matching origin (H.3).

**ADR-009 — Local filesystem storage with UUID paths.**
- *Decision:* one data root on the host, one directory per session, paths built only from server-generated UUIDs. The database stores each file's relative path, SHA-256 and size.
- *Alternatives:* MinIO object storage; storing PDFs inside PostgreSQL.
- *Rationale / trade-offs:* simple, local (NFR-07) and safe against manipulated filenames. Database and files must be kept consistent on deletion.
- *Validation:* Technical Validation 2 (save and retrieve).
- *Phase 4 result:* confirmed: files and results saved and retrieved; nothing stored for rejected uploads (I.2).

**ADR-010 — One canonical page image, two-level display, PyMuPDF only, PDF-only input.**
- *Decision:* uploads are PDF only. PyMuPDF renders each page once into a grayscale PNG used by both the AI and the review screen, plus a lower-resolution overview rendered from the PDF. Boxes are stored in page-image pixels and converted to PDF coordinates only at export. The API process uses no other image library; the AI worker additionally uses OpenCV (headless), scikit-image and skan for preprocessing and Stage 3 (ADR-021).
- *Alternatives:* rendering the PDF in the browser with PDF.js; a tile pyramid from the start; a single image without overview; Pillow for image inputs and downscaling.
- *Rationale / trade-offs:* one coordinate system everywhere, so boxes always line up (FR-10, FR-11, FR-20). Readable zoom on small symbols and tags for A3-size drawings. The full-resolution image is loaded whole when zoomed in; if this is too heavy, a tile fallback built from PyMuPDF clipped renders keeps the same coordinates.
- *Validation:* Phase 4 browser memory (OQ12) and coordinate round-trip accuracy (OQ16); resolution chosen in Phase 3 (OQ13, ADR-022).
- *Phase 4 result:* coordinate round trip ≤ 0.085 px at 0/90/180/270° (OQ16); the single full-resolution image is sufficient in Chrome on the host up to 98.6 MP, so the tile pyramid stays a documented fallback (OQ12) (I.1, I.2).

**ADR-011 — Shared in-process rule engine.**
- *Decision:* the deterministic rules are a versioned Python library in the shared domain package, called by both the worker and the API.
- *Alternatives:* rules only in the worker; a separate rules service.
- *Rationale / trade-offs:* one rule set without drift; immediate rule re-suggestion after a type correction (FR-13); rule-set version recorded with every result (FR-25).
- *Validation:* rule unit and regression tests on the 13 rule-development pairs (G.4.1).

**ADR-012 — Synchronous export generation.**
- *Decision:* the API generates the annotated PDF and both CSV files when requested. Simple exports aim for under 3 s (NFR-02); large or complex annotated exports are measured separately (NFR-15).
- *Alternatives:* export as a background job.
- *Rationale / trade-offs:* simple and immediate for a task that needs no AI; CPU-heavy PDF work could slow other requests.
- *Validation:* Phase 4 export timing and interactive latency during export (OQ11). Fallback: more API processes, or export as a job.
- *Phase 4 result:* confirmed; annotated PDF ≤ 0.15 s and CSV 4 ms for A3 and A1 drawings with 200 items, without slowing other users (I.2).

**ADR-013 — Python 3.13, uv, separated AI dependencies, version policy.**
- *Decision:* Python 3.13 managed by uv with a lock file. AI libraries are in a separate dependency group, and a test checks that the API never imports them. This report states major.minor versions; exact versions are pinned in lock files and recorded in the validation evidence.
- *Alternatives:* Python 3.12 or 3.14; a separate worker environment from the start; no separation; exact patch versions fixed now.
- *Rationale / trade-offs:* Python 3.13 is the newest version with PaddlePaddle builds for Apple silicon, keeping the proposal's OCR candidate open; the API stays light (NFR-11). Phase 3 confirmed that all selected AI libraries have Python 3.13 builds for Apple silicon (OQ14 closed).
- *Validation:* clean-checkout setup (Section F); versions recorded in Section I.
- *Phase 4 result:* both experiments were set up from lock files with Python 3.13.13; exact versions are in I.3. PaddlePaddle is no longer needed (ADR-019), so the Python 3.13 choice now rests on the other libraries, which all support it.

**ADR-014 — SQLAlchemy 2.1 with Alembic migrations.**
- *Decision:* SQLAlchemy 2.1 ORM and Alembic 1.20 migrations, using the psycopg 3 driver also used by Procrastinate.
- *Alternatives:* SQLModel; raw SQL with psycopg.
- *Rationale / trade-offs:* standard tooling with versioned schema changes; one more layer to learn.
- *Validation:* Technical Validation 2.

The following ADRs- *Phase 4 result:* SQLAlchemy 2.1.6 with psycopg 3.3.6 worked in the integration test; Alembic migrations are not yet exercised (Phase 5).

The following ADRs were accepted on 2026-10-26 in Phase 3. ADRs marked *provisional* are confirmed or revised after Technical Validation 1.

**ADR-015 — Pretrained models only, no fine-tuning (project owner's decision).**
- *Decision:* no model is trained or fine-tuned. Models are used as published, adjusted only by configuration (thresholds, tiling) and example crops.
- *Alternatives:* limited fine-tuning on 10–15 labelled company drawings plus public datasets; fine-tuning on public datasets only.
- *Rationale / trade-offs:* the 69 available drawing pairs are needed for examples, rule development and evaluation, so no labelled training data exists. No training pipeline to maintain. Detection quality is limited to what pretrained models achieve; gaps are covered by Manual Add and Review.
- *Validation:* Technical Validation 1 shows the resulting coverage.
- *Phase 4 result:* unchanged by the owner. Technical Validation 1 showed the coverage that published models reach on these drawings (I.1); the owner will discuss the failed detection tests with the course instructor before deciding further steps.

**ADR-016 — `dimtri009` RF-DETR detector for valves, fittings and instruments (provisional).**
- *Decision:* `dimtri009/rfdetr-pid-detector` (RF-DETR Base, Hugging Face revision `bc41b7c`, `rfdetr` 1.11, PyTorch 2.14 on Apple MPS), on overlapping 1280 px tiles; keep threshold 0.30, accept threshold 0.60.
- *Alternatives:* `ch-hristov/p-id-symbols` (YOLOv5, same classes, no licence stated); `DanielCerda/pid_yolov8` (5 classes); example-based OWLv2 detection for valves as well; a local VLM.
- *Rationale / trade-offs:* the only public pretrained detector covering the valve, fitting and instrument rows broadly; Apache-2.0. It was probably trained on synthetic drawings, so its accuracy on real scans is unknown (OQ17).
- *Validation:* Technical Validation 1.
- *Phase 4 result:* **gate D1 failed narrowly** — valve/instrument mark recall 0.484 (gate 0.50), precision 0.622 (gate 0.60); valve precision 0.66, instrument precision 0.25; 0 of 42 boxes correct on one ST drawing style; the Rupture_disk and Sight_glass classes produced no correct box (0 of 46). Fast: ≤ 1.9 s per A3 page and 1.7 s per A1 page on MPS, 2.0 GB. **Status: provisional; no change decided** until the owner's discussion with the course instructor.

**ADR-017 — OWLv2 one-shot detection with an example library for major equipment (provisional, project owner's decision).**
- *Decision:* OWLv2 (`google/owlv2-base-patch16-ensemble`, `transformers` 5.21) image-guided detection on a 150 DPI copy of the page, using a versioned library of 3–5 crops per class (pump, tank/vessel, heater, heat exchanger/cooler, filter/strainer, motor) cut by the project owner from the 13 unmarked drawings.
- *Alternatives:* template matching; VLM grounding (Qwen3.5-9B / Qwen3-VL); text-prompted open-vocabulary detectors; Manual Add only.
- *Rationale / trade-offs:* no pretrained detector covers these types and fine-tuning is excluded. Example crops capture the company's drawing style without training. No published P&ID evidence, so template matching and a VLM probe are measured against it. Crops are confidential and stay outside Git; their manifest hash is versioned (FR-25).
- *Validation:* Technical Validation 1.
- *Phase 4 result:* **gate D2 failed for all methods.** With the 24-crop library `exemplars_v1-e463b403e316` (chosen by the AI assistant with the owner's permission), OWLv2's image-guided scores saturate on line drawings (16,000–76,000 boxes per page with either query method; precision ≈ 0); template matching reached precision 0.021 and never matched a pump; the VLM probe 0.064. **Status: provisional; the owner keeps the decision open** and does not make Manual Add the main solution before discussing the results with the course instructor.

**ADR-018 — A local VLM is not the primary detector or decision-maker (project owner's decision).**
- *Decision:* a local VLM used alone to find equipment and decide Include/Exclude/Review is rejected as the primary approach. It is used only in the Technical Validation 1 probe and as the Stage 3 alternative.
- *Alternatives:* VLM-only pipeline; VLM second opinion on every item.
- *Rationale / trade-offs:* published benchmarks show very poor box accuracy and near-chance connectivity reading for small VLMs on schematics; decisions would not be traceable to rule IDs (FR-07); A1 pages would need hundreds of VLM calls (D.2).
- *Validation:* VLM probe in Technical Validation 1.
- *Phase 4 result:* **confirmed with measured evidence** — Qwen3.5-9B through Ollama returned valid JSON on all 22 tiles but its boxes had precision 0.064, at 3–22 s per tile and 9.7 GB (gate D3).

**ADR-019 — PDF text layer first, otherwise PP-OCRv5 mobile models through RapidOCR (project owner's decision).**
- *Decision:* use the PDF's own words (PyMuPDF) when the page has a usable text layer; otherwise **RapidOCR 3.10 on ONNX Runtime 1.31 with the PP-OCRv5 mobile models** on CPU, on overlapping tiles with 0° and 90° passes.
- *Alternatives:* PaddleOCR 3.7 on PaddlePaddle with the PP-OCRv5 server models (the proposal's candidate and the first choice; replaced after Technical Validation 1, see below); Apple Vision through `ocrmac`; docTR; EasyOCR; Tesseract; Surya (restrictive weights licence); VLM-based OCR.
- *Rationale / trade-offs:* the same PP-OCRv5 models as the proposal's candidate, Apache-2.0, Python 3.13 builds for Apple silicon, and a much faster runtime on this Mac. CPU only, so OCR is the largest part of the time per page.
- *Validation:* Technical Validation 1.
- *Phase 4 result:* PaddleOCR on PaddlePaddle needed 515 s for the text step of one A3 page; RapidOCR took 104–323 s with server models and 25–52 s with mobile models (A1: 50 s), with the same KKS yield and 2.6 GB. The text-layer check stays, but no test drawing had a usable text layer (OQ22). **Gate D4 failed on coverage** (a full KKS was found inside 57% of marks against 60%; 100% on GT drawings, low where ST marks circle the symbol rather than the tag); manual KKS entry (FR-14) remains the fallback.

**ADR-020 — Global tag association with KKS validation.**
- *Decision:* one-to-one matching of items and text (Hungarian algorithm) with a geometric cost, a maximum distance of 3 × the symbol diagonal and a 15% ambiguity margin; KKS pattern validation with position-based character correction. Ambiguous or invalid links fill no KKS automatically.
- *Alternatives:* nearest text per symbol; leader-line tracing; VLM association.
- *Rationale / trade-offs:* deterministic and explainable; prefers an empty KKS over a wrong one, which the user fills manually (FR-14).
- *Validation:* association accuracy on the held-out set (G.4.2; reference open, OQ30).

**ADR-021 — Stage 3 by geometric line tracing (provisional, project owner's decision).**
- *Decision:* trace the drawing's lines as a skeleton graph (OpenCV 5.0, scikit-image 0.26, skan 0.13) from each undecided valve and classify where its branches end (D.6.1), in-process in the worker.
- *Alternatives:* local VLM on a crop with a fixed answer set (would need a local model service and a new ADR); hybrid geometry + VLM agreement; learned topology models (no released weights); nearest-neighbour heuristics.
- *Rationale / trade-offs:* deterministic, explainable, cannot invent equipment, no new service. Scan noise and crossing lines can break traces; such items stay Review (OQ21). If Phase 4 results are not satisfactory, the VLM or hybrid alternative is explored.
- *Validation:* Technical Validation 1; three-approach comparison (G.4.3).
- *Phase 4 result:* **gate D5 failed** — 13 of 48 marked valves were Excluded (gate ≤ 10%) and 1 of 8 rated decisions was correct (gate ≥ 70%); typical errors were "drain end" on continuous lines and "main path" on normally-closed drain branches. Fast (0.3–3.3 s per page). **Status: provisional; no change decided** until the owner's discussion with the course instructor; the method stays the A3 configuration of the three-approach comparison.

**ADR-022 — Render resolution min(native, 300 DPI) and tiled inference (project owner's decision).**
- *Decision:* the canonical page image is rendered at the native scan resolution, capped at 300 DPI and never upscaled. Valve/instrument detection and OCR run on overlapping tiles; major-equipment detection runs on a 150 DPI copy.
- *Alternatives:* fixed 200 DPI (small KKS text about 24 px high, risking OCR); native resolution (A1 pages of 124–175 MP).
- *Rationale / trade-offs:* 3 mm text stays about 35 px high for OCR. A1 pages remain about 70 MP, so time per page (OQ20) and browser display (OQ12) are checked in Phase 4.
- *Validation:* Technical Validation 1 timing on A3 and A1 pages; Phase 4 browser test.
- *Phase 4 result:* confirmed — 0.55–0.76 min per A3 page and 1.27 min per A1 page (9,935 × 7,017 px); the browser handles the full-resolution image (I.1, I.2).

The following ADRs were accepted on 2026-10-27 in Phase 6.

**ADR-023 — supervisord for process management.**
- *Decision:* supervisord starts the API and the worker in order, restarts them whenever they exit, and captures their output. There is one configuration per environment.
- *Alternatives:*
  - macOS launchd: built in and starts at boot, but one plist per process and harder log handling
  - a start script without restart: a worker that exits after a time-out would stay down
  - Docker Compose: the worker cannot use the GPU
- *Rationale / trade-offs:* one small extra tool. It does not start at boot, so `make up` is part of the runbook (F.5).
- *Validation:* the TV2 time-limit design requires a restarting supervisor. The restart after the watchdog's exit is part of the failure tests (G.4.1).

**ADR-024 — PostgreSQL from Homebrew, no containers.**
- *Decision:* PostgreSQL 18 runs as a Homebrew service on `127.0.0.1:5432`, and all processes run directly on macOS.
- *Alternatives:* PostgreSQL in Docker (slightly more reproducible, but adds Docker Desktop's memory and start-up time); everything in containers (the worker cannot use the Apple GPU in Docker on macOS).
- *Rationale / trade-offs:* setup depends on Homebrew, which the clean-checkout procedure documents (F.4).
- *Validation:* TV2 ran on PostgreSQL 18.6 from Homebrew (I.2).

**ADR-025 — Plain HTTP on the local network, reachable only during supervised sessions (project owner's decision).**
- *Decision:* Uvicorn serves HTTP on port 8000. It listens on the Wi-Fi address only during supervised sessions on the university Wi-Fi, and on localhost otherwise. Write requests need a custom header and a matching origin (CSRF check).
- *Alternatives:*
  - HTTPS with a self-signed certificate: encrypted, with a one-time browser warning per device
  - HTTPS with a locally trusted CA: no warning, but a CA install on every device
  - an IP allowlist
  - a private router or hotspot
- *Rationale / trade-offs:* simplest for short supervised sessions. During a session, others on the Wi-Fi could reach the site or read unencrypted traffic. This is an accepted risk (H.3). HTTPS remains a small upgrade.
- *Validation:* Wi-Fi reachability check before the first session (OQ29); CSRF and isolation tests (G.4.1).

**ADR-026 — No backup of session data; database dump before migrations (project owner's decision).**
- *Decision:* session data is not backed up. A database dump is taken before every schema migration and kept for at most 7 days (latest 3).
- *Alternatives:* a nightly backup with 7-day rotation to an external disk. It would survive a disk failure, but it keeps deleted confidential data for up to 7 more days and needs an encrypted disk.
- *Rationale / trade-offs:* a disk failure loses current session work. That is acceptable, because users upload again and the originals are the owner's.
- *Validation:* the restore procedure is tested as part of the rollback check before the first demo release.

**ADR-027 — JSON logs, a metrics sampler and an operator command (project owner's decision).**
- *Decision:* structured JSON log lines, a 10-second resource sampler writing to a local file, job metrics from the database, and `pid-admin metrics` comparing the values with fixed thresholds (H.6).
- *Alternatives:* Prometheus + Grafana (live dashboards and alerts, but two more services); plain-text logs only.
- *Rationale / trade-offs:* no extra services, matching the proposal's "simple and local" monitoring. There are no push alerts; the operator watches the summary during supervised sessions.
- *Validation:* the performance tests (G.4.1) compute p95 from the same request log.

**ADR-028 — GitHub Actions CI with local-only AI tests (project owner's decision).**
- *Decision:* CI runs linting and the non-AI tests with a PostgreSQL service container and synthetic PDFs. Tests that need drawings, models or the GPU run only on the laptop.
- *Alternatives:* local tests only (nothing stops an untested push); AI tests in CI (would require uploading confidential drawings and models).
- *Rationale / trade-offs:* AI behaviour is not checked on every push. It is checked by the release gate (G.2). The repository is private (checked 2026-10-27).
- *Validation:* CI status on every push.

**ADR-029 — JSON experiment records and a release gate with tag-based rollback (project owner's decision).**
- *Decision:* one JSON record per evaluation run in `experiments/`. Releases are tagged `demo-vX.Y` only after the release gate: tests pass; no lower correctly-assisted rate and no higher false-Exclude rate on the held-out set for AI changes; a smoke test; and owner approval. Rollback is the previous tag with its configuration and the database dump.
- *Alternatives:* a local MLflow server (a UI for comparing runs, but one more service); releases without held-out re-evaluation.
- *Rationale / trade-offs:* runs are compared by reading the files rather than in a UI, and AI changes are slower to release, by design.
- *Validation:* TV1 already used this record format. The gate metrics are defined in G.4.2.

---

## B. System Architecture and Component Design

The AI models and algorithms inside component C5 are specified in Section D.

### B.1 Technology Stack

This report states major.minor versions. Exact versions are pinned in `uv.lock` and `package-lock.json` and recorded in Section I.

| Layer | Technology | Version |
|---|---|---|
| Architecture style | Modular monolith: API process + worker process(es) (ADR-001) | – |
| Language | Python, managed with uv (ADR-013) | 3.13 |
| Backend API | FastAPI, Pydantic, served by Uvicorn (ADR-002) | 0.162 / 2.14 / 0.54 |
| Database | PostgreSQL (ADR-003) | 18 |
| Database access | SQLAlchemy, Alembic, psycopg (ADR-014) | 2.1 / 1.20 / 3.3 |
| Job queue | Procrastinate on PostgreSQL (ADR-004) | 3.10 |
| File storage | Local filesystem, UUID paths (ADR-009) | – |
| PDF processing | PyMuPDF: page rendering and annotated export (ADR-010) | 2.0 |
| Frontend | React, TypeScript, Vite (ADR-006) | 19.3 / current major / 8.3 |
| Canvas | react-konva, Konva | 19.3 / 10.9 |
| Server state and routing | TanStack Query, React Router | 5 / 7 |
| Frontend build | Node.js | 24 LTS |
| Valve, fitting and instrument detector | `dimtri009/rfdetr-pid-detector` (RF-DETR Base) with `rfdetr`, on PyTorch with Apple MPS (ADR-016, provisional) | revision `bc41b7c` / 1.11 / 2.14 |
| Major-equipment detector | OWLv2 `google/owlv2-base-patch16-ensemble` with `transformers`, image-guided queries from an example library (ADR-017, provisional; failed Technical Validation 1, decision open) | 5.21 |
| Text | PDF text layer (PyMuPDF); otherwise RapidOCR with PP-OCRv5 mobile models on ONNX Runtime, CPU (ADR-019) | 2.0; 3.10 / 1.31 |
| Image processing and Stage 3 | OpenCV (headless), scikit-image, skan, NumPy (ADR-021) | 5.0 / 0.26 / 0.13 / 2.5 |
| Tag matching | SciPy (ADR-020) | 1.18 |
| Tiling | In-house tiler (used in Technical Validation 1); SAHI not needed | – |
| Logging and metrics | Python `logging` with JSON lines, psutil resource sampler, `pid-admin` (ADR-027, H.6) | – |
| Process management | supervisord (ADR-023); PostgreSQL as a Homebrew service (ADR-024) | – |

### B.2 Components

![Figure 2: Component/container view: C1–C10 with technologies and the labelled interfaces I1–I6.](figures/02_container_component.svg)

*Figure 2. Component/container view: C1–C10 with technologies and the labelled interfaces I1–I6.*

| # | Component | Technology / location | Responsibility | Inputs → Outputs | Depends on | Failure behaviour |
|---|---|---|---|---|---|---|
| C1 | Web UI | React application in the user's browser | Upload; drawing list and status; review canvas (overview and full resolution, add/move/resize boxes, "Not equipment"); item panel (type, KKS, status, rule ID, reason); save for later; approval with warnings; reopen; exports; "Delete my data"; counters | User actions, JSON, page images → REST/JSON requests, uploads | C2 | Shows the API's error message; never holds authoritative state and re-fetches after every change |
| C2 | API server | FastAPI on Uvicorn, process on the host | HTTP entry point containing modules C2.1–C2.7 | HTTP requests with session cookie → JSON, images, files | C3, C6, C7 | 4xx with a clear message for invalid input; unexpected errors logged as 500 while the process keeps running |
| C2.1 | Session module | Inside C2 | Create, validate and renew the session cookie; resolve the session ID | Cookie → session ID | C3 | Invalid or expired token → new empty session |
| C2.2 | Upload and validation | Inside C2 | Validate the single-page PDF, store the original, create its drawing and queue its job; one waiting drawing per session (FR-01, FR-02) | Files → drawings, queued jobs | C3, C7, Procrastinate | Invalid files rejected; nothing partial stored |
| C2.3 | Review service | Inside C2 | Status changes, Manual Add, box edits, "Not equipment", type correction with rule re-suggestion, KKS edits, change log, counters (FR-09 to FR-17, FR-24) | Edits → updated items, change-log entries | C3 | Transaction rolled back; no partial edit |
| C2.4 | Workflow service | Inside C2 | Drawing state machine, approval gate, reopen, retry or manual review of failed drawings (FR-18, FR-19, FR-21) | Actions → state changes, re-queued jobs | C3, Procrastinate | Illegal transition → 409 with the reason |
| C2.5 | Export service | Inside C2, synchronous | Annotated PDF on a copy of the original, CSV of all items, CSV of Include items; outdated marking on reopen (FR-20) | Approved drawing → export files | C3, C7, PyMuPDF | Error message; drawing stays approved; export can be retried |
| C2.6 | Data deletion | Inside C2 | "Delete my data" and deletion of one uploaded file (FR-22); cancels queued jobs | Request → empty session or removed file | C3, C7 | Files deleted after the database commit; leftovers removed by the cleanup task |
| C2.7 | File delivery | Inside C2 | Serve page images and exports after the session check | Resource ID → file | C3, C7 | Other session's or missing file → 404 |
| C3 | Shared domain library | Python package used by C2 and C4 | Data models; session-scoped data access; drawing state machine; rule engine (versioned rules, Stage 1–2 logic, rule IDs and reasons); file-store helper; version registry (FR-25) | Domain calls → domain objects, rule decisions | C6, C7, C8 | Errors raised to the caller |
| C4 | Worker | Procrastinate worker process(es) on the host | Process one drawing: render page images → AI pipeline → rule stages → store items with versions → In review or Failed; 10-minute limit; hourly cleanup task (FR-03, FR-06, FR-08, FR-23) | Job (drawing ID) → items, images, status | C3, C5, C6, C7, C8 | Any error → drawing Failed with a message; Stage 2/3 failure → items stay Review |
| C5 | AI pipeline | Python modules running inside C4 (`ai` dependency group) | Rendering inputs, preprocessing, two detectors and merge, text layer / OCR, KKS parsing, tag association, Stage 3 line tracing, each with a fixed Pydantic output format so models can be swapped (FR-04 to FR-06); intermediate results cached per drawing (Section D) | Canonical page image, 150 DPI copy, PDF page, example library + configuration → detections, text tokens, tag links, context evidence | Local model files (loaded offline), example library, C3, C8 | Step exceptions and time-budget overruns become a controlled failure or Review (D.7) |
| C6 | Database | PostgreSQL 18 on the host | Application data and job-queue tables (schema in Section E) | SQL | – | If unavailable: API returns 503, workers wait |
| C7 | File store | Local filesystem | Original PDFs (never modified), page images, exports; one directory per session | File I/O | – | Disk errors become controlled failures |
| C8 | Configuration and versions | YAML files in Git, `.env` | Thresholds, resolution rule, tiling, stage on/off flags, step time budgets, model identifiers and revisions, example-library manifest hash, rule-set version, limits | – | – | Invalid configuration or a missing model file → the process does not start |
| C9 | Evaluation harness | Offline command-line tool | Runs the AI pipeline and rules on the held-out set; reruns the four stage configurations on the same cached AI results (D.8); metrics (G.4.2) | Evaluation set → metrics, experiment logs | C3, C5, C8 | – |
| C10 | Logging and metrics | JSON log files, metrics file and `pid-admin` on the host (H.6) | Request and job logs, resource samples every 10 s, threshold summary | Events from C2, C4 → logs, metrics | – | – |

### B.3 Communication Paths

| From → To | Mechanism | Synchronous / asynchronous |
|---|---|---|
| Web UI → API | REST/JSON over HTTP on the local network; multipart for uploads | Synchronous |
| Web UI → API (job progress) | Polling about every 2 s while jobs are active | Asynchronous result, synchronous polls |
| API → job queue | Procrastinate `defer` (SQL insert) | Asynchronous hand-off |
| Job queue → worker | Procrastinate fetch (SQL, woken by PostgreSQL LISTEN/NOTIFY) | Asynchronous |
| API, worker → database | SQL via SQLAlchemy and psycopg 3 | Synchronous |
| API, worker → file store | Local file I/O | Synchronous |
| API → rule engine; worker → AI pipeline and rule engine | In-process function calls | Synchronous |

Endpoints, request/response schemas, timeouts, retries and error handling for these paths are defined in Section C. The database schema and file layout are in Section E.

### B.4 Background Processing

- **One job per drawing.** On upload, the API checks each PDF, stores it unchanged, creates one drawing per page and queues one job per drawing in the same database transaction, by deferring each job through the request's own database connection (confirmed in Phase 4, OQ15).
- **Status.** The drawing record is the only status shown to users. The job record is linked to it but internal.
- **Workers.** One worker process (N = 1, set from Phase 4 measurements, OQ5), running one job at a time with models loaded once.
- **Order.** First in, first out. Each session has at most one drawing Queued or Processing (FR-01), so sessions automatically take turns.
- **Limits and failures.** 10 minutes per drawing; exceeded → Failed with "timed out". No automatic retry: the user chooses Retry or manual review (FR-21). A job interrupted by a crash or restart is detected through Procrastinate's worker heartbeat (at worker start and every 10 s) and its drawing is marked Failed (A4; 37 s in Phase 4). The time limit is enforced by a per-drawing watchdog that marks the drawing Failed and ends the worker process, which the process supervisor restarts (OQ10). The process always ends, even if marking the drawing fails (database down or drawing deleted); heartbeat recovery then marks it Failed after the restart.
- **Cleanup.** An hourly worker task deletes sessions inactive for 7 days, with their files (FR-23).
- **Capacity.** At most one page per session is waiting. With the measured 0.55–0.76 min (A3) and 1.27 min (A1) per page, the last of 6 users waits about 4.6 min (A3) or 7.6 min (A1), and the last of 10 users about 12.7 min (A1). These waits are calculated from the measurements (H.2).

### B.5 Session Isolation

- On the first visit, the API creates a random 256-bit token and sends it in an `HttpOnly; SameSite=Lax` cookie. The database stores only its SHA-256 hash. Each visit renews it for 7 days, matching the 7-day data deletion.
- Every user-facing database query goes through a data-access layer that requires the session ID. A request for another session's drawing, item, image or export returns 404.
- Files are stored per session under paths made from server-generated UUIDs; uploaded filenames are stored only as text. Files are delivered only through the API after the session check.
- A worker job carries only the drawing ID; the worker finds the session from the database and writes only inside that session's directory.
- Automated cross-session tests check that one session cannot list, read, change, approve, export, download or delete another session's data (NFR-05).

### B.6 Page Images and Coordinates

- The worker renders each PDF page once into a grayscale PNG. The AI and the review screen use the same image, so a box has the same coordinates everywhere. The resolution is the native scan resolution capped at 300 DPI (ADR-022).
- A smaller overview is also rendered from the PDF for the zoomed-out view; the full-resolution image is loaded when the user zooms in to read symbols and tags.
- Page sizes: the ST drawings are A3; about half of the GT drawings are A1 or larger, scanned at about 400 DPI (D.1). Canonical images are about 17 MP for A3 and about 70 MP for A1.
- At export, box coordinates are converted from pixels to PDF points (points = pixels × 72 ÷ DPI, with a correction for rotated pages), and the marks are drawn on a copy of the original PDF page.
- If the full-resolution image proves too heavy for the browser (OQ12), the fallback is a set of image tiles rendered by PyMuPDF with the same coordinates. Coordinate accuracy is checked in Phase 4 (OQ16).
- *Phase 4 result:* the round trip pixel → PDF point → pixel is accurate to 0.085 px, including a real 90° page and pages rotated 90/180/270° (OQ16). One full-resolution image of up to 98.6 MP stays at ≤ 0.93 GB renderer memory and 88–120 fps in Chrome on the host, so the tile fallback is not needed now and is kept for weaker client machines (OQ12).

## C. Interface and Communication Architecture

This section defines how the components in B.2 communicate. The formal contract is the OpenAPI document that FastAPI publishes at `/api/v1/openapi.json`. The tables below are its design.

### C.1 Interfaces

| ID | Interface | Caller → consumer | Mechanism | Sync / async | Why |
|---|---|---|---|---|---|
| I1 | Web API | C1 Web UI (TanStack Query) → C2 API | REST/JSON over HTTP on the local network; multipart for uploads | Synchronous | Typed contracts, simple to test (ADR-002) |
| I2 | Status polling | C1 → C2 `GET /api/v1/drawings` | REST, about every 2 s while jobs are active | Asynchronous result, synchronous polls | Jobs take minutes; no push channel needed (ADR-007) |
| I3 | Job hand-off | C2 (defer) → C4 worker (fetch) | Procrastinate on PostgreSQL (LISTEN/NOTIFY) | Asynchronous | AI work must never block the API (ADR-004) |
| I4 | Rule engine | C2, C4 → C3 | In-process Python call | Synchronous | One rule set, instant re-suggestion (ADR-011) |
| I5 | AI pipeline | C4 → C5 | In-process call returning a Pydantic `PipelineResult` (D.4) | Synchronous inside the job | No separate model service (ADR-001) |
| I6 | Persistence | C2, C4 → C6, C7 | SQL (SQLAlchemy 2.1, psycopg 3); local file I/O | Synchronous | ADR-003, ADR-009 |

I1 is the only interface that crosses the trust boundary from the user's browser. I3 links the API and worker processes through the database. I4 and I5 are typed function interfaces inside one process, so they have no network timeouts or retries.

### C.2 Common Contract for the Web API

| Aspect | Contract |
|---|---|
| Format | JSON (UTF-8); uploads `multipart/form-data`; images `image/png`; exports PDF or CSV. Pydantic 2.14 models; unknown request fields are rejected. IDs are UUIDs, times ISO 8601 UTC, pages start at 1. Boxes are `[x0, y0, x1, y1]` integers in canonical-image pixels (B.6). |
| Authentication | Anonymous session cookie on every route (ADR-008, B.5). A missing or expired cookie gives a new empty session; each request renews it for 7 days. All users have the same permissions. |
| Authorisation | Every lookup goes through the session-scoped data-access layer. Another session's resource returns **404**, never 403. |
| Error body | `{"error": {"code": "...", "message": "...", "details": {...}}}`, with fixed codes (below) |
| Timeouts | Browser: 30 s per request, 120 s for uploads. API database connections: `statement_timeout` 10 s, `lock_timeout` 3 s. Jobs: 10-minute watchdog (B.4). |
| Retries | The browser retries GET twice (after 1 s and 3 s) on network errors and 503. POST, PATCH and DELETE are never retried automatically. Jobs are never retried automatically (ADR-004). |
| Idempotency | GET is safe. PATCH is idempotent, and setting a field to its current value is not logged. Workflow actions (approve, reopen, retry, export) are idempotent by state: a repeat returns the current state or 409. Uploads and Manual Add are not idempotent, so the UI disables the button while the request is in flight. There are no idempotency keys. |
| Concurrency | Last write wins on items; both edits stay in the change log. Row locks on the drawing make sure no edit lands after the approval check (E.4). The UI re-fetches after every change (FR-16). |
| Versioning | `/api/v1` prefix with additive-only changes (a breaking change becomes `/api/v2`). The UI and API are released together. The CSV layout, the `PipelineResult` format and the database schema are versioned separately (E.6). |

**Error codes:**

| Code | HTTP | When |
|---|---|---|
| `validation_error` | 422 | Bad, missing or unknown field; box outside the image; unknown type; KKS longer than 40 characters; Review set on a user-added item |
| `too_many_files`, `too_many_pages`, `invalid_pdf` | 422 | Upload limits (FR-01): more than one file, more than one page, or an unreadable PDF. `details.file_name` names the file. |
| `upload_in_progress` | 409 | The session already has a drawing Queued or Processing (FR-01) |
| `csrf_rejected` | 403 | A write request without the `X-Requested-With: pid-ui` header or with a foreign `Origin` (H.3) |
| `file_too_large` | 413 | A file over 20 MB or a request over 100 MB |
| `unsupported_file_type` | 415 | The file does not start with `%PDF-` |
| `not_found` | 404 | Missing, or owned by another session |
| `illegal_transition` | 409 | Action not allowed in the drawing's state (`details.current_status`, `allowed_actions`) |
| `approval_blocked` | 409 | Review items remain or an acknowledgement is missing (`details.unresolved_count`, `item_ids`) |
| `no_page_image` | 409 | Manual review requested for a page that was never rendered |
| `busy` | 409 | A row lock was not obtained within 3 s |
| `export_outdated` | 410 | The export file was deleted when the drawing was reopened |
| `database_unavailable` | 503 | PostgreSQL unreachable or a statement timed out |
| `internal_error` | 500 | Unexpected error; logged with a request ID, and the API keeps running |

### C.3 Endpoints (`/api/v1`)

Caller: C1 Web UI. Every endpoint can also return 503 and 500.

| # | Method and path | Module | Request | Success response | Specific errors | Req. |
|---|---|---|---|---|---|---|
| E1 | `POST /files` | C2.2 | One `file`: a single-page PDF; optional `processing` = `ai` (default) or `manual` | 201 `{files: [FileOut]}`, with its one drawing Queued | 413, 415, 422, 409 `upload_in_progress`. A rejected upload stores nothing. | FR-01, FR-02 |
| E2 | `GET /files` | C2.2 | – | 200 `FileOut[]` | – | – |
| E3 | `DELETE /files/{file_id}` | C2.6 | – | 204; queued jobs cancelled, rows and files deleted | 404 | FR-22 |
| E4 | `GET /drawings` | C2.4 | – | 200 `{active, drawings: DrawingSummary[]}`; the UI polls while `active` is true | – | FR-03 |
| E5 | `GET /drawings/{id}` | C2.4 | – | 200 `DrawingDetail` | 404 | FR-16, FR-18, FR-25 |
| E6 | `GET /drawings/{id}/image?level=overview\|full` | C2.7 | – | 200 PNG; `Cache-Control: private`, ETag = SHA-256 | 404, 409 `no_page_image` | B.6 |
| E7 | `POST /drawings/{id}/open` | C2.4 | – | 204; records `review_opened` (study timing) | 404, 409 | A.7 |
| E8 | `GET /drawings/{id}/items` | C2.3 | `?include_hidden=` | 200 `ItemOut[]` | 404 | FR-07 |
| E9 | `POST /drawings/{id}/items` | C2.3 | `{bbox_px, type, status: Include\|Exclude, kks?}` | 201 `ItemOut` (`source = user`) | 404, 409, 422 | FR-10 |
| E10 | `PATCH /items/{id}` | C2.3 | Any of `{status, bbox_px, type, kks, hidden}` | 200 `ItemOut` | 404, 409, 422 | FR-09, FR-11 to FR-14 |
| E11 | `GET /items/{id}/changes` | C2.3 | – | 200 `[{field, old, new, at}]` | 404 | FR-15 |
| E12 | `POST /drawings/{id}/approve` | C2.4 | `{missed_equipment_checked: true, missing_kks_acknowledged}` | 200 `DrawingDetail` (Approved) | 404, 409 `approval_blocked` / `illegal_transition` | FR-18 |
| E13 | `POST /drawings/{id}/reopen` | C2.4 | – | 200 (In review; exports outdated, files deleted) | 404, 409 | FR-19 |
| E14 | `POST /drawings/{id}/retry` | C2.4 | – | 202 (Queued) | 404, 409 | FR-21 |
| E15 | `POST /drawings/{id}/manual-review` | C2.4 | – | 200 (In review, no detected items) | 404, 409 | FR-21 |
| E16 | `POST /drawings/{id}/exports` | C2.5 | `{kind: annotated_pdf\|csv_all\|csv_include}` | 201 `ExportOut`, or 200 with the existing current export of that kind | 404, 409 | FR-20 |
| E17 | `GET /drawings/{id}/exports` | C2.5 | – | 200 `ExportOut[]` (current and outdated) | 404 | FR-19 |
| E18 | `GET /exports/{id}/file` | C2.7 | – | 200 file, `Content-Disposition: attachment` | 404, 410 | FR-20 |
| E19 | `GET /session` | C2.1 | – | 200 `{created_at, expires_at, counters}` | – | FR-24 |
| E20 | `GET /session/study-export` | C2.1 | – | 200 CSV of drawing events and edit times (no names, KKS or boxes) | – | A.7 |
| E21 | `DELETE /session` | C2.6 | – | 204; all data deleted, new empty session | – | FR-22 |
| E22 | `GET /health` | C2 | – | 200, or 503 naming the failing part (database `SELECT 1` within 2 s; worker heartbeat younger than 30 s; F.4) | – | NFR-13 |

**Main response models:**

| Model | Fields |
|---|---|
| `FileOut` | `id`, `name` (metadata only), `size_bytes`, `page_count`, `uploaded_at`, `drawings[]` |
| `DrawingSummary` | `id`, `file_id`, `file_name`, `page_no`, `status`, `error {code, message}`, `counts {include, exclude, review, hidden}`, `updated_at` |
| `DrawingDetail` | `DrawingSummary` + `image {width_px, height_px, render_dpi, overview_scale}`, `allowed_actions[]`, `warnings {include_without_kks, unresolved_review}`, `latest_run {attempt, status, skipped_steps[], versions}`, `exports[]` |
| `ItemOut` | `id`, `source` (detected / user), `type {detected, corrected, effective}`, `bbox {original, user, effective}`, `score`, `kks {ocr, ocr_score, ambiguous, user, effective}`, `tag_bbox`, `status`, `status_source` (system / resuggested / user), `decision {stage, rule_ids, reason, missing_evidence}`, `initial {…}` (never changed), `hidden`, `changed_by_user`, `updated_at` |
| `ExportOut` | `id`, `kind`, `status` (current / outdated), `file_name`, `size_bytes`, `item_count`, `sha256`, `created_at`, `outdated_at`, `download_url` |

**Rules behind the item edits (E10):**
- A `status` change sets `status_source = user`.
- A `type` change keeps the detected type and runs rule Stages 1–2 for the new type in the API, using the item's stored text evidence. The result is applied with `status_source = resuggested`, together with its new rule ID and reason, and the user can change it. Stage 3 is not re-run, so a case that needs context becomes Review.
- `bbox_px` keeps the original box.
- `kks: null` clears the user value and falls back to the OCR value. `kks: ""` (empty string) records that the item has no KKS: the OCR value is kept for traceability but not used, and the effective KKS is empty.

**Manual uploads (`processing=manual`).** The job only renders the page images and stores no AI result. The drawing goes to In review with no detected items, and the reviewer adds every item with Manual Add. This is the manual condition of the review study (G.4.4), and a way to keep working when the AI pipeline is unavailable.
- `hidden` ("Not equipment") hides or restores an item. It also removes user-added items; items are never hard-deleted.

**Approval gate (E12):**
- The drawing is In review.
- No visible item is Review.
- `missed_equipment_checked` is true.
- If any visible Include item has no KKS, `missing_kks_acknowledged` is true.

**Equipment type codes:** `pump`, `tank_vessel`, `heater`, `heat_exchanger`, `filter`, `motor`, `actuated_valve`, `manual_valve`, `check_valve`, `relief_device`, `pipe_fitting`, `field_instrument`, `panel_instrument`, `terminal_box`, `other` (D.6). They are part of the versioned rule set.

**FR-24 counters** (computed when requested):

| Counter | Definition |
|---|---|
| Exclude→Include corrections | Per drawing, per session and per initial rule |
| Review rate | Detected items initially Review ÷ detected items |
| Correction rate | Detected items whose status differs from the initial status ÷ detected items |

**Exports (per drawing):**
- **Annotated PDF:** a copy of the original page with one-colour marks around each visible Include item and its tag (FR-20). Pixels are converted to PDF points as in B.6.
- **CSV layout v1:** `file_name, page_no, type, kks, status, x0_pt, y0_pt, x1_pt, y1_pt`, containing the final status only. `csv_all` lists all visible items, and `csv_include` lists only Include items. Hidden items never appear in an export.

### C.4 Request and Response Examples

The examples use fictional names and codes.

**Type correction with rule re-suggestion (E10):**

```http
PATCH /api/v1/items/a3f19c42-6e0b-4d8a-9f15-2c7b8e1d0a64 HTTP/1.1
Cookie: pid_session=…
Content-Type: application/json

{"type": "actuated_valve"}
```

```json
HTTP/1.1 200 OK
{"id": "a3f19c42-6e0b-4d8a-9f15-2c7b8e1d0a64", "source": "detected",
 "type": {"detected": "manual_valve", "corrected": "actuated_valve", "effective": "actuated_valve"},
 "bbox": {"original": [2210, 1408, 2268, 1450], "user": null, "effective": [2210, 1408, 2268, 1450]},
 "score": 0.82,
 "kks": {"ocr": "10LAB20AA101", "ocr_score": 0.91, "ambiguous": false, "user": null, "effective": "10LAB20AA101"},
 "tag_bbox": [2190, 1460, 2330, 1488],
 "status": "Include", "status_source": "resuggested",
 "decision": {"stage": 1, "rule_ids": ["R05"], "reason": "Actuated valve: included by type", "missing_evidence": []},
 "initial": {"status": "Review", "stage": 3, "rule_ids": ["R22"],
             "reason": "Valve function could not be established", "missing_evidence": ["line connection"]},
 "hidden": false, "changed_by_user": true, "updated_at": "2026-11-10T09:21:05Z"}
```

**Approval blocked (E12):**

```json
HTTP/1.1 409 Conflict
{"error": {"code": "approval_blocked",
           "message": "3 items are still Review. Resolve them before approval.",
           "details": {"unresolved_count": 3,
                       "item_ids": ["a3f19c42-…", "c81e07b5-…", "f0d2a6e9-…"],
                       "missing_acknowledgements": []}}}
```

**Rejected upload (E1):**

```json
HTTP/1.1 415 Unsupported Media Type
{"error": {"code": "unsupported_file_type",
           "message": "P-102.png is not a PDF. Only PDF files are accepted. Nothing was uploaded.",
           "details": {"file_name": "P-102.png"}}}
```


### C.5 Job Interface (I3)

| Task | Arguments | Queue | Scheduling | Time limit | Retry |
|---|---|---|---|---|---|
| `process_drawing` | `drawing_id` only; the worker reads everything else from the database | `drawings` | First in, first out; at most one per session (B.4) | 10 min, watchdog | None |
| `recover_stalled` | – | `maintenance` | Every 10 s; one at a time (queueing lock) | – | – |
| `cleanup_expired_sessions` | – | `maintenance` | Hourly; one at a time | – | – |

| Procrastinate job status | Drawing status |
|---|---|
| `todo` | Queued |
| `doing` | Processing |
| `succeeded` | In review (also when Stage 2 or 3 was skipped and its items stay Review, FR-08) |
| `failed` | Failed (exception, watchdog time-out, or a stalled job closed by heartbeat recovery) |
| `cancelled` | The drawing was deleted while queued |

Users see only drawing states. The drawing row is the source of truth.

### C.6 Drawing Workflow and States

*Amends A.3 (Phase 5):*
- "Uploaded" is not stored as a state: a drawing and its job are created in one transaction, so a drawing starts as Queued.
- "Saved for later" is not a separate state: a drawing stays In review, and every edit is saved immediately.
- "Reopen" is an action that returns the drawing to In review.

| From | Action | To | Actor | Guard and side effects |
|---|---|---|---|---|
| – | Upload (E1) | Queued | API | All files valid; job deferred in the same transaction |
| Queued | Job starts | Processing | Worker | Only if the drawing still exists and is Queued |
| Processing | Pipeline done | In review | Worker | Items stored with versions (FR-25); with `processing=manual`, render only and no items |
| Processing | Exception, time-out or worker crash | Failed | Worker / recovery task | Error code and message |
| Failed | Retry (E14) | Queued | API | New job and run attempt |
| Failed | Manual review (E15) | In review | API | Page image must exist; no detected items |
| In review | Edit (E9, E10) | In review | API | Change log |
| In review | Approve (E12) | Approved | API | Approval gate (C.3) |
| Approved | First export (E16) | Exported | API | Export record |
| Approved, Exported | Reopen (E13) | In review | API | Exports marked outdated and their files deleted |
| Any | Delete file or session (E3, E21), 7-day cleanup | Removed | API / worker | Queued job cancelled; a running job discards its result |

Items can be edited only In review. Any other action gives 409 `illegal_transition` with the allowed actions.

**Item status:**
- A detected item keeps its initial decision unchanged (`initial`).
- The current `status` and `status_source` (system, resuggested or user) are stored next to it.
- A user-added item is Include or Exclude only (A.9, A3).
- A hidden item is left out of the counts, the approval gate, the drawing overlay and the exports.

### C.7 Interface Failure Handling

Figure 4 (in C.8) shows these failures as a sequence.

| Failure | Behaviour | Evidence |
|---|---|---|
| Invalid upload | 413/415/422; nothing stored | TV2 |
| Pipeline exception | Drawing Failed; no automatic retry; the user retries or reviews manually | TV2 |
| Step hangs | Watchdog marks the drawing Failed and always ends the worker, even if the database is down; the supervisor restarts it | TV2 (9.79 s for a 10 s limit; exit with the database down tested after the review, I.2) |
| Worker crash | Heartbeat recovery marks the drawing Failed after restart | TV2 (37 s) |
| Stage 2 or 3 fails or runs out of time | Job succeeds; affected items stay Review with a reason | D.7 |
| Approval with Review items | 409 `approval_blocked` with the item IDs | Design |
| Another session's resource | 404 | TV2 |
| Database down | API 503; the browser retries GETs twice, then shows the message; the worker waits and reconnects | TV2 |
| Deletion during processing | Queued job cancelled; a running job finds its drawing gone and discards its result | Design |

### C.8 End-to-End Interaction

![Figure 3: Sequence diagram of the primary end-to-end use case.](figures/03_sequence_main.svg)

*Figure 3. Sequence diagram of the primary end-to-end use case.*

![Figure 4: Sequence diagram of the failure scenarios and their recovery.](figures/04_sequence_failures.svg)

*Figure 4. Sequence diagram of the failure scenarios and their recovery.*

1. The user uploads PDFs (E1). The API validates all files, stores the originals, and in one transaction creates the drawings and defers their jobs.
2. The browser polls E4 about every 2 s.
3. The worker takes a job (I3) and:
   - renders the page and records the images,
   - runs the AI pipeline (I5) and the rule stages (I4),
   - writes the `PipelineResult` file,
   - stores the items, and the drawing becomes In review.
4. Polling shows In review with `active = false`, so polling stops.
5. The user opens the review screen (E7, E5, E6, E8) and edits items (E9, E10). The UI re-fetches after each change.
6. The user approves (E12), creates exports (E16) and downloads them (E18).

The failure branches are listed in C.7.

## D. AI/ML Technical Architecture

The AI pipeline is component C5. It runs in-process inside the worker (C4), one drawing per job, with models loaded once per worker (ADR-005). No model is trained (ADR-015). All model choices were **provisional until Technical Validation 1**; its results are summarised in D.11 and reported in Section I.1. Values marked *estimate* are not measurements.

### D.1 Input Characteristics

A read-only metadata scan of the original drawings (2026-10-26) found:

| Group | Page size | Native scan resolution |
|---|---|---|
| ST drawings (all but one) | A3 landscape (1191 × 842 pt) | 300 DPI (4,963 × 3,509 px) |
| About 12 GT drawings | A3 / A4 and long A3-height sheets | 300 DPI |
| About 17 GT drawings | A1 or extended A1 (2,384–3,371 × 1,684 pt) | About 400 DPI (13,246–18,727 × 9,356 px) |
| About 6 GT drawings | A1 at 200 DPI; small pages at 123–150 DPI; one very large sheet at 96 DPI | 96–200 DPI |
| About 11 drawings | No embedded scan identified (probably vector content); checked in Phase 4 | – |

Several PDFs contain a text layer; its quality is checked in Phase 4 (OQ22). *Phase 4:* none of the five test drawings had a usable text layer (0–27 words per page). The metadata scan's DPI also misread pages whose scan is placed rotated (for example G1 is 300 DPI, not 425); the corrected inventory is in Technical Validation 1.

### D.2 Model Selection and Class Coverage

| Candidate | Major equipment (pump, tank, heater, heat exchanger) | Valves | Instruments | Fittings | Usable without training | Decision |
|---|---|---|---|---|---|---|
| `dimtri009/rfdetr-pid-detector` (RF-DETR Base, 32 classes, Apache-2.0) | None | 10 types | Field, panel, aux panel | Blinds, reducer, flange | Yes | **Selected** for valves, fittings, instruments (ADR-016) |
| OWLv2 one-shot (Apache-2.0) | Any type with example crops | – | – | – | Yes | **Selected** for major equipment (ADR-017); failed Technical Validation 1 (D.11) |
| Template matching (OpenCV) | Any type with example crops | – | – | – | Yes | Compared in Technical Validation 1 |
| Local VLM grounding (Qwen3.5-9B / Qwen3-VL) | By prompt | – | – | – | Yes | Probe in Technical Validation 1 only (ADR-018) |
| `DanielCerda/pid_yolov8`; Roboflow RF-DETR Small model | Pump only; heat exchanger only | 4–6 types | DCS, tag (Roboflow) | None | Partly | Rejected: too narrow |
| Relationformer / DTRT (P&ID topology models) | Coarse classes | – | – | – | No released weights | Rejected |

No public pretrained P&ID detector covers both major equipment and valves/instruments, which confirms the professor's observation. A local VLM alone was rejected as the primary approach (ADR-018): in the published OmniSch 2026 schematic benchmark, every VLM had symbol box IoU below 0.3% and Qwen3-VL-8B scored about 0 on connectivity, a VLM gives no per-item score, its decisions would not be traceable to rule IDs (FR-07), and A1 pages would need hundreds of VLM calls.

### D.3 Execution Pipeline

![Figure 5: AI execution: preprocessing, models and algorithms, validation, output and fallback paths. Red boxes are provisional parts whose Phase 4 validation gate failed.](figures/05_ai_execution.svg)

*Figure 5. AI execution: preprocessing, models and algorithms, validation, output and fallback paths. Red boxes are provisional parts whose Phase 4 validation gate failed.*

```text
PDF page (original, never modified)
 1. Render (PyMuPDF): canonical grayscale PNG at min(native, 300) DPI; 150 DPI copy; overview
 2. Preprocess: 3-channel copies for detectors; binarised copy for Stage 3 only
 3. Detect: 3a RF-DETR on 1280 px tiles (20% overlap) of the canonical image
            3b OWLv2 image-guided queries (example library) on 960 px tiles of the 150 DPI copy
            3c merge: canonical pixels, per-class NMS, cross-detector type conflicts
 4. Text: PDF text layer if usable, else PP-OCRv5 mobile models through RapidOCR on tiles (0° and 90° passes), de-duplicate, merge split tags
 5. KKS parsing and validation
 6. Tag association (global one-to-one matching)
 7. Confidence gate: low score or unmapped class → Review
 8. Stage 1: type rules         ┐
 9. Stage 2: type + text rules  ├ only items still Review move on (FR-06)
10. Stage 3: line tracing       ┘
11. PipelineResult with versions → stored by C4 → drawing "In review"
```

| Step | Time budget (provisional) | If exceeded or failed |
|---|---|---|
| 1–2 Render and preprocess | 1 min | Drawing Failed |
| 3 Detection | 3 min | Drawing Failed ("detection timed out") |
| 4–6 Text, KKS, association | 3 min | Stage 2 skipped; items stay Review ("text not available") |
| 7–9 Gate, Stages 1–2 | 0.5 min | Treated as an error |
| 10 Stage 3 | 2 min | Items stay Review ("context not available") |

The budgets fit inside the 10-minute job limit (ADR-004). The NFR-03 target of at most 3 minutes per page remains the goal.

### D.4 Models, Versions, Runtime and Formats

| Role | Model / algorithm | Version / revision | Runtime | Input → output |
|---|---|---|---|---|
| Valve, fitting, instrument detection | `dimtri009/rfdetr-pid-detector` (RF-DETR Base, EMA checkpoint, 128 MB) | Hugging Face `bc41b7c`; `rfdetr` 1.11 | PyTorch 2.14, Apple MPS with CPU fallback | 3-channel tile → boxes, class ID, score |
| Major-equipment detection | OWLv2 `google/owlv2-base-patch16-ensemble`, image-guided | Revision `cfd3195` (pinned); `transformers` 5.21 | PyTorch 2.14, MPS | 960 px tile + example crop → boxes, similarity score |
| Example library | 24 crops (pump 5, motor 4, tank 4, filter 5, heater 3, heat exchanger 3) from the unmarked drawings, chosen by the AI assistant with the owner's permission | `exemplars_v1-e463b403e316` | – | – |
| Text layer | PyMuPDF `get_text("words")` | 2.0 | CPU | PDF page → words with boxes |
| OCR | PP-OCRv5 mobile detection and recognition through RapidOCR (ONNX) | RapidOCR 3.10, ONNX Runtime 1.31 | CPU | Tile (0° and 90°) → polygons, text, score |
| OCR fallback | PP-OCRv5 server models through RapidOCR (slower: up to 323 s on an A1 page) | As above | CPU | As above |
| Tag association | Hungarian matching | SciPy 1.18 | CPU | Cost matrix → links |
| Stage 3 | Skeleton-graph line tracing | OpenCV 5.0, scikit-image 0.26, skan 0.13 | CPU | Binarised page + item boxes → branch evidence |

Model weights are downloaded once and loaded offline; nothing is fetched while drawings are processed (NFR-07). Each model is recorded by repository ID, revision and file SHA-256.

**Internal output formats** (Pydantic; coordinates are canonical-image pixels `[x0, y0, x1, y1]`; database tables in Section E):

| Model | Fields |
|---|---|
| `Detection` | `det_id`, `source` (rfdetr / owlv2), `raw_class`, `project_type`, `bbox_px`, `score`, `conflict` |
| `TextToken` | `token_id`, `text`, `polygon_px`, `bbox_px`, `score`, `source` (pdf_text / ocr), `rotation`, `kks` (parsed fields or null) |
| `TagLink` | `item_id`, `token_id`, `cost`, `ambiguous`, `kind` (kks / instrument_code) |
| `ContextEvidence` | `item_id`, `snapped`, `branches` [{`end_type`: instrument / dashed_line / open_end / vent_drain / equipment / main_line / unknown, `length_px`, `end_item_id`}] |
| `StageDecision` | `item_id`, `status`, `stage`, `rule_ids`, `reason`, `missing_evidence` |
| `PipelineResult` | `drawing_id`, `render_dpi`, `items`, `timings`, `skipped_steps`, `versions` {detector, OWLv2, example library, OCR, rule set, configuration, pipeline code} with SHA-256 (FR-25, NFR-10) |

Example item:

```json
{
  "item_id": "a3f1…",
  "detection": {"source": "rfdetr", "raw_class": "Gate_Valve", "project_type": "manual_valve",
                "bbox_px": [2210, 1408, 2268, 1450], "score": 0.82},
  "tag": {"text": "10LAB20AA101", "source": "ocr", "score": 0.91, "ambiguous": false},
  "decision": {"status": "Exclude", "stage": 3, "rule_ids": ["R06"],
               "reason": "Both branches end at an instrument bubble", "missing_evidence": []},
  "evidence": {"branches": [{"end_type": "instrument", "length_px": 140},
                            {"end_type": "instrument", "length_px": 95}]}
}
```

### D.5 Thresholds and Post-Processing

Starting values, part of the versioned configuration (C8), tuned only on the 13 rule-development pairs and never on the held-out set:

| Threshold | Starting value | Effect |
|---|---|---|
| Detector keep / accept | 0.30 / 0.60 | Below 0.30 discarded; 0.30–0.60 → Review ("low confidence"); ≥ 0.60 → rules |
| OWLv2 similarity | Per class, from the example library | Below → discarded |
| NMS IoU; cross-detector conflict IoU | 0.5; 0.5 | Duplicates removed; different types overlapping → one item, Review (R23) |
| OCR score used by rules; stored as candidate | 0.80; 0.50 | Below 0.80 not used by Stage 2; 0.50–0.80 shown to the user only |
| Usable text layer | ≥ 20 words in the drawing area (*Phase 4:* would misfire on a 27-word page; to be replaced by a KKS-based rule) | Otherwise OCR |
| Association maximum distance; ambiguity margin | 3 × symbol diagonal; 15% | Beyond → no link; second-best within margin → no automatic KKS |
| Stage 3 snap distance | 0.5 × symbol diagonal | Not connected → Review |

**KKS handling.** Text is checked against the KKS structure (total plant, system code, equipment-unit code, component code) with position-based correction of common OCR confusions (O↔0, I↔1, S↔5, B↔8). The exact pattern is taken from the company's tags (OQ18). The KKS never decides type or scope on its own; a KKS whose equipment-unit code contradicts the detected type sends the item to Review (R23).

### D.6 Class Mapping and Progressive Stages

| Detector class(es) | Project type | Rule (A.5) |
|---|---|---|
| Gate, ball, globe, butterfly, plug, diaphragm, needle, rotary valves | Manual valve | R04/R06/R07/R09 → Stage 3 |
| Control valve | Actuated valve | R05: Include |
| Check valve | Check valve | R27: Review (Engineer) |
| Blinds, reducer, flange/nozzle | Pipe fitting | R12: Exclude (record kept) |
| Instrument (field) | Field instrument | R03 / R24 via Stage 2 |
| Instrument (panel, aux panel) | Panel instrument | Review; R01 Exclude only if confirmed DCS/logic |
| Box | Terminal box | R25: Review (Engineer) |
| Rupture disk | Relief/safety device | R11: Review (Engineer) |
| Sight glass | Not in rule table | R22: Review |
| Pipe insulation/tracing, flow arrow | Not equipment | No item |
| OWLv2: pump, tank/vessel, heater, heat exchanger/cooler | Major equipment | R02: Include |
| OWLv2: filter/strainer/purifier | Filter | R26 via Stage 2 |
| OWLv2: motor/driver | Motor | R28: Review (Engineer) |

Types with no detector (other relief/safety valves, solenoid and motor-operated valves, off-page connectors) are added with Manual Add or need no record (R16/R17).

| Stage | Evidence | Rules decided |
|---|---|---|
| 1. Type | Project type, score | R02, R05 Include; R12 Exclude; R16/R17 no record; R01 only for confirmed DCS symbols; all instruments and everything else Review |
| 2. Type + nearby text | Linked text (score ≥ 0.80) | **Conflict checks on every item, including Stage 1 decisions:** "not installed"/"optional" text (R20/R31) or a KKS–type conflict (R23) → Review. **Items still Review:** R03 Include (field codes such as PT, LT, TT, FT); R24 Review (controller, alarm, switch codes); R20/R31 "not installed" → Exclude; R26 Include if text confirms an operating unit; R23 Review on KKS–type conflict |
| 3. Context | Line-tracing evidence | R04 Include; R06 Exclude; R07 Exclude; R08/R10 Include only if the role is established; otherwise Review |
| Engineer | – | R11, R23, R25, R27, R28, R29, R30: always Review |

**Instrument handling (owner's decision, 2026-10-26).** Instrument symbols stay Review at Stage 1, because a Stage 1 Include could never be moved to Review by a controller code read at Stage 2 (FR-06). Stage 2 decides from the code in the bubble.

**Rule precedence.** No stage ever turns an Include into an Exclude or the reverse on its own. Stage 2's conflict checks are the only rules that act on items already decided at Stage 1, and they can only send an item to Review. For example, a pump (R02, Include at Stage 1) with "NOT INSTALLED" next to it becomes Review with the reason "not-installed text conflicts with the type rule", and the user decides. For items still in Review, "not installed" text gives Exclude (R20/R31) as in A.5.

#### D.6.1 Stage 3: geometric line tracing (provisional)

1. Mask out all detected symbol and text boxes from the binarised page so only lines remain.
2. Thin the lines (scikit-image) and build a graph of junctions, endpoints and branches (skan); drop very short noise branches.
3. Measure stroke continuity and width along branches: regular gaps → dashed signal line; thicker strokes → candidate main process line.
4. Snap each undecided valve to the graph at its box edges.
5. From each side, follow the branch outward, passing through other symbol boxes, until an instrument bubble, equipment, open end, vent/drain symbol, main line junction or maximum length.
6. Classify: both sides lead only to instruments or dashed lines → Exclude (R06); one side ends at an open end, vent or drain → Exclude (R07); on a continuous line between equipment or main lines → Include (R04); otherwise Review.

The method is deterministic, explainable and cannot invent equipment. Published classical pipelines report about 88–96% line recall/precision on P&IDs but only 65% on noisy scans, so reliability on the company drawings is tested in Phase 4 (OQ21). If unsatisfactory, a local VLM answering only from {main path, instrument branch, drain/vent end, Review}, or a hybrid accepting the VLM only when it agrees with the geometry, is explored under a new ADR.

*Phase 4 result:* the method failed its gate (D.11); the next step is decided by the owner after the discussion with the course instructor.

**Untrusted text and AI output.** Text from drawings is matched only against fixed patterns and never interpreted as instructions. No AI step can create rules. Every AI output is validated against its schema; invalid output is treated as a failure of that step.

### D.7 Fallback Behaviour and Human Correction

| Situation | Behaviour | Human correction |
|---|---|---|
| Model file missing or fails to load | Worker refuses to start | Operator fixes setup |
| Exception or time-out in rendering or detection | Drawing Failed with a message | Retry or manual review (FR-21) |
| Missed equipment | – | Manual Add (FR-10); approval asks "I checked the drawing for missed equipment" |
| False detection | – | "Not equipment" (FR-12) |
| Wrong type | – | Type correction; rules re-suggest a status (FR-13) |
| Low score, or class not mapped | Review (R22) | User decides or sets the type |
| Detectors disagree on type | Review (R23) | User sets the type |
| OCR fails or exceeds its budget | Stage 2 skipped; items stay Review; job completes | Manual KKS entry (FR-14) |
| Low OCR score, invalid KKS or ambiguous link | No automatic KKS; candidate kept | User confirms or types the KKS |
| Stage 3 fails, exceeds its budget, or valve not connected | Items stay Review; job completes (FR-08) | User decides |
| Invalid output from any step | Treated as a failure of that step | – |

Every skipped step is recorded in `PipelineResult.skipped_steps`, so the reason appears with each affected item (FR-07).

### D.8 Support for the Three-Approach Comparison

Stage on/off flags in the configuration (C8) let the evaluation harness (C9) run four configurations on the **same cached detections, text and links**:

| Configuration | Stages | Shows |
|---|---|---|
| A1 Type-only | 1 | What equipment type alone decides |
| A2 Rules + nearby text | 1 + 2 | Added value of text |
| A3 Context-aware | 1 + 3 | Added value of context, without text |
| P Final system | 1 + 2 + 3 | The deployed progressive pipeline |

Cases needing context are the R04/R06/R07/R09 manual-valve rows and the R08/R10 drain, bypass and recirculation rows. Metrics and the evaluation protocol are defined in G.4.2–G.4.3.

### D.9 Data Use

| Set | Drawings | Use | Never used for |
|---|---|---|---|
| Pairs whose annotated copy has no marks (2 GT + 9 ST) | 11 | Example crops; Phase 4 test drawings | Evaluation |
| Rule-development pairs (3 GT + 10 ST) | 13 | Rule regression tests; threshold tuning; Technical Validation 1 test drawings (owner's decision) | Held-out results |
| Remaining marked pairs (39 GT + 6 ST) | 45 | Held-out evaluation only | Tuning, example crops, thresholds |

*Phase 4 note:* the owner first counted 13 unmarked pairs. The inventory script found that 2 of the GT pairs do have marks, so 11 pairs are unmarked and 45 are held out (`Technical_Validation_1/results/inventory.json`). The example library was taken from the 11 unmarked pairs. Technical Validation 1 used five rule-development pairs because their marks give a reference.

Example crops are confidential: they stay in the local data directory, and only their manifest (class, source drawing, box, DPI, SHA-256) is kept in Git. A change of the example library is versioned and evaluated like a model change.

### D.10 Resources and Runtime (measured in Phase 4)

The measured values (one process, models loaded once, RapidOCR mobile) replace the Phase 3 estimates:

| Item | Measured |
|---|---|
| Model loading | 10.8 s; 1.1 GB after loading |
| Peak memory per worker | 4.4 GB (limit 24 GB, NFR-12) |
| A3 page at 300 DPI (17 MP), full pipeline* | 0.55–0.76 min (render 0.1–0.2 s, RF-DETR 0.5–0.9 s, OWLv2 5.4–5.9 s, OCR 26–39 s, Stage 3 0.3–0.6 s) |
| A1 page at 300 DPI (70 MP), full pipeline* | 1.27 min (OCR 52.5 s, OWLv2 18.1 s, Stage 3 3.3 s) |

\* Rendering, both detectors, OCR and Stage 3. KKS parsing, tag association and rule Stages 1–2 were not part of the timing run. They are pure-Python steps with a 0.5-minute budget (D.3), so the measured totals cover the heavy steps, not every step.
| Two workers in parallel | 1.58–1.67 × slower per page → one worker (ADR-005) |
| RF-DETR on MPS vs CPU | 0.4–1.9 s vs 2.2–9.0 s per page |

OCR is the largest part of the time. No model server is needed, and ADR-001 is unchanged.

### D.11 Validation of the AI Choices (Phase 4)

Technical Validation 1 tested the AI choices on five rule-development drawings (GT A3 rotated, GT A1 at 400 DPI, three ST A3), with the marks of the annotated copies as the reference and preregistered pass/fail gates. Full results are in Section I.1.

| Choice | Gate | Outcome |
|---|---|---|
| `dimtri009` RF-DETR (ADR-016) | D1 | Failed narrowly (recall 0.484; precision 0.622) |
| OWLv2 + example library (ADR-017); template matching | D2 | Failed (precision ≈ 0 and 0.021) |
| VLM not primary (ADR-018) | D3 | Confirmed (VLM precision 0.064) |
| OCR (ADR-019) | D4 | Failed on coverage (0.567); time passes with RapidOCR mobile, which replaced PaddleOCR |
| Stage 3 line tracing (ADR-021) | D5 | Failed (27% of marked valves Excluded) |
| Time, memory, environment, coordinates | T, M, E, C | Passed; one worker |

The owner decided on 2026-10-27 to run no further experiments before submission. ADR-016, ADR-017 and ADR-021 stay provisional with their measured results, to be revisited after discussion with the course instructor. Until then, the human-correction design (Manual Add, Review, type and KKS correction, approval check) is what covers missed or wrong AI output (D.7). Before release, every change of model, example library, threshold or rule set is evaluated on the held-out set (G.2, G.4.2).

## E. Data and Storage Architecture

PostgreSQL 18 (ADR-003) holds all structured data and the job queue. The local file store (ADR-009) holds every file.

### E.1 Data Categories

| Category | Contents | Location | Written by → read by |
|---|---|---|---|
| **Raw** | Uploaded PDFs, never modified | `<data_root>/sessions/<session_id>/originals/<file_id>.pdf` | API → worker, export |
| **Processed** | Canonical PNG, overview PNG, one `PipelineResult` JSON per run (detections, text tokens, tag links, Stage 3 evidence, timings, versions) | `<data_root>/sessions/<session_id>/processed/<drawing_id>/` | Worker → API (images); same format as the evaluation harness |
| **Operational** | Sessions, files, drawings, runs, items, change log, events, export records, version sets | PostgreSQL | API, worker → API |
| **Output** | Annotated PDFs and CSVs | `<data_root>/sessions/<session_id>/exports/<export_id>.<pdf\|csv>` | API → user |
| **Reference** | Model weights, exemplar crops, rule set, configuration | Model and exemplar folders outside `<data_root>` (not in Git); rules, configuration and the exemplar manifest in Git (C8) | Operator → worker, API |
| **Evaluation** | Rule-development and held-out drawing pairs, reference marks, metrics | An evaluation folder outside `<data_root>`, never uploaded through the UI; only metrics in Git | Operator → C9 |
| **Training** | None: no model is trained or fine-tuned (ADR-015) | – | – |

The root paths and their environment variables are set in F.3.

### E.2 Data Flow

![Figure 6: Data flow: sources, validation, transformations, stores, outputs and deletion.](figures/06_data_flow.svg)

*Figure 6. Data flow: sources, validation, transformations, stores, outputs and deletion.*

| Step | Transformation and validation | Store |
|---|---|---|
| 1. Upload | One file, ≤ 20 MB, `%PDF-` signature, opens in PyMuPDF, exactly one page, no other drawing of the session Queued or Processing | Temporary file |
| 2. Store raw | Saved once under a UUID name; SHA-256 and size recorded | Raw |
| 3. Render | PyMuPDF at min(native, 300) DPI: grayscale canonical PNG and overview (B.6, ADR-022). The image paths are recorded immediately, so a later failure can still be reviewed manually. | Processed |
| 4. AI pipeline | Detection, OCR, KKS parsing, tag association, Stages 1–3 (D.3); every output checked by its Pydantic schema | Memory |
| 5. Result | `PipelineResult` written with `schema_version` and versions; SHA-256 recorded | Processed |
| 6. Items | One `item` row per detection, with its initial decision | Operational |
| 7. Review | User edits validated (C.2); one change-log row per changed field | Operational |
| 8. Approval | Gate check (C.3) | Operational |
| 9. Export | Pixel → PDF point; Include items marked; CSV layout v1 | Output |
| 10. Retrieval | Images and exports served only through session-checked endpoints (E6, E18), never by file path | – |

### E.3 Logical Data Model

![Figure 7: Logical data model (entity-relationship) with keys and cardinalities.](figures/07_er_model.svg)

*Figure 7. Logical data model (entity-relationship) with keys and cardinalities.*

**Relationships.** All foreign keys cascade from `user_session` downwards, so deleting a session row removes everything it owns.

| Parent → child | Cardinality | On parent delete |
|---|---|---|
| `user_session` → `source_file` → `drawing` | 1–N, 1–N (one drawing per page) | Cascade |
| `user_session` → `drawing` (`session_id` stored again for scoped queries) | 1–N | Cascade |
| `drawing` → `pipeline_run` | 1–N (one per attempt) | Cascade |
| `version_set` → `pipeline_run` | 1–N | Restrict (version sets are kept) |
| `drawing` → `item` → `change_log` | 1–N, 1–N | Cascade |
| `pipeline_run` → `item` | 1–N (null for user-added items) | Set null |
| `drawing` → `drawing_event`, `export` | 1–N | Cascade |
| `drawing.latest_run_id` → `pipeline_run` | N–1 | Set null |
| `drawing.job_id` → Procrastinate job | N–1, no foreign key (library-owned table) | – |

**Tables.** Conventions:
- UUID primary keys and `timestamptz` timestamps.
- Status fields are `text` with CHECK constraints.
- Boxes are `integer[4]`.

| Table | Main columns | Keys, constraints and indexes |
|---|---|---|
| `user_session` | `id`, `token_hash` (SHA-256 of the cookie token), `created_at`, `last_activity` | UNIQUE `token_hash`; index `last_activity` (cleanup) |
| `source_file` | `id`, `session_id`, `original_name` (metadata only), `stored_path`, `sha256`, `size_bytes`, `page_count`, `uploaded_at` | Index `session_id` |
| `drawing` | `id`, `session_id`, `file_id`, `page_no`, `status`, `error_code`, `error_message`, `processing_mode` (`ai` / `manual`), `job_id`, `render_dpi`, `width_px`, `height_px`, image paths and hashes, `overview_scale`, `latest_run_id`, `created_at`, `updated_at` | CHECK `status` in the six states; CHECK `processing_mode`; UNIQUE (`file_id`, `page_no`); index (`session_id`, `status`) for polling; index `job_id` for stalled-job recovery |
| `version_set` | `detector`, `major_detector`, `exemplars`, `ocr`, `rule_set`, `config`, `pipeline_code` (each `identifier@revision#sha256`), `set_hash` | UNIQUE `set_hash`; shared by runs with identical versions |
| `pipeline_run` | `id`, `drawing_id`, `attempt`, `version_set_id`, `status` (running / succeeded / failed), `started_at`, `finished_at`, `timings`, `skipped_steps` (jsonb), `error`, `result_path`, `result_sha256` | UNIQUE (`drawing_id`, `attempt`) |
| `item` | `id`, `drawing_id`, `pipeline_run_id`, `source`, `detected_type`, `corrected_type`, `score`, `bbox_original`, `bbox_user`, `kks_ocr`, `kks_ocr_score`, `kks_ambiguous`, `kks_user` (empty string = explicitly no KKS), `tag_bbox`, `text_evidence` (jsonb, used to re-suggest), `initial_status`, `initial_stage`, `initial_rule_ids`, `initial_reason`, `initial_missing_evidence`, `status`, `status_source`, `stage`, `rule_ids`, `reason`, `missing_evidence`, `rule_set_version`, `hidden`, `changed_by_user`, timestamps | CHECK user-added items are never Review; CHECK detected items have an original box and an initial status; partial index (`drawing_id`, `status`) WHERE NOT `hidden` (approval gate, counts) |
| `change_log` | `id`, `item_id`, `drawing_id`, `field` (created / status / bbox / type / kks / hidden), `old_value`, `new_value` (jsonb), `at` | Index `item_id`; index (`drawing_id`, `at`) for counters and study timing |
| `drawing_event` | `id`, `drawing_id`, `kind` (queued, processing_started, failed, retried, manual_review, review_opened, approved, reopened, exported), `details` (jsonb: acknowledgements, error code), `at` | Index (`drawing_id`, `at`) |
| `export` | `id`, `drawing_id`, `kind`, `status` (current / outdated), `file_path` (null once outdated), `file_name`, `sha256`, `size_bytes`, `item_count`, `csv_layout_version`, `created_at`, `outdated_at` | UNIQUE (`drawing_id`, `kind`) WHERE `status = 'current'` |
| `procrastinate_*` | Job queue tables, created by the library's schema scripts as an Alembic revision | Never written directly by the application |

The tables tested in Technical Validation 2 (`user_session`, `drawing`, `item`, `change_log`) are a subset of this schema.

### E.4 Transactions and Consistency

The isolation level is READ COMMITTED with explicit row locks:
- Edits and exports lock the drawing row `FOR SHARE`.
- Approve, reopen, retry and the worker's result storage lock it `FOR UPDATE`.

So no edit is committed after the approval check, and no export reads a drawing that is being reopened.

| # | Operation | In one database transaction | Outside the transaction | On failure |
|---|---|---|---|---|
| T1 | Upload | INSERT files, drawings (Queued), events; defer the jobs on the same connection (validated, I.2) | Before: validate all files, write the originals | Rollback; written files deleted |
| T2 | Job start | `UPDATE … SET status = 'Processing' WHERE status = 'Queued'`; INSERT run | – | 0 rows (deleted or not Queued) → job ends |
| T2b | Render done | Record image paths and size | Before: write the PNGs | Drawing gone → PNGs deleted |
| T3 | Job success | Lock drawing; INSERT items; record the version set; finish the run; In review | Before: write the `PipelineResult` | Drawing gone → the result is discarded and its files deleted |
| T4 | Job failure | Run failed; drawing Failed; event | – | Also used by the watchdog and heartbeat recovery |
| T5 | Edit / Manual Add | Lock drawing (In review); update or insert the item; change-log rows | – | Rollback; no partial edit |
| T6 | Approve | Lock drawing; count Review items and Include items without KKS; check the acknowledgements; Approved; event | – | Rollback; 409 |
| T7 | Reopen | Lock drawing; In review; exports → outdated; event | After commit: delete the export files | Leftovers removed by cleanup |
| T8 | Export | Lock drawing (Approved or Exported); INSERT export; Approved → Exported; event | Before: generate the file | Rollback; file deleted |
| T9 | Retry / manual review | Lock drawing (Failed); Queued and defer, or In review; event | – | 409 |
| T10 | Delete file or session, 7-day cleanup | Cancel queued jobs; DELETE (cascade) | After commit: delete the directories | Orphan directories removed by the hourly cleanup |

**File rule.** A file is written before the transaction that references it, and deleted only after the transaction that removes the reference. A failure can therefore leave only orphan files, never a database row pointing to a missing file, and the hourly cleanup task removes the orphans.

### E.5 Retention and Deletion

| Artifact | Delete file (E3) | Delete my data (E21) | 7 days idle (hourly cleanup) | Reopen (E13) |
|---|---|---|---|---|
| Original PDF, page images, `PipelineResult` files | Deleted | Deleted | Deleted | Kept |
| Drawings, runs, items, change log, events | Deleted | Deleted | Deleted | Kept |
| Export file | Deleted | Deleted | Deleted | Deleted |
| Export record | Deleted | Deleted | Deleted | Kept as `outdated` |

Other retention rules:
- Finished Procrastinate job rows are removed after 7 days. They contain only drawing IDs.
- Version sets are kept permanently, since they contain only identifiers and hashes.
- Study timing data is deleted with its session, so the owner downloads it first (E20).
- Evaluation and reference data are managed by the operator, outside the session retention.
- The operator can delete any session at any time with `pid-admin delete-session` or `purge-all` (FR-23, G.1).

### E.6 Versioning

| What | How it is versioned |
|---|---|
| Models, exemplar library, OCR, rule set, configuration, pipeline code | `version_set` row referenced by every `pipeline_run` (FR-25, NFR-10) |
| Re-suggested decisions | `item.rule_set_version` |
| `PipelineResult` files | `schema_version` field + SHA-256 in `pipeline_run` |
| CSV exports | `csv_layout_version` in the record and the file name |
| Database schema | Alembic revisions in Git (ADR-014) |
| API | `/api/v1` (C.2) |

### E.7 Sensitive Data

| Data | Classification | Protection |
|---|---|---|
| Original PDFs, page images, `PipelineResult` files, exports | Confidential company data | Stay on the host (NFR-07); UUID paths in the session's folder; served only after the session check; never in logs or Git |
| Original file names, KKS values, OCR text | Confidential | Visible only to the owning session; excluded from logs and the study export |
| Session token | Secret | Only its SHA-256 hash is stored; the cookie is `HttpOnly` |
| OCR text and AI output | Untrusted | Checked by Pydantic schemas; matched only against fixed patterns; never executed (D.6). User-entered KKS is length-limited and always shown as text. |
| Exemplar crops | Confidential | Outside Git and outside session storage |

## F. Deployment and Infrastructure Architecture

The whole system runs on the owner's laptop. Other devices are only browsers. Everything in this section is a specification: the application is not implemented yet. Numbers are measured (TV1, TV2) unless marked *estimate*.

### F.1 Runtime Topology

![Figure 8: Deployment on the host: processes, resources, network, ports and storage.](figures/08_deployment.svg)

*Figure 8. Deployment on the host: processes, resources, network, ports and storage.*

| Element | Specification |
|---|---|
| Host | MacBook Pro, Apple M4 Max (14 CPU cores, integrated GPU through Metal Performance Shaders), 36 GB unified memory, macOS 15. FileVault full-disk encryption is on (checked 2026-10-27). |
| Containers | **None** (ADR-024). The worker needs the Apple GPU (MPS), which Docker on macOS cannot use, and PostgreSQL was validated without Docker (TV2). |
| Process manager | supervisord (ADR-023), one configuration per environment |
| Network | University Wi-Fi during supervised sessions; localhost only at all other times (ADR-025) |

| Process | Started by | Listens on | Resources |
|---|---|---|---|
| PostgreSQL 18 | Homebrew service | `127.0.0.1:5432` only | CPU; about 0.2–0.5 GB (*estimate*) |
| API (C2), also serving the built UI (C1) | supervisord program `api`: `uvicorn … --port 8000 --workers 1` | `127.0.0.1:8000`; `<Wi-Fi IP>:8000` only during a supervised session | CPU; about 0.3–0.5 GB (*estimate*) |
| Worker (C4 with C5) | supervisord program `worker`: Procrastinate worker, concurrency 1, queues `drawings` and `maintenance` | No port | CPU (OCR on ONNX Runtime) + GPU via MPS (RF-DETR, OWLv2); 1.1 GB idle, **4.4 GB peak** (measured) |
| supervisord | Operator (`make up`) | Unix socket only | < 50 MB (*estimate*) |

The total peak is about 5.5 GB, against the ≤ 24 GB AI limit (NFR-12) and 36 GB on the laptop. One worker is kept for speed, not memory: two workers would make each page 1.6 × slower (ADR-005).

| Connection | Protocol | Port | Reachable from |
|---|---|---|---|
| Browser → API and UI | HTTP/1.1 (REST/JSON, multipart, static files) | 8000 | Wi-Fi clients only during supervised sessions; the laptop always |
| API, worker → PostgreSQL | PostgreSQL protocol (psycopg 3), LISTEN/NOTIFY | 5432 | The laptop only |
| API, worker → file store | Local file I/O | – | – |
| Operator → supervisord | Unix socket (`supervisorctl`) | – | The laptop only |

One port serves both the API and the built UI, so the browser sees one origin and no CORS is needed. The macOS application firewall stays on and allows incoming connections only for the Python that runs Uvicorn.

**supervisord programs:**

| Setting | `api` | `worker` |
|---|---|---|
| Start order (`priority`) | Second (20) | First (10) |
| `startsecs` | 3 | 20 (models load in about 11 s) |
| Restart | Any exit → restart | Any exit, including the watchdog's exit code 70 → restart (B.4) |
| `stopwaitsecs` | 10 | 30; an interrupted page is marked Failed by heartbeat recovery after restart |
| Output | `logs/<env>/api.out.log` | `logs/<env>/worker.out.log` |

### F.2 Storage and Persistent Data

| Folder | Contents | Size |
|---|---|---|
| `<data_root>/sessions/` | Raw, processed and output files (E.1) | Per page: original 0.2–1.5 MB and export 0.2–1.6 MB (measured, TV2); canonical PNG about 5–30 MB and overview about 1–3 MB (*estimate*) |
| `<models_root>` | RF-DETR checkpoint (128 MB), OWLv2, RapidOCR models, `models_manifest.json` | About 1 GB (*estimate*) |
| `<exemplars_root>`, `<eval_root>` | Exemplar crops and evaluation drawing pairs (confidential) | Owner's copies |
| PostgreSQL data folder | Homebrew default | Small |
| `logs/<env>/` | JSON logs and metrics (7 days, H.6) | Small |
| `~/pid-backups/<env>/` | Database dumps before migrations (H.5) | Small |

All folders are on the laptop's encrypted internal disk. None of the confidential folders is in the Git repository, and `.gitignore` excludes them as a safety net.

### F.3 Configuration and Environments

**Behaviour-changing settings** (thresholds, render resolution, stage switches, time budgets, model identifiers, exemplar manifest hash, rule-set version, upload limits) are versioned YAML files in Git (C8, E.6).

**Environment-specific values** come from a `.env.<env>` file per environment. Only `.env.example` is committed.

| Variable | Purpose |
|---|---|
| `PID_ENV` | `dev`, `test` or `demo`: selects the YAML profile and log folder |
| `DATABASE_URL` | `postgresql://pid:***@127.0.0.1:5432/pid_<env>`. The database password is the only secret. |
| `PID_DATA_ROOT`, `PID_MODELS_ROOT`, `PID_EXEMPLARS_ROOT`, `PID_EVAL_ROOT` | Folders in F.2 |
| `PID_BIND_HOST` | `127.0.0.1`; changed only by `make demo-open` |
| `PID_LOG_DIR` | Log and metrics folder |
| `HF_HUB_OFFLINE=1` | No model download while running (NFR-07) |

Each process validates its configuration and checks the model files against their SHA-256 hashes at start. If anything is wrong, it refuses to start, and supervisord shows it as failed.

| | Development | Testing | Demo (production) |
|---|---|---|---|
| Purpose | Coding, debugging, experiments | Automated, integration, performance and evaluation runs | Supervised multi-user sessions and the final demonstration |
| Code | Working tree | Candidate commit | Separate Git worktree at a `demo-vX.Y` tag |
| Database | `pid_dev` | `pid_test`, re-created per run | `pid_demo` |
| Data folder | `~/pid-data/dev` | Temporary per run | `~/pid-data/demo` |
| Network | localhost (port 8001 while the demo runs) | localhost | localhost; Wi-Fi only during supervised sessions |

All environments share one PostgreSQL server (separate databases) and the read-only model files.

### F.4 Setup, Startup and Health Checks

**Setup from a clean checkout:**
1. `brew install postgresql@18 uv node@24`, then `brew services start postgresql@18`.
2. Create the database role and the three databases (`deploy/create_databases.sql`).
3. Clone the private repository and create `.env.<env>` from `.env.example`.
4. `uv sync --group ai` (Python 3.13, exact versions from `uv.lock`).
5. `npm ci && npm run build` in `frontend/`.
6. `uv run alembic upgrade head` (application schema and Procrastinate schema).
7. `uv run pid-admin download-models` (pinned revisions, verified by SHA-256).
8. Copy the exemplar crops and run `pid-admin check-models`.
9. `make up ENV=dev`.
10. `GET /api/v1/health` returns 200.

This procedure is the planned acceptance test for reproducibility (NFR-11, ADR-013). It will be run on a fresh clone once the application exists, and it has **not** been run yet.

**Startup order:**

| Order | Step | Gate before the next step |
|---|---|---|
| 1 | PostgreSQL | `pg_isready` |
| 2 | If migrations are pending: database dump, then `alembic upgrade head` | Exit code 0 |
| 3 | `pid-admin check-models` | All hashes match |
| 4 | Worker | Running 20 s; heartbeat recorded |
| 5 | API | Running 3 s |
| 6 | `GET /api/v1/health` | 200 |

**Health check (E22).** Returns 200 when both of these hold; otherwise 503 naming the failing part:
- the database answers `SELECT 1` within 2 s
- the worker's heartbeat in `procrastinate_workers` is less than 30 s old (the heartbeat is sent every 5 s, TV2)

It needs no session and reveals no data.

### F.5 Supervised-Session Runbook

| When | Step |
|---|---|
| Day before | Check that devices on the university Wi-Fi can reach the laptop: open `http://<laptop IP>:8000/api/v1/health` from a phone. If the Wi-Fi blocks device-to-device connections, use a phone hotspot (OQ29). |
| Before | Charger connected; `make up ENV=demo`; `pid-admin status`; `make demo-open` (binds to the current Wi-Fi IP, starts `caffeinate -dims` so the laptop does not sleep, prints the URL to share) |
| During | `pid-admin metrics --watch` (H.6) |
| After | `make demo-close` (back to localhost only, `caffeinate` stopped); `pid-admin purge-all` if the drawings should not stay for the 7-day period |

## G. DevOps, MLOps and Lifecycle Architecture

DevOps covers how software changes (code, database schema, UI) are tested and released. MLOps covers how changes to AI behaviour (models, exemplar library, thresholds, rule set) are versioned, evaluated and released. Both pass the same release gate and are identified by the same Git tag. The testing and evaluation plan is in G.4.

### G.1 DevOps: Tools and Responsibilities

| Area | Tool | Responsibility |
|---|---|---|
| Source control | Git, private GitHub repository | `main` holds approved work; changes are made on feature branches and merged after CI passes; `demo-vX.Y` tags mark releases |
| Environments and builds | uv (`uv.lock`), npm (`package-lock.json`), Vite | Reproducible Python 3.13 and UI dependencies; build artifacts are the lock files and the built UI, rebuilt from the tag |
| Database changes | Alembic | Versioned schema revisions with upgrade and downgrade; database dump before every upgrade (H.5) |
| Code quality | ruff, mypy; ESLint, TypeScript compiler | Lint, format and type checks |
| Automated tests | pytest | Unit tests (rule engine, state machine, coordinates, export rules); API and database tests against real PostgreSQL; cross-session isolation tests; failure tests. Test plan in G.4.1. |
| Continuous integration | GitHub Actions (ADR-028) | On every push and pull request: ruff, mypy, pytest with a PostgreSQL 18 service container, UI lint and build. AI outputs are mocked and only synthetic PDFs are used, so no drawing, crop or model leaves the laptop. |
| Local-only checks | pytest and the evaluation harness (C9) | AI pipeline smoke test, held-out evaluation, performance and multi-user tests. These need confidential data, the GPU and the model files. |
| Process management | supervisord | F.1 |
| Operations | `pid-admin` | `status`, `metrics`, `delete-session <id>`, `purge-all`, `check-models`, `download-models`, `db-dump`, `reconcile` (database ↔ files, after a restore) |

### G.2 Release and Rollback

![Figure 9: DevOps/MLOps lifecycle: development, CI, evaluation, release gate, monitoring and rollback.](figures/09_devops_mlops_lifecycle.svg)

*Figure 9. DevOps/MLOps lifecycle: development, CI, evaluation, release gate, monitoring and rollback.*

**Release flow:**
1. Feature branch.
2. CI passes.
3. Merge to `main`.
4. Local AI tests, plus held-out evaluation when AI behaviour changes, in the testing environment.
5. Release gate.
6. Tag `demo-vX.Y`.
7. In the demo worktree: check out the tag, dump the database, migrate, `make up ENV=demo`, smoke test.

**Release gate (ADR-029):**

| Check | Required for |
|---|---|
| CI passes and all local tests pass | Every release |
| Held-out evaluation: correctly assisted cases (over all items and on marks only) not lower, and false-Exclude rate not higher, than the current release (metrics in G.4.2) | Any change to a model, exemplar library, threshold, configuration, preprocessing or rule set |
| Time per page and peak memory within NFR-03 and NFR-12 | Any change to the AI pipeline |
| Smoke test: one drawing from upload to export, and `/health` returns 200 | Every release |
| Owner's approval, recorded in the tag message | Every release |

**Rollback:**
1. `make down`.
2. Check out the previous tag in the demo worktree. Its configuration, rule set and model manifest come with it.
3. If the schema changed, restore the pre-migration dump (or run the Alembic downgrade).
4. Run `pid-admin reconcile`, because session files are not part of the dump. Files may have been deleted after the dump was taken. The command:
   - deletes files and sessions whose original PDF is missing (T10)
   - marks export records whose file is missing as outdated
   - removes files that have no database row
5. `make up`.

Earlier model revisions stay in the shared model folder, so rolling back needs no download.

### G.3 MLOps: Versioned AI Behaviour

No model is trained (ADR-015), but the system's behaviour still depends on versioned artifacts:

| Artifact | Version identity | Stored in |
|---|---|---|
| Detector, OWLv2 and OCR models | Repository + revision + SHA-256 in `models_manifest.json` | Manifest in Git; files in `<models_root>` |
| Exemplar library | Hash of the exemplar manifest (`exemplars_v1-…`) | Manifest in Git; crops outside Git |
| Thresholds, preprocessing, stage switches, time budgets | Configuration hash | Git (YAML) |
| Rule set | Rule-set version | Git (C3) |
| Evaluation sets | `eval_set_v1`, …: manifest of drawing IDs and the tuning / held-out split, without drawings | Git |
| Each pipeline run | `version_set` (E.6) | Database |

**Experiment tracking.** Every evaluation or comparison run writes one JSON record, `experiments/<date>_<name>.json`, committed to Git. It contains:
- purpose
- Git commit
- version set
- evaluation-set version
- configuration
- metrics
- time per page and peak memory
- conclusion

Technical Validation 1 already used this format. Only numbers and drawing IDs are recorded (P4-D5).

**AI change process.**
1. Each change is a candidate: a new model revision, exemplar library, threshold or rule-set version, or a different Stage 3 method after the discussion with the course instructor.
2. It is evaluated on the held-out set with the same harness (C9) and recorded in `experiments/`.
3. It is compared with the current release.
4. It is released only through the gate in G.2.
5. The three-approach comparison (D.8) is re-run whenever the rule set or Stage 3 changes.

**Monitoring feedback.** Rising Review, correction or failure rates in live use (H.6) may indicate new drawing styles (data drift) or a regression. They lead to an investigation and a candidate change, never to an automatic change.

### G.4 Testing and Evaluation Plan

**Everything in G.4 is a plan.** The tests, the held-out evaluation, the three-approach comparison and the study run after implementation, and after the discussion with the course instructor about the failed Phase 4 AI gates. No expected outcome is stated as a result. The only measured numbers cited are from Technical Validations 1 and 2 (Section I).

#### G.4.1 Software Testing

| Level | What is tested | Tool / where | Pass criterion |
|---|---|---|---|
| Unit | Every rule-table row (A.5), Stages 1–2, no Include↔Exclude flip by a later stage, conflict checks on Stage 1 decisions, re-suggestion; state machine and approval gate; item lifecycle; KKS parser; tag association; pixel ↔ PDF-point conversion incl. rotation; CSV and annotated-PDF content; upload validation; configuration and manifest checks | pytest; CI | All pass; every rule row, state transition and error code has a test; ≥ 80% line coverage for C2 and C3 |
| Integration | Transactions T1–T10 (E.4); atomic upload and job deferral; file/row ordering; worker with a mocked pipeline incl. skipped stages → Review; cleanup task; heartbeat recovery | pytest + PostgreSQL 18; CI | All pass; no orphan rows |
| API contract | Endpoints E1–E22, every error code (C.2), idempotency by state, change logging; OpenAPI schema snapshot | pytest; CI | All pass; schema changes intentional |
| Workflow (end-to-end) | Upload → review edits (status, Manual Add, box, type, KKS, Not equipment) → blocked and successful approval → three exports → reopen; failed drawing → retry / manual review; Delete my data | Playwright (Chromium, WebKit); CI with mocked AI, local with the real worker | All pass; preview equals stored state after each step (FR-16) |
| Failure | Pipeline exception; watchdog time-out + supervisord restart; `kill -9` + heartbeat recovery; database stopped; deletion during processing; full disk; invalid configuration or model hash; invalid AI output | pytest + fault injection (as in TV2); local | 100% controlled error or Review; API keeps running (NFR-06, NFR-13) |
| Security | Cross-session isolation on every endpoint; CSRF; malformed and oversized PDFs; path-like file names; OCR text treated as data; the API never imports AI modules | pytest; CI | 0 cross-session leaks (NFR-05) |
| Performance, multi-user | Scripted 6 and 10 sessions with the real worker; p95; queue waits vs H.2; peak memory; export times | Load script + metrics file; local demo setup | p95 < 3 s at 6 sessions; waits within H.2 ± 20%; ≤ 24 GB |
| Supervised session | 6 classmates complete upload → export at the same time | Runbook (F.5) | All complete; no crash or restart |
| AI smoke and rule regression | Full pipeline and rule regression on the 13 rule-development pairs; robustness cases (rotated pages, A1 at 400 DPI, noisy scans, empty pages, crowded regions, detector conflicts) | pytest + harness C9; local | Completes; no unexplained status changes; NFR-03 and NFR-12 met |
| Setup | Fresh clone following F.4 | Manual; local | NFR-11 |

**When tests run:**
- On every push: the CI levels.
- Before every release: all levels except the supervised session (G.2).
- On any AI behaviour change: also the held-out evaluation and, if rules or Stage 3 changed, the comparison.

**Requirement → test traceability:**

| Requirement | Verified by |
|---|---|
| FR-01, FR-02 | Unit (upload validation); API (E1 codes, `upload_in_progress`); E2E |
| FR-03 | Integration (states); E2E (polling) |
| FR-04, FR-05 | AI smoke; held-out evaluation (detection recall, KKS) |
| FR-06, FR-07, FR-08 | Unit (rule engine, no flip, conflict checks); integration (Stage 2/3 skipped → Review); held-out evaluation |
| FR-09 to FR-15 | Unit (item lifecycle); API (E9–E11); E2E |
| FR-16 | E2E (preview equals stored state after each step) |
| FR-17 to FR-19, FR-21 | Unit (state machine, gate); API (E12–E15); E2E |
| FR-20 | Unit (export content); API (E16–E18); E2E |
| FR-22, FR-23 | Integration (T10, cleanup task); E2E (Delete my data) |
| FR-24 | Unit (counter formulas); API (E19) |
| FR-25, NFR-10 | Integration (version set on every run); AI smoke |
| NFR-01, NFR-02, NFR-04 | Performance and multi-user; supervised session |
| NFR-03, NFR-12 | Performance; AI smoke |
| NFR-15 | Performance (export time per kind recorded during the load test; no separate class needed since Phase 4) |
| NFR-05 | Security (isolation); supervised session |
| NFR-06, NFR-13 | Failure tests; supervised session |
| NFR-07 | Security (no network calls while running: model loading offline, test with the network blocked) |
| NFR-08 | Integration (deletion and cleanup) |
| NFR-09 | Unit + E2E (status update, annotation sync, export Include-only) |
| NFR-11 | Setup reproducibility |
| NFR-14 | Playwright on Chromium and WebKit (Safari engine) |

#### G.4.2 AI Evaluation

**Dataset.** `eval_set_v1` is the held-out pairs of D.9: 45 drawings (39 GT and 6 ST).
- It is frozen as a manifest of drawing IDs before any run.
- It never includes the 13 unmarked pairs or the 13 rule-development pairs.
- Nothing is tuned on it.
- A drawing used in development is moved out of it, and the move is logged.

**Reference and item set:**
- Marks are extracted from the annotated copies by the TV1 method (I.1) and typed by the KKS unit code where possible.
- The matching rule is the TV1 rule: a detection's box centre lies inside the mark expanded by 50%, with 25% and 100% as a sensitivity check. If several detections match a mark, the highest-scoring one counts and the others are reported as duplicates.
- The evaluated items are N = M ∪ U:
  - M = every mark (reference Include)
  - U = every detection that matches no mark (reference Exclude)
- **Limitation:** unmarked equipment that the detector also missed is never counted.

**Outcomes and metrics.** Each item gets exactly one outcome per configuration, and the shares add up to 100%:

| Outcome | Item | Initial system status |
|---|---|---|
| Correct Include | Mark | Include |
| Correct Exclude | Unmatched detection | Exclude |
| False Exclude | Mark | Exclude |
| False Include | Unmatched detection | Include |
| Review | Either | Review |
| Missed | Mark | No matching detection |

| Metric | Definition |
|---|---|
| **Correctly assisted cases** | (Correct Include + Correct Exclude) ÷ \|N\|; **target ≥ 60% for the final system P** |
| False Include, false Exclude, Review and missed rates | The outcome's count ÷ \|N\|. False Exclude and missed are also reported ÷ \|M\|. |
| **Correctly assisted on marks only** | Correct Include ÷ \|M\|; **target ≥ 60% for P as well**. Without it, a system that misses real equipment but Excludes many false detections could pass the headline figure (100 marks missed + 200 false detections Excluded = 66.7%). |
| Detection recall / precision | Matched marks ÷ \|M\|, per mark type. Precision is estimated from an owner-reviewed random sample of 100 unmatched detections. |
| Annotation discrepancies | False Includes that the owner judges clearly supported by the criteria. They are listed with their rule ID and still counted (A.7). |
| False Excludes | By rule ID, equipment type and stage. Conflicts between a rule and the annotation (for example R06 on a marked isolation valve) are labelled, but still counted. |
| KKS | Coverage (share of matched marks with a valid KKS, as in TV1). How to measure accuracy is open (OQ30). |
| Time and memory | Per page, against NFR-03 and NFR-12 |

**Reporting:**
- 95% bootstrap confidence intervals that resample whole drawings.
- Breakdowns by GT/ST and A3/A1. The ST results are marked low-weight.
- A per-drawing table.
- One experiment record (G.3).

**Protocol:**
1. Freeze the versions, the evaluation set and the extracted reference.
2. **Fix the false-Exclude cap (OQ8) before the run.**
3. Run the harness once.
4. The owner reviews the False-Include list and the precision sample.
5. Compute the metrics.
6. Write the experiment record.

Acceptance for P: correctly assisted ≥ 60% over all items **and** ≥ 60% on marks only, false Excludes within the cap, and time and memory within target. The result is reported as measured, whether it passes or fails.

**Phase 4 evidence relevant to this target.** These were measured on 5 tuning drawings and are not predictions for the held-out set:
- the detector found 48% of marked valves and instruments
- no tested method found major equipment
- line tracing Excluded 27% of marked valves

So the 60% target is at risk (A.10, A.11).

#### G.4.3 Three-Approach Comparison

| Configuration | Stages | Question answered |
|---|---|---|
| A1 Type-only | 1 | What can equipment type alone decide? |
| A2 Rules + nearby text | 1 + 2 | What does nearby text add? |
| A3 Context-aware | 1 + 3 | What does process context add, without text? |
| P Progressive system | 1 + 2 + 3 | The deployed system |

**Fairness:**
- Same drawings and the same extracted reference.
- The AI pipeline runs once per drawing. All four configurations reuse the same cached detections, text, links and Stage 3 evidence (D.8), so they share the same detection and OCR errors.
- Same item set, outcome table, metrics and rule-set version.
- No tuning on the held-out set.

**Analysis:**
- All metrics per configuration, with confidence intervals.
- Paired differences (A2 − A1, A3 − A1, P − A2, P − A3), with paired bootstrap confidence intervals over drawings.
- The same metrics on the context-needed items (R04/R06/R07/R09, R08/R10).
- Review rate per configuration, so that no configuration "wins" only by sending more items to Review.
- For P: the share of items decided at Stage 1, 2 and 3 and left in Review, with the correctness of each. This answers which decisions need type alone, text or context.

If Stage 3 is replaced after the instructor discussion, A3 and P use the new version, and the version is recorded.

#### G.4.4 Manual vs AI-Assisted Review Study

| Aspect | Design |
|---|---|
| Participant | The project owner (classmates do not take part). Limitation: a single participant who built the system. |
| Drawings | 10 from `eval_set_v1`, in two sets of 5, matched in pairs by style, size and mark count (±20%). The annotated copies are not opened beforehand. |
| AI condition | Full system (P). The owner checks and corrects the AI results, uses Manual Add for missed items, approves and exports. |
| Manual condition | Same system and screen, uploaded with `processing=manual` (E1): the page is rendered but no AI runs. The owner adds every item with Manual Add, approves and exports. |
| Order | One practice drawing per condition first. Then each matched pair has one drawing per condition, and the condition that goes first alternates (ABBA). At most two sittings. |
| Total completion time | Upload → approval (includes the AI wait in the AI condition) |
| Correction time | First `review_opened` → approval, i.e. hands-on checking and correcting time; reported with the number and kind of edits |
| Missed equipment | Reference marks with no visible Include in the final output |
| False exclusions | Reference marks finally Excluded or hidden |
| Final output quality | Precision, recall and F1 of the final Include set against the marks; share of Include items with a KKS; discrepancies listed |
| Data | Study export (E20), downloaded after each sitting, plus the extracted reference; numbers and drawing IDs only |
| Analysis | Per-drawing and per-pair (AI − manual) tables; medians and ranges. No significance claims (n = 5, one participant). |
| Threats | Learning effect (matched pairs, alternating order, practice); prior knowledge (annotated copies unopened); incomplete annotations (discrepancies listed); manual condition differs from the department's PDF tool (chosen so both conditions use the same tool and timing) |

The department's current time of about 10 minutes per drawing (proposal §1) is context, not a result of this study.

## H. Reliability, Scalability, Security and Observability

### H.1 Workload Assumptions

| Assumption | Value | Source |
|---|---|---|
| Users | 6 at once in tests and the demo; designed for 10 | NFR-01 |
| Upload | One single-page PDF per user at a time | FR-01 |
| Pages waiting | At most one per session: at most 6 (10 at the design limit) | FR-01 |
| AI time per page | 0.55–0.76 min (A3), 1.27 min (A1) | Measured (TV1) |
| Interactive load | Polling every 2 s per active user, plus review edits | ADR-007 |

### H.2 Bottleneck, Concurrency and Capacity

The single worker is the bottleneck. Interactive requests are not: p95 was 0.236 s with 6 sessions while AI processing and exports ran (TV2).

| Load | Wait for the last page in the queue (calculated from the measurements) |
|---|---|
| 6 users, A3 pages | 6 × 0.76 min ≈ 4.6 min |
| 6 users, A1 pages | 6 × 1.27 min ≈ 7.6 min |
| 10 users, A1 pages | 10 × 1.27 min ≈ 12.7 min |

**Concurrency limits:**
- one worker process running one job at a time (ADR-005)
- one Uvicorn process (enough for 6 sessions, TV2)
- an API database pool of 10 + 10 connections
- one waiting page per session (FR-01)

**Queue order.** First in, first out. With one job per session, this is already fair.

**Timeouts and retries.** As in C.2.

**Consistency.** As in E.4.

**Beyond 10 users.** A second worker would fit in memory (2 × 4.4 GB), but each page would be 1.6 × slower, so throughput would rise only about 1.25 × (calculated from TV1). The laptop itself is the limit, which is accepted for a one-laptop prototype.

### H.3 Security

**Trust boundaries:**

| Boundary | Between | Controls |
|---|---|---|
| Network | Browsers on the university Wi-Fi ↔ API (untrusted network and clients) | Reachable only during supervised sessions; session isolation; CSRF check; input and file validation; no internal details in errors |
| Local services | API and worker ↔ PostgreSQL, files, supervisord (same laptop and user) | Listening only on localhost or a Unix socket; database password in `.env` |
| AI output | AI pipeline ↔ the rest of the system (untrusted data) | Pydantic validation; fixed patterns only; never executed; uncertain → Review (D.6, E.7) |
| Source control | Laptop ↔ GitHub | Private repository; drawings, crops and models never committed; CI uses synthetic data only |

**Authentication and authorisation.** There are no accounts, by scope (A.2). Each browser gets an anonymous session (ADR-008), and a resource can be reached only by its own session; any other session gets 404 (B.5). The operator works through `pid-admin` on the laptop, never through the web API.

**CSRF.** Every POST, PATCH and DELETE request must carry `X-Requested-With: pid-ui`, which the UI always sends, and an `Origin` equal to the server's own origin. Otherwise the API returns 403 `csrf_rejected`. A page on another site cannot add that header to a cross-site request without a CORS preflight, which the API never approves.

**Network exposure (ADR-025).**
- Outside supervised sessions, the API listens only on `127.0.0.1`.
- During a session, it listens on the laptop's Wi-Fi address, port 8000, over plain HTTP.

**Accepted risk (owner's decision).** During a session:
- others on the university Wi-Fi who learn the address can open the site as a new anonymous session (without access to other sessions' data)
- traffic, including drawings and session cookies, is unencrypted and could be read on the same network
- the session cookie cannot be marked `Secure` (amends ADR-008)

Mitigations:
- sessions are short and supervised
- the network binding is closed afterwards
- data can be purged at once

HTTPS with a self-signed certificate is the documented upgrade: one certificate file and two Uvicorn options.

**Input validation.**
- Upload checks (E.2): one PDF, one page, ≤ 20 MB, `%PDF-` signature, opens in PyMuPDF. The uploaded file name is never used in a path.
- Pydantic rejects unknown or invalid fields.
- Boxes are checked against the image size.
- KKS text is length-limited and always displayed as text.
- PyMuPDF, which parses untrusted PDFs, is pinned and updated only through the release gate.

**Secrets and data at rest:**

| Item | Handling |
|---|---|
| Database password | `.env.<env>` only, never committed |
| Session tokens | SHA-256 hash only (ADR-008) |
| Confidential files | FileVault-encrypted disk, outside Git, per-session UUID folders (E.1, E.7) |
| Logs | IDs, timings and error codes only, with no file names, KKS values or images |
| Models | Downloaded only at setup, pinned by revision and SHA-256; offline at run time |
| Dependencies | Exact versions in the lock files |

### H.4 Failure Detection and Recovery

| Failure | Detected by | Automatic action | Operator action | Effect on data |
|---|---|---|---|---|
| API process crashes | supervisord | Restart within seconds | Read `api.out.log` | None; the browser retries GETs (C.2) |
| Worker crashes | supervisord; heartbeat check at restart | Restart; the interrupted drawing is marked Failed (37 s in TV2) | – | The user retries (FR-21) |
| Page exceeds 10 minutes | Watchdog | Drawing Failed "timed out" (or by heartbeat recovery if the database was down); the worker always exits and is restarted | Investigate if repeated | Retry or manual review |
| PostgreSQL stops | `/health`; API errors | API returns 503; the worker waits and reconnects | `brew services restart postgresql@18` | Committed data is kept; unfinished edits are rolled back |
| Disk nearly full | Metrics sampler (< 10 GB free) | Warning in `pid-admin metrics` | `purge-all` or free space | A full disk makes uploads fail cleanly (E.4) |
| Laptop sleeps or reboots | Runbook (`caffeinate`); `pid-admin status` | Nothing starts until `make up` | `make up ENV=demo` | An interrupted page is marked Failed; a long sleep during a job can trigger the watchdog |
| Wi-Fi drops or the IP changes | Users cannot connect | – | `make demo-open` again and share the new URL | None; session cookies stay valid |
| Invalid configuration or model file | Start-up check | The process refuses to start | Fix it or re-download | None |

### H.5 Backup and Restore (ADR-026)

| What | Backup | Restore |
|---|---|---|
| Session data | **None**, by design. It is temporary (7 days), the originals are the owner's, and a backup would keep confidential data beyond the retention rule. | The user uploads again |
| Code, configuration, rules, manifests, experiment records | Private GitHub repository | Clone or check out a tag |
| Database before a schema migration | `pid-admin db-dump` (`pg_dump -Fc`) to `~/pid-backups/<env>/`; the latest 3 are kept, and none older than 7 days | `pg_restore --clean` with the matching code tag, then `pid-admin reconcile` to remove references to files deleted after the dump (G.2) |
| Model weights | Not needed: public and pinned | `pid-admin download-models` |
| Exemplars and evaluation drawings | The owner's own copies | Copy back |

### H.6 Observability

**What is collected (ADR-027):**

| Data | How | Where | Kept |
|---|---|---|---|
| Request log | One JSON line per request: time, request ID, method, route template, status, duration, error code | `logs/<env>/api.jsonl` | 7 days, rotated daily |
| Job metrics | Stored for every run: queue, start and end times, time per step, skipped steps, status, error, versions | `pipeline_run`, `drawing_event` (E.3) | With the session |
| Worker log | One JSON line per job and pipeline step | `logs/<env>/worker.jsonl` | 7 days |
| Resource samples | Every 10 s (`psutil`): CPU and memory of the API, worker and PostgreSQL; free disk; queue length; sessions active in the last 5 min | `logs/<env>/metrics.jsonl` | 7 days |
| AI output signals | Computed from the database: Review, low-confidence and correction rates; Exclude→Include corrections; Include / Exclude / Review shares | Database | – |
| Process state | supervisord status and restart counts | `supervisorctl` | – |

Logging uses Python's standard `logging` with a JSON formatter and daily rotation, so no extra service runs. `pid-admin metrics` compares the last 15 minutes (or the whole session) with the thresholds below. During supervised sessions it runs in watch mode.

**Thresholds and actions:**

| Signal | Threshold | Action |
|---|---|---|
| Interactive latency | p95 > 3 s (NFR-02) | Check the worker's CPU use and how often exports run; if it persists, add a second Uvicorn process (ADR-012 fallback) |
| Queue wait | > 10 min | Check the worker and its heartbeat; restart it if it is stalled |
| Time per page | > 3 min (A3) or > 7 min (A1) (NFR-03) | Find the slow step in `pipeline_run.timings` |
| Memory | Worker > 24 GB (NFR-12), or < 4 GB free on the laptop | Close the network binding and investigate |
| Failed drawings | > 20% in a session, or 3 in a row | Read the error codes; check the models and configuration |
| Worker heartbeat | Older than 30 s | supervisord should restart the worker; otherwise restart it by hand |
| Free disk | < 10 GB | `purge-all` or free space |
| Process restarts | > 2 in a session | Read the process logs |
| Review or correction rate | Clearly above the last held-out evaluation | Possible drift or regression: investigate, then a candidate change through G.3. Classmates' corrections are never used as accuracy labels (A.7). |

## I. Architecture Validation and Technical Feasibility

Two technical validations were run on 2026-10-27 on the host machine (MacBook Pro, Apple M4 Max, 14 CPU cores, 36 GB, macOS). Their code, lock files, commands and raw result files are in `Technical_Validation_1/` and `Technical_Validation_2/`; each README gives the full report. **All numbers in this section are measured**, unless marked *estimate* or *what-if*. Pass/fail gates were fixed by the owner before any run. Failed tests are reported as failed.

Confidentiality: drawings were processed only on the host; the deliverable contains numbers and drawing IDs (G1, G2, S2, S5, S8) only.

| Experiment | Question | Gates passed | Gates failed |
|---|---|---|---|
| TV1 — AI on real drawings | Do the selected models find the required equipment on real scans, within time and memory? | Time (T), environment (E), coordinates (C); VLM decision confirmed (D3); worker count set (M) | Detector recall (D1), major equipment (D2), KKS coverage (D4), Stage 3 (D5) |
| TV2 — Integration | Do API, database and job queue work together, including failures, exports and the browser display? | All: queue and recovery (Q), exports and latency (X), browser (B) | – |

### I.1 Technical Validation 1 — AI Feasibility

**Question.** Can the pretrained models selected in Phase 3 (D.2–D.6) find valves, instruments and major equipment, read KKS tags and decide context on the company's real scans, within NFR-03 and NFR-12?

**Setup.**
- Five rule-development drawings (tuning set, D.9): G1 (GT A3, rotated page), G2 (GT A1, 400 DPI), S2, S5, S8 (ST A3). The held-out set was not used.
- Reference: the 240 marks of the annotated copies, extracted as PDF annotation objects. The ST annotated copies are vector redraws with a different page frame and were aligned to the originals by feature matching (correlation 0.92–1.00).
- Marks were typed by the KKS unit code inside them: valve 61, instrument 61, major equipment 12, other 7, untyped 99.
- Matching rule: a detection counts if its box centre falls inside the mark box expanded by 50% of its longer side.
- Precision was judged in ten 1,920 px regions by the AI assistant, with the owner's permission (not by an engineer).
- Example library for major equipment: 24 crops from the unmarked drawings.

**Commands / code.** Python scripts in `Technical_Validation_1/` (`detect_rfdetr.py`, `detect_major.py`, `vlm_probe.py`, `run_ocr.py`, `stage3.py`, `pipeline.py`, `coords_roundtrip.py`, `evaluate.py`; full command list in its README).

**Observed results.**

| Part | Measured | Gate | Outcome |
|---|---|---|---|
| RF-DETR `dimtri009` (MPS, 1,280 px tiles) | Valve/instrument mark recall 59/122 = **0.484**; precision 79/127 = **0.622** (valves 0.66, instruments 0.25); 0 of 42 boxes correct on S2; Rupture_disk/Sight_glass classes 0 of 46 correct; 0.4–1.9 s per page, 2.0 GB | D1: recall ≥ 0.50 and precision ≥ 0.60 | **Failed** |
| OWLv2 one-shot (two query methods) | 16,048–76,234 boxes per page (scores saturate, median 0.86–0.90); precision ≈ 0 (upper bound ≈ 0.005) | D2: recall ≥ 0.40, precision ≥ 0.50 | **Failed** |
| Template matching | 487–1,182 boxes per page; precision 4/190 = 0.021; no pump matched; 35–138 s per page | D2 alternative | **Failed** |
| VLM probe (Qwen3.5-9B, 22 tiles) | Valid JSON on all tiles; 6/10 major marks hit; precision 5/78 = 0.064; 3.3–11.2 s per tile (max 22.1 s); 9.65 GB | D3: must beat the detectors | Does not → **ADR-018 confirmed** |
| OCR | PaddleOCR/PaddlePaddle: 515 s text step per A3 page. RapidOCR server: 104–181 s (A3), 323 s (A1). RapidOCR mobile: 25–37 s (A3), 50 s (A1), 2.6 GB. Full KKS inside a mark: 0.567 (GT 100%, S2 4/89) | D4: coverage ≥ 0.60 and ≤ 3 min | **Failed on coverage**; time passes with mobile models |
| Stage 3 line tracing | 29 of 70 valves decided; 13/48 marked valves Excluded (0.271); 1 of 8 rated decisions correct | D5: ≥ 0.70 correct, ≤ 0.10 marked Excluded | **Failed** |
| Full pipeline except the light pure-Python steps (one process, D.10) | A3 0.55–0.76 min; A1 1.27 min; peak 4.4 GB | T: A3 ≤ 3 min, A1 ≤ 7 min | **Passed** |
| Two workers in parallel | 1.58–1.67 × slower per page; 2.9 GB each | M: ≤ 1.5 × and ≤ 24 GB | **N = 1** |
| PyTorch + PaddlePaddle in one process | Works in both import orders | E | **Passed** |
| Pixel ↔ PDF-point round trip | ≤ 0.085 px at 0/90/180/270° (first run's 7.2 px came from overlapping test markers; corrected and kept on record) | C: ≤ 1 px | **Passed** |

**Limitations.**
- Five tuning drawings. Settings (thresholds, two-line tag merging) were tuned on them, so results are optimistic for unseen drawings.
- Only 12 major-equipment marks, and 99 marks could not be typed.
- Precision was judged by the AI assistant, and missed symbols were not counted.
- OWLv2 was not recalibrated beyond the specified threshold rule.
- The VLM was not tested as a Stage 3 method.

**Design implication.**
- The time and memory design holds with a large margin.
- The OCR runtime was changed to RapidOCR mobile (ADR-019, owner's decision).
- One worker (ADR-005).
- The detection and context methods do not yet meet their accuracy gates. ADR-016, ADR-017 and ADR-021 stay provisional, with these results, until the owner has discussed them with the course instructor (A.11: OQ6, OQ7, OQ17, OQ21). Meanwhile, the human-correction workflow (Manual Add, Review, type and KKS correction, approval check) is what protects the output.
- *What-if (not a gate):* without the two RF-DETR classes that produced no correct box, precision would rise from 0.456 to 0.58 on the same boxes.

### I.2 Technical Validation 2 — API → Database → Background Job

**Question.** Do FastAPI, PostgreSQL 18 and Procrastinate work together as designed in B.4 and B.5, including failure cases? Do synchronous exports slow other users (NFR-02, NFR-15)? Can the browser canvas hold a full-resolution page image (ADR-006, ADR-010)?

**Setup.**
- FastAPI 0.162.0, Uvicorn 0.54.0, SQLAlchemy 2.1.6, psycopg 3.3.6, Procrastinate 3.10.0 and PostgreSQL 18.6 (Homebrew, localhost only).
- One API process and one worker (heartbeat 5 s, stalled after 30 s).
- A stub pipeline renders the real page with PyMuPDF, then succeeds with 200 items, raises, hangs or sleeps (test mode only).
- Load test: two real drawings (A3 S2, A1 G2) and six simulated sessions, with a real OCR process as AI load.
- Browser test: React 19.3.1 with react-konva 19.3.2 and Konva 10.9.0 in Google Chrome. It uses synthetic page images with the real canonical pixel sizes, because decoded memory depends on size, not content.

**Commands / code.** `PYTHONPATH=. uv run pytest tests` (scenarios), `load_test.py` (exports and latency) and `browser_bench.py` (canvas) in `Technical_Validation_2/`.

**Observed results.**

| Scenario | Measured | Outcome |
|---|---|---|
| Save and retrieve | 2-page PDF → 2 drawings In review, 200 items each, identical in database and API; job `succeeded` | Passed |
| Atomic upload (OQ15) | Failure injected after deferring 3 jobs: drawings/jobs 3/4 before and after; file removed | Passed |
| Invalid uploads | Not PDF 415; corrupt 422; 11 pages 422; > 20 MB 413; nothing stored | Passed |
| Pipeline exception | Drawing Failed with message; still Failed 5 s later; 1 attempt (no automatic retry); user Retry → In review | Passed |
| Hung step (OQ10) | Failed "timed out" 9.79 s after start (10 s test limit); worker exit 70; job closed 31.2 s after restart | Passed (gate ≤ 40 s) |
| Worker killed with `kill -9` (OQ9) | Drawing Failed 37.1 s after worker restart; job `failed` | Passed (gate ≤ 120 s) |
| Another session | Get, items, edit, retry, CSV and PDF export all 404; list empty | Passed |
| Database stopped | 503; 200 after restart | Passed |
| Exports (OQ11) | Annotated PDF p95 0.145 s (A3) / 0.118 s (A1); CSV 0.004 s | Passed (gate < 3 s) |
| 6 sessions + AI process + continuous A1 exports | Interactive p95 **0.236 s** (idle: 0.018 s); concurrent exports p95 0.288 s | Passed (gate < 3 s) |
| Browser canvas (OQ12) | 17.4 MP: 0.39 GB renderer, 120 fps; 69.7 MP: 0.72 GB, 120 fps; 98.6 MP: 0.93 GB, 120 fps | Passed (gate ≤ 2 GB, ≥ 30 fps) |

9 of 9 scenario tests passed on the first run.

**Limitations.**
- The AI is a stub in this test.
- One run per scenario.
- 200 items per page.
- One machine and one browser; classmates' laptops were not tested.

**Design implication.**
- Phase 2 choices confirmed: ADR-001 to ADR-004, ADR-008, ADR-009, ADR-012 and ADR-014.
- Validated mechanisms adopted for Phases 5–6:
  - deferral through the request's own connection;
  - heartbeat-based recovery at worker start and every 10 s;
  - a per-drawing watchdog plus a process supervisor that restarts the worker.
- One Uvicorn process is enough for 6 sessions.
- NFR-15 needs no separate export class for current drawings.
- The single full-resolution image is enough on the host browser. The tile pyramid stays a fallback for weaker client machines.

**Re-run after an external code review (2026-10-27).** The review found two defects in the TV2 code:
- On a brand-new database, the test fixture emptied tables before the API had created them.
- The watchdog did not end the worker if marking the drawing Failed raised an error, for example with the database down.

Both were fixed. A new test checks the watchdog exit with the database unavailable. The full suite was run again on a brand-new database following the README: **10 of 10 tests passed** in 97 s (`results/tv2_scenarios_rerun_2026-10-27.json`). The original measurements are unchanged.

### I.3 Environment and Exact Versions

| Item | TV1 | TV2 |
|---|---|---|
| Python, uv | 3.13.13, 0.13.5 | 3.13.13, 0.13.5 |
| Key packages | torch 2.14.1, torchvision 0.29.1, rfdetr 1.11.2, transformers 5.21.0, rapidocr 3.10.0, onnxruntime 1.31.1, paddleocr 3.7.0 / paddlepaddle 3.3.1 (tested, then dropped), opencv-python-headless 5.0.0.93, scikit-image 0.26.0, skan 0.13.1, scipy 1.18.1, numpy 2.3.5, pymupdf 2.0, pydantic 2.14.1 | fastapi 0.162.0, uvicorn 0.54.0, sqlalchemy 2.1.6, psycopg 3.3.6, procrastinate 3.10.0, pymupdf 2.0, pydantic 2.14.1, playwright 1.64.1; React 19.3.1, react-konva 19.3.2, Konva 10.9.0, Vite 8.3.5, Node 24.18 |
| Models | `dimtri009/rfdetr-pid-detector` revision `bc41b7c6c2df…` (SHA-256 `063a43b7…`); `google/owlv2-base-patch16-ensemble` revision `cfd3195ba4ea…`; PP-OCRv5 via RapidOCR; `qwen3.5:9b` (Ollama) | – |
| Database | – | PostgreSQL 18.6 (Homebrew) |

### I.4 Measured Results versus Phase 3 Estimates

| Item | Phase 3 estimate | Measured |
|---|---|---|
| Peak memory per worker | 3–6 GB | 4.4 GB |
| A3 page | About 1 minute or less | 0.55–0.76 min |
| A1 page | 2–4 minutes | 1.27 min (with RapidOCR mobile) |
| OCR per tile on CPU | 0.4–1 s | PaddlePaddle 7.4–8.3 s; RapidOCR server 1.1–2.6 s; RapidOCR mobile 0.17–0.53 s |
| Parallel workers | 2–3 possible | 1 (CPU contention, not memory) |

---

## Mandatory Architecture Diagrams

All seven required perspectives are covered by nine diagrams. Each is embedded in the section it explains. The Mermaid sources (`.mmd`) and the rendered SVG and PNG files are in `figures/`, with the render command in `figures/README.md`. Every connection is labelled with its actual mechanism (HTTP REST/JSON, SQL, LISTEN/NOTIFY, Unix socket, file I/O or in-process call). AI parts whose Phase 4 validation gate failed are marked as provisional.

| Perspective | Figure | Section | Content |
|---|---|---|---|
| System context | 1 `01_system_context` | A.1 | Users, operator, external VR company, GitHub and Hugging Face; the laptop as the system boundary |
| Component/container | 2 `02_container_component` | B.2 | C1–C10 with technologies and versions; interfaces I1–I6; process and trust boundaries |
| Sequence | 3 `03_sequence_main`, 4 `04_sequence_failures` | C.8 | Upload to export with transactions T1–T8; failures: invalid upload, pipeline exception, time-out, worker crash, skipped stages, blocked approval, database down, deletion during processing |
| Data | 6 `06_data_flow`, 7 `07_er_model` | E.2, E.3 | Raw, processed, operational, output, reference and evaluation stores; deletion; the nine tables with keys and cardinalities |
| AI execution | 5 `05_ai_execution` | D.3 | Rendering, preprocessing, detectors, OCR, KKS, association, confidence gate, Stages 1–3, validation, time budgets and every fallback path |
| Deployment | 8 `08_deployment` | F.1 | MacBook Pro M4 Max, processes under supervisord, ports, network exposure, memory, storage, GitHub CI |
| DevOps/MLOps lifecycle | 9 `09_devops_mlops_lifecycle` | G.2 | Feature branch, CI, local tests, held-out evaluation, release gate, tag, deployment, monitoring and rollback |

---

## Proposal-to-Architecture Traceability Table

Each row links an item of the submitted proposal (section number in brackets) to its final architecture decision, where it is specified, and what changed. Changes made because of the professor's feedback are marked **FB-n**, where *n* is the feedback point:
- **FB-2:** detector class coverage
- **FB-3:** MLOps
- **FB-4:** context and the three-approach comparison
- **FB-5:** workflow study
- **FB-6:** Manual Add
- **FB-7:** KKS

| Proposal item (§) | Architecture decision | Technical artifact | Change |
|---|---|---|---|
| Problem, users and use case (§2, §4) | 5–6 equal anonymous users plus the operator; the VR company outside the system; one PDF page = one drawing | A.1, A.3, Figure 1 | Clarified (drawing = page) |
| Minimum prototype (§3) | Unchanged fallback: one page → detection → Stage 1 rules → Include/Exclude/Review → CSV | A.2 | Unchanged |
| Upload of scanned PDF or image files (§3, §6) | One single-page PDF per user at a time, ≤ 20 MB; no image files | A.4 (FR-01), C.3 (E1), ADR-010 | Narrowed: all department drawings are single-page PDFs; keeps the shared queue short |
| Adding missed equipment was future work (§6) | Manual Add, box move/resize, "Not equipment", type correction with rule re-suggestion | A.4 (FR-10 to FR-13), C.3 (E9, E10) | Added (**FB-6**) |
| KKS extraction optional, OCR only (§6) | Manual KKS entry or correction on any item; OCR value kept separately; missing KKS = approval warning | A.4 (FR-14), C.3, E.3 | Added (**FB-7**); what the VR team minimally needs is still open (OQ1) |
| Optional VLM or topology analysis (§6) | Required progressive three-stage selection (type → text → context); later stages never flip an earlier Include or Exclude, and conflicting text sends it to Review | A.4 (FR-06), A.5, D.6 | Changed from optional to required (**FB-4**) |
| Original equipment-selection criteria (§6) | Simplified updated draft; rule ID, reason and missing evidence stored per item; instrument symbols decided by their bubble code | A.5, A.4 (FR-07), D.6 | Refined after drawing analysis; still a draft needing engineering validation |
| Approval when no Review items remain (§6) | Approval also needs acknowledged warnings (missed equipment, missing KKS); save for later; reopen with outdated exports | A.3, A.4 (FR-17 to FR-19), C.6 | Extended |
| Annotated P&ID export (§3, §6) | Per-drawing annotated PDF, CSV of all items, CSV of Include items | A.4 (FR-20), C.3 | Extended |
| High-level architecture (§6) | Modular monolith: FastAPI API, Procrastinate worker, shared domain library, PostgreSQL 18, local file store; React + react-konva UI | ADR-001 to ADR-006, B.1, B.2, Figure 2 | Technologies selected; components and responsibilities defined |
| Components exchange information (§6) | REST/JSON API `/api/v1` with 22 endpoints, one error format, timeouts, retries and idempotency; polling; job hand-off through Procrastinate; in-process rule and AI calls | C.1–C.5, Figures 3–4 | Interfaces and contracts defined |
| Review workflow (§4, §6) | Six stored drawing states with guarded transitions; edits only In review; approval gate enforced with row locks | C.6, E.4 | Defined |
| Candidate detectors: RF-DETR P&ID model, YOLO or others; combine if justified (§6) | `dimtri009` RF-DETR for valves, fittings and instruments + OWLv2 one-shot detection with an exemplar library for major equipment | ADR-016, ADR-017, D.2, D.4, Figure 5 | Selected because no single detector covers the classes (**FB-2**). **Both validation gates failed** (I.1); kept provisional pending the instructor discussion |
| Limited fine-tuning as an optional fallback (§6) | No training or fine-tuning | ADR-015 | Removed: no labelled data beyond the 69 pairs |
| Optional local VLM (§6) | Not used as detector or decision-maker (VLM probe: precision 0.064); geometric line tracing as the context stage | ADR-018, ADR-021, D.6.1 | Changed (**FB-4**, published evidence). **Line tracing failed its gate** (I.1); kept provisional pending the instructor discussion |
| OCR with PaddleOCR; simple KKS parser (§6) | PDF text layer first, otherwise RapidOCR with PP-OCRv5 mobile models; KKS validation with OCR-confusion correction; global tag association | ADR-019, ADR-020, D.4, D.5 | Changed runtime: PaddlePaddle took 515 s per A3 page; RapidOCR 25–52 s with the same KKS yield |
| Confidence check sends uncertain items to Review (§6) | Keep/accept thresholds with a Review band, tuned only on rule-development drawings | D.5, D.7 | Defined |
| Preprocessing and page rendering (§6) | Native scan resolution capped at 300 DPI; tiled inference; one canonical image for AI and UI | ADR-010, ADR-022, B.6 | Defined; A1 drawings identified and handled |
| Local deployment on the MacBook; Docker only if useful (§7) | supervisord runs the API and worker; PostgreSQL from Homebrew; no containers; one port 8000 | F.1, ADR-023, ADR-024, Figure 8 | Defined; Docker not used (no GPU access on macOS) |
| Background worker; parallel jobs "after runtime testing" (§7) | Procrastinate, one job per drawing, one worker process, no automatic retry, 10-minute watchdog, heartbeat recovery | ADR-004, ADR-005, B.4, I.2 | Selected and validated; one worker because two run 1.6× slower |
| Access over the local network, supervised (§7, §11) | Plain HTTP on the university Wi-Fi, reachable only during supervised sessions; CSRF check; anonymous cookie sessions with session-scoped data access | H.3, ADR-008, ADR-025 | Defined; unencrypted traffic recorded as an accepted risk |
| Three environments (§7) | Development, testing and demo with separate `.env`, database and data folder; demo from a release-tag worktree | F.3 | Made concrete |
| Testing strategy (§8) | Ten test levels including API contract, Playwright browser tests, failure and security tests; every requirement mapped to tests; CI vs local split | G.4.1 | Extended |
| AI-specific testing; 60% correctly assisted (§8) | Held-out `eval_set_v1`; item set = marks + unmatched detections; six outcomes; confidence intervals by drawing; false-Exclude breakdown | G.4.2 | Defined as a plan; false-Exclude cap and KKS-accuracy reference open (OQ8, OQ30) |
| Reference labels from engineering validation where available (§8) | Department's original/annotated pairs; unmarked = Exclude plus a discrepancy list; 13 + 13 development pairs excluded | A.7, D.9 | Defined |
| (Not in the proposal) Three-approach comparison | A1, A2, A3 and P on the same cached AI outputs and items | D.8, G.4.3 | Added (**FB-4**) |
| (Not in the proposal) Manual vs AI-assisted study | Owner, 2 × 5 matched drawings, manual condition = system with AI off; review timing recorded by the system | G.4.4, C.3 (E7, E20) | Added (**FB-5**) |
| Measurable targets: "< 3 s", 5–6 users, AI time to be decided (§8, §10) | p95 < 3 s at 6 sessions, designed for 10; ≤ 3 min per A3 page, ≤ 7 min per A1 page; ≤ 24 GB AI memory | A.6 | Made measurable; measured p95 0.24 s, A3 0.55–0.76 min, A1 1.27 min, 4.4 GB |
| Versioning, reproducibility, model updates, experiment tracking (§9) | Version set per run; manifests for models and exemplars; GitHub Actions CI; release gate with held-out re-evaluation; tag-based rollback; JSON experiment records | E.6, G.1–G.3, ADR-028, ADR-029, Figure 9 | Defined (**FB-3**); MLflow not needed |
| Simple local monitoring (§10) | JSON logs, a resource sampler, and a threshold summary with actions | H.6, ADR-027 | Defined |
| Persistent storage (§6) | Nine PostgreSQL tables with keys, constraints and indexes; system and user values side by side; full change log; raw, processed and output files kept apart | E.1–E.4, Figures 6–7 | Tables and transactions defined |
| Privacy and retention "as long as needed" (§11) | 7-day inactivity deletion, "Delete my data", per-file deletion; no backup of session data; logs without content | A.4 (FR-22, FR-23), E.5, H.5, ADR-026 | Defined |
| Permission to use company drawings (§11) | Confirmed for development, evaluation and the supervised demonstration | A.9 (A1) | Resolved |
| (Not in the proposal) Technical validation | Two experiments with preregistered gates; failed tests reported as failed | Section I; `Technical_Validation_1/`, `Technical_Validation_2/` | Added (rubric I) |

Unchanged from the proposal: no accounts or roles, local-only deployment, the local-first data policy, the 60% target, the minimum prototype, and classmates as test users only.

### Changes During the Architecture Work

Requirements and assumptions that changed after they were first approved. The body of this report states only the final values. The full record is kept in the project's working documents and history log, which are not part of this submission.

| Item | Original | Final | When | Reason |
|---|---|---|---|---|
| Upload input (A.2, FR-01) | PDF, PNG, JPG or TIFF | PDF only | Phase 2 | All department drawings are PDFs |
| Upload limits (FR-01) | Up to 5 files of up to 10 pages each | One single-page PDF per user at a time | Phase 6 | The owner's drawings are single-page; a short shared queue with one worker |
| A5 | The annotated output is a PDF even for image inputs | Not needed (PDF-only inputs) | Phase 2 | Follows from PDF-only input |
| NFR-02 | p95 < 3 s for all non-AI actions | p95 < 3 s for interactive actions and simple exports | Phase 2 | Large annotated exports might exceed 3 s |
| NFR-15 | Large exports measured separately, target to be set | No separate target needed | Phase 4 | All measured exports ≤ 0.15 s |
| NFR-03 | ≤ 3 min per page | ≤ 3 min per A3 page, ≤ 7 min per A1 page | Phase 4 | Many GT drawings are A1; measured 1.27 min per A1 page |
| Fine-tuning (A.8) | Limited fine-tuning as a justified fallback | No fine-tuning | Phase 3 | No labelled data beyond the 69 pairs |
| Field instruments (A.5, R03) | Include at Stage 1 if clearly a field instrument | Review at Stage 1; Stage 2 decides from the bubble code | Phase 3 | A Stage 1 Include could never be moved to Review by a controller code |
| Drawing sizes (B.6) | Most drawings A3 or smaller | About half of the GT drawings are A1 or larger | Phase 3 | Metadata scan of the owner's PDFs |
| Image libraries (ADR-010) | PyMuPDF only | PyMuPDF in the API; also OpenCV, scikit-image and skan in the worker | Phase 3 | Needed for preprocessing and Stage 3 |
| OCR runtime (ADR-019) | PaddleOCR on PaddlePaddle | RapidOCR with PP-OCRv5 mobile models | Phase 4 | 515 s vs 25–52 s per A3 page |
| Use of rule-development pairs (D.9) | Rule tests and tuning only | Also Technical Validation 1 | Phase 4 | Their marks give a reference; the held-out set stays untouched |
| Drawing states (A.3) | Uploaded, Saved for later and Reopened as states | Six stored states; Reopen is an action | Phase 5 | Drawing and job are created together; every edit is saved immediately |
| Queue order (B.4, ADR-004) | Per-session decreasing priority | First in, first out | Phase 6 | Each session has at most one waiting job |
| Session cookie (ADR-008) | `HttpOnly; SameSite=Lax` | Unchanged, but cannot be `Secure` over plain HTTP; CSRF header added | Phase 6 | Plain HTTP on the local network |
| Later stages vs earlier decisions (FR-06) | A later stage never changes an earlier Include or Exclude | Never flips Include ↔ Exclude, but conflict checks ("not installed", KKS–type conflict) send a Stage 1 decision to Review | Final review | A pump marked "not installed" would otherwise stay Include |
| 60% acceptance (A.7, G.4.2) | Over all evaluated items | Over all items **and** over the marked equipment alone | Final review | Excluding false detections alone could otherwise reach 60% |
| Upload (E1) | AI processing always runs | Optional `processing=manual`: render only, no AI | Final review | The manual condition of the review study needs it |
| Data split (D.9) | 13 unmarked, about 43 held-out pairs | 11 unmarked, 45 held-out pairs | Final review | The inventory found marks on 2 GT pairs counted as unmarked |
