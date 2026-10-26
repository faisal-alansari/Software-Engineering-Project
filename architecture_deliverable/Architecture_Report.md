# Architecture Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Student:** Faisal Alansari (26021259), individual project
**Deliverable:** Architecture Deliverable (implementation-ready technical architecture)

## Document Status

This report is updated after each approved phase of the architecture work. Sections that are not yet complete are marked clearly. No result, measurement or technology choice is stated here before it has been decided or measured.

| Section | Content | Status |
|---|---|---|
| A | Architecture requirements and design decisions | Complete for Phases 1–3: requirements, scope, ADR-001 to ADR-022. Further ADRs added in later phases. |
| B | System architecture and component design | Technology stack (including AI models), components, communication paths, background jobs and session isolation complete (Phases 2–3). Component diagram pending (Phase 8). |
| C | Interface and communication architecture | Not started (Phase 5) |
| D | AI/ML technical architecture | Complete for Phase 3 (design). Model choices are provisional until Technical Validation 1 (Phase 4). AI execution diagram pending (Phase 8). |
| E | Data and storage architecture | Not started (Phase 5) |
| F | Deployment and infrastructure architecture | Not started (Phase 6) |
| G | DevOps, MLOps and lifecycle architecture | Not started (Phase 6, evaluation plan in Phase 7) |
| H | Reliability, scalability, security and observability | Not started (Phase 6) |
| I | Architecture validation and technical feasibility | Not started (Phase 4) |
| – | Mandatory architecture diagrams | Not started (Phase 8, drafts earlier) |
| – | Proposal-to-Architecture Traceability Table | Started: requirement-level, Phase 2 technology and Phase 3 AI changes recorded |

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
| Drawing | One P&ID page. A multi-page PDF becomes several drawings. |
| Initial system status | Include, Exclude or Review, as suggested by the system. |
| Final user-confirmed status | Include or Exclude, as confirmed by the user. Stored separately from the initial system status. |
| Review (status) | The system does not have enough evidence for Include or Exclude, so a human decision is needed. |
| Verified drawing | A drawing that the user has approved after resolving all Review items. |
| KKS/tag | The identification code written next to equipment on the drawing. |

---

## A. Architecture Requirements and Design Decisions

### A.1 Users

| User | Description | Permissions |
|---|---|---|
| Prototype user | 5–6 users in total: classmates and the project owner. Each uses an anonymous browser session with no account. | All users have identical permissions. There are no roles. |
| Operator | The project owner. Runs, configures and maintains the system, and can delete data. | Host-level access. This is not an application role. |
| External VR company | Receives the final verified annotated P&IDs in the real-world workflow only. | No access to the system or its data. |

Classmates take part only in the supervised multi-user demonstration and testing: uploading drawings, running processing, reviewing results, exporting, and checking session isolation. They do not make engineering decisions, do not produce reference labels and do not evaluate AI accuracy.

### A.2 Scope

**In scope (full system):**

- Upload of scanned P&ID PDFs, including several files at once.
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
Uploaded → Queued → Processing → In review ⇄ Saved for later
                         │              ↓
                         │        Approved (verified) → Exported
                         ↓              ↓
                       Failed      Reopened → In review
                         ├─ Retry → Queued
                         └─ Review manually → In review (no detected items)
```

- One PDF page is one drawing for processing, review and approval.
- When an approved drawing is reopened, its previous export is marked as outdated, and the drawing must be approved again.
- A failed drawing can be retried, or reviewed manually by adding all equipment with Manual Add.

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
| FR-01 | Upload up to 5 PDF files at once, each at most 20 MB and 10 pages. Invalid, oversized or corrupted files are rejected with a clear message. | Proposal; refined (PDF-only since 2026-10-26) |
| FR-02 | Each PDF page becomes a separate drawing for processing, review and approval. | New |
| FR-03 | Processing runs in the background. The user sees the job status: Queued, Processing, Done, or Failed with a message. | Proposal |
| FR-04 | Detect equipment, with type, bounding box and confidence for each item. | Proposal |
| FR-05 | Extract KKS/tag text and associate it with items where feasible. Store the OCR value and its confidence. | Proposal |
| FR-06 | Apply progressive selection: Stage 1 type rules, then Stage 2 nearby text/OCR, then Stage 3 context-aware method. Only items still in Review move to the next stage. A later stage never overturns an earlier Include or Exclude. Unresolved items stay Review. | Professor feedback (point 4) |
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
| Pump, tank, expansion tank, vessel, heater, heat exchanger/cooler (R02) | Include | – | – | – |
| Operating filter, strainer or purifier (R26) | Review | Include if text confirms an operating unit | – | Review |
| Field instrument (R03) | Review: the symbol alone is not enough (amended 2026-10-26, see D.6) | Field codes (PT, LT, TT, FT, PI, TI, LI, FE, …) → Include. Controller, alarm or switch codes (PIC, FIC, PA, HOS, ZSC, GS, …) → Review (R24) | – | Review |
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
| NFR-02 | Response time (interactive actions) | 95% of normal interactive web/API requests under 3 s with 6 sessions while AI jobs are running. Simple PDF and CSV exports also aim to finish within 3 s. | Decided; clarified 2026-10-26 |
| NFR-03 | AI processing time | At most 3 minutes per page, all stages, single job | Provisional; confirmed in Phase 4 |
| NFR-04 | Background processing | AI jobs never block non-AI actions. Jobs beyond the safe parallel limit wait in a queue. | Decided; limit set in Phase 4 |
| NFR-05 | Session isolation | 0 cross-session file, job or result mix-ups | Decided |
| NFR-06 | Failure handling | 100% of AI and processing failures end in a controlled error or Review, and the application keeps running | Decided |
| NFR-07 | Data locality | No drawing or result leaves the host machine. No external AI services are used. | Decided |
| NFR-08 | Retention | Automatic deletion after 7 days of inactivity; user deletion is immediate | Decided |
| NFR-09 | Correctness | 100% of predefined status-update, annotation-synchronization and export (Include-only) tests pass | Decided |
| NFR-10 | Traceability | 100% of results record the model, rule-set and configuration versions | Decided |
| NFR-11 | Reproducibility | Clean setup from the README and the dependency/configuration files | Decided |
| NFR-12 | Resources | CPU, GPU, memory and time per page are recorded. Peak AI memory is at most 24 GB of the 36 GB available. | Decided; measured in Phase 4 |
| NFR-13 | Availability | No crash or restart during supervised demonstration sessions | Decided |
| NFR-14 | Browser support | Current desktop Chrome, Safari and Edge. Mobile and tablet are not required. | Decided |
| NFR-15 | Export generation time | Large or complex annotated P&ID exports are excluded from the 3 s target and measured separately. The criteria separating simple from large/complex exports, and the target, are set during Phase 4 validation. Exports must not slow other users' interactive actions below NFR-02. | Provisional; added 2026-10-26 |

### A.7 Evaluation and Acceptance Targets

- **Reference labels:** the department's existing pairs of original and annotated P&IDs. Only the original drawing goes into the system, and the output is compared with the annotated version.
  - A marked item counts as Include. An unmarked item counts as Exclude.
  - Some items are clearly supported by the criteria but unmarked in the annotation, such as an unmarked pump. These are reported separately as annotation discrepancies. They are not hidden and not relabelled.
- **Held-out set:** about 40–50 drawing pairs. The 13 pairs used to develop the updated criteria are excluded and are used only for rule development and regression tests.
- **Metrics:**
  - correctly assisted equipment cases, with a target of at least 60% for the final progressive system,
  - false Include rate, false Exclude rate and Review rate,
  - detection precision and recall,
  - OCR/KKS accuracy and tag-association accuracy, where implemented.
- **False Excludes** are broken down by rule ID, equipment type and stage. The maximum acceptable false-Exclude rate is set after baseline testing.
- **Three-approach comparison:** type-only rules, rules plus nearby text, and the context-aware method are each evaluated independently on the same held-out drawings, together with the combined progressive pipeline.
- **Manual vs AI-assisted review study:** done by the project owner on two comparable sets of drawings, matched by complexity. It measures total completion time, correction time, missed equipment, false exclusions and final output quality.
- Classmates' actions are never used as labels or as evidence of AI accuracy.

The detailed evaluation design is defined in Section G.

### A.8 Deployment Constraints

- Individual, one-semester project.
- One host machine: MacBook Pro, Apple M4 Max, 36 GB unified memory, macOS. Other devices are browser clients on the local network.
- No cloud deployment and no paid external AI APIs.
- Existing pretrained models only, used as published. No model is trained or fine-tuned (ADR-015; amended 2026-10-26, previously "limited fine-tuning only as a justified fallback").
- Available company data: 44 GT and 25 ST pairs of original and annotated drawings, and no other drawings. Their use is fixed in D.9.
- Confidential company drawings stay on the host machine.
- The equipment-selection criteria belong to the department and are not formally approved.

### A.9 Assumptions

- A1. Company P&IDs may be used for development, evaluation and the supervised demonstration. This has been confirmed by the project owner.
- A2. The department's annotated drawings show real selection decisions, but they may be incomplete.
- A3. Manually added items take Include or Exclude only, not Review.
- A4. A job interrupted by a restart is marked as Failed and can be retried.
- A5. *Withdrawn (2026-10-26):* uploads are PDF-only, so the case of an image input no longer exists.
- A6. The draft rules are used as they are in the prototype. They are labelled as needing engineering validation and are not presented as company policy.

### A.10 Limitations and Accepted Risks

- There is no access control beyond anonymous sessions, even though company drawings are shown during the demonstration. This risk is accepted and reduced by the local network and supervised use.
- The rules are not validated by engineers.
- Labels taken from the annotations may make the false Include rate look higher than it is.
- The workflow study has a single participant, who also built the system.
- No public pretrained detector covers all required equipment types, and no fine-tuning is done. Major equipment relies on one-shot detection from example crops; types without any detector are added with Manual Add. Accuracy on the company's drawings is unknown until Phase 4.
- The held-out evaluation set contains only about 6 ST drawings, so ST results have low statistical weight.
- Line tracing for the context stage is sensitive to scan noise; uncertain cases stay Review.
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
| OQ5 | Safe number of parallel AI jobs; confirmation of the 3 min/page target | Phase 4 |
| OQ6 | Coverage and accuracy of major-equipment detection (OWLv2 with example crops), compared with template matching and a local VLM | Phase 4 (Technical Validation 1) |
| OQ7 | Stage 3 method: geometric line tracing selected provisionally (ADR-021); reliability tracked as OQ21 | Phase 4 |
| OQ8 | Maximum acceptable false-Exclude rate | After baseline testing |
| OQ9 | Procrastinate with PostgreSQL 18, psycopg 3 and Python 3.13; synchronous AI tasks; detection of jobs stalled by a crash or restart | Phase 4 |
| OQ10 | How the 10-minute limit per drawing is enforced | Phase 4 |
| OQ11 | Criteria separating simple from large/complex exports and the NFR-15 target; interactive latency while an export runs | Phase 4 |
| OQ12 | Browser memory and clarity with the full-resolution page image; when to switch to the tile fallback | Phase 4 |
| OQ13 | *Closed (Phase 3):* render at min(native scan DPI, 300 DPI) (ADR-022) | – |
| OQ14 | *Closed (Phase 3):* all selected AI libraries have Python 3.13 builds for Apple silicon; all models run inside the worker, with no separate model process. The in-process library check continues as OQ19. | – |
| OQ15 | Creating drawings and queueing their jobs in one database transaction | Phase 4 |
| OQ16 | Accuracy of the conversion between page-image pixels and PDF coordinates, including rotated pages | Phase 4 |
| OQ17 | Accuracy of the `dimtri009` detector on real company scans (it was probably trained on synthetic drawings) | Phase 4 (Technical Validation 1) |
| OQ18 | Exact KKS pattern used in the company's drawings | Rule-engine implementation, from the 13 rule-development pairs |
| OQ19 | PyTorch and PaddlePaddle in one Python 3.13 process on macOS (possible OpenMP conflict; fallback RapidOCR) | Phase 4 |
| OQ20 | Processing time for A1 pages; whether NFR-03 needs a target per page size | Phase 4 |
| OQ21 | Reliability of line tracing on scanned drawings | Phase 4 |
| OQ22 | Quality of the existing PDF text layers and the rule for using them instead of OCR | Phase 4 |

### A.12 Architecture Decision Records (ADRs)

All ADRs below were accepted on 2026-10-26. Each lists the selected option, the alternatives considered, the trade-offs and rationale, and how it is validated. Requirement-level scope decisions are listed in the Traceability Table.

**ADR-001 — Modular monolith with separate worker processes.**
- *Decision:* one Python codebase running as an API server process and one or more background worker processes, sharing PostgreSQL and the file store. The AI pipeline runs inside the worker.
- *Alternatives:* separate services (API, worker, AI model server over HTTP).
- *Rationale / trade-offs:* simplest to build, test and deploy for one developer; slow AI work cannot block interactive requests (NFR-02, NFR-04). Less independent scaling, which 6–10 users do not need. A Stage 3 method needing its own model process would require a new ADR (OQ14).
- *Validation:* Technical Validation 2 (API → database → job).

**ADR-002 — FastAPI on Uvicorn.**
- *Decision:* FastAPI 0.162 with Pydantic 2.14 schemas, served by Uvicorn 0.54.
- *Alternatives:* Django (heavier, includes admin and ORM); Flask (validation and schemas written by hand).
- *Rationale / trade-offs:* typed request/response schemas and generated OpenAPI documentation support the interface contracts in Section C. CPU-heavy synchronous work shares Python's interpreter lock (OQ11).
- *Validation:* Technical Validation 2.

**ADR-003 — PostgreSQL 18 as the single database.**
- *Decision:* PostgreSQL 18 stores all application data and the job-queue tables.
- *Alternatives:* PostgreSQL 17 (equivalent here); SQLite (only one writer at a time).
- *Rationale / trade-offs:* the API and the workers write concurrently; one database to back up. A database server must run on the host.
- *Validation:* Technical Validation 2.

**ADR-004 — Procrastinate as the background job queue (project owner's decision).**
- *Decision:* Procrastinate 3.10 on the existing PostgreSQL. One job per drawing; sessions take turns through decreasing per-session priority; no automatic retry; 10-minute limit per drawing; hourly cleanup as a periodic task; the drawing record, not the job record, is the status shown to users.
- *Alternatives:* a custom PostgreSQL job table (`SELECT … FOR UPDATE SKIP LOCKED`); Celery or Dramatiq with Redis; FastAPI in-process background tasks.
- *Rationale / trade-offs:* an established library reduces custom code and maintenance and adds no new service; retries, periodic tasks and worker handling are built in. The system depends on the library's behaviour and on its running synchronous AI code in a thread.
- *Validation:* Phase 4 checks compatibility, stalled-job recovery, the time limit and transactional queueing (OQ9, OQ10, OQ15).

**ADR-005 — N worker processes with models loaded once.**
- *Decision:* each worker process runs one job at a time and loads the models at startup. N = 1 initially; the final N comes from Phase 4 measurements (OQ5).
- *Alternatives:* one process with a thread pool; a new process for every job.
- *Rationale / trade-offs:* predictable memory (about N × model size, within the 24 GB limit of NFR-12) and simple failure isolation; throughput limited by one laptop.
- *Validation:* Technical Validation 1 (memory and time per page).

**ADR-006 — React + TypeScript single-page application with react-konva.**
- *Decision:* React 19.3 and TypeScript built with Vite 8.3; react-konva 19.3 / Konva 10.9 for drawing, moving and resizing boxes; TanStack Query 5 for server data and polling; React Router 7; Node.js 24 LTS for building.
- *Alternatives:* server-rendered pages (Jinja2 + HTMX) with plain Konva.js; Streamlit or Gradio; plain `fetch` instead of TanStack Query.
- *Rationale / trade-offs:* the standard way to build an interactive canvas that stays in sync with stored data (FR-10, FR-11, FR-16); adds TypeScript and a build step.
- *Validation:* Phase 4 browser memory and clarity check (OQ12).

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

**ADR-009 — Local filesystem storage with UUID paths.**
- *Decision:* one data root on the host, one directory per session, paths built only from server-generated UUIDs. The database stores each file's relative path, SHA-256 and size.
- *Alternatives:* MinIO object storage; storing PDFs inside PostgreSQL.
- *Rationale / trade-offs:* simple, local (NFR-07) and safe against manipulated filenames. Database and files must be kept consistent on deletion.
- *Validation:* Technical Validation 2 (save and retrieve).

**ADR-010 — One canonical page image, two-level display, PyMuPDF only, PDF-only input.**
- *Decision:* uploads are PDF only. PyMuPDF renders each page once into a grayscale PNG used by both the AI and the review screen, plus a lower-resolution overview rendered from the PDF. Boxes are stored in page-image pixels and converted to PDF coordinates only at export. No other image library unless Phase 3 or 4 shows a need.
- *Alternatives:* rendering the PDF in the browser with PDF.js; a tile pyramid from the start; a single image without overview; Pillow for image inputs and downscaling.
- *Rationale / trade-offs:* one coordinate system everywhere, so boxes always line up (FR-10, FR-11, FR-20). Readable zoom on small symbols and tags for A3-size drawings. The full-resolution image is loaded whole when zoomed in; if this is too heavy, a tile fallback built from PyMuPDF clipped renders keeps the same coordinates.
- *Validation:* Phase 4 browser memory (OQ12) and coordinate round-trip accuracy (OQ16); resolution chosen in Phase 3 (OQ13, ADR-022).
- *Amended (Phase 3, 2026-10-26):* the AI worker also uses OpenCV (headless), scikit-image and skan for preprocessing and Stage 3 line tracing (ADR-021). The API process still uses PyMuPDF only. Many GT drawings are A1 or larger, so the tiled display is likely needed for them (B.6).

**ADR-011 — Shared in-process rule engine.**
- *Decision:* the deterministic rules are a versioned Python library in the shared domain package, called by both the worker and the API.
- *Alternatives:* rules only in the worker; a separate rules service.
- *Rationale / trade-offs:* one rule set without drift; immediate rule re-suggestion after a type correction (FR-13); rule-set version recorded with every result (FR-25).
- *Validation:* rule unit and regression tests on the 13 rule-development pairs (Section G).

**ADR-012 — Synchronous export generation.**
- *Decision:* the API generates the annotated PDF and both CSV files when requested. Simple exports aim for under 3 s (NFR-02); large or complex annotated exports are measured separately (NFR-15).
- *Alternatives:* export as a background job.
- *Rationale / trade-offs:* simple and immediate for a task that needs no AI; CPU-heavy PDF work could slow other requests.
- *Validation:* Phase 4 export timing and interactive latency during export (OQ11). Fallback: more API processes, or export as a job.

**ADR-013 — Python 3.13, uv, separated AI dependencies, version policy.**
- *Decision:* Python 3.13 managed by uv with a lock file. AI libraries are in a separate dependency group, and a test checks that the API never imports them. This report states major.minor versions; exact versions are pinned in lock files and recorded in the validation evidence.
- *Alternatives:* Python 3.12 or 3.14; a separate worker environment from the start; no separation; exact patch versions fixed now.
- *Rationale / trade-offs:* Python 3.13 is the newest version with PaddlePaddle builds for Apple silicon, keeping the proposal's OCR candidate open; the API stays light (NFR-11). Phase 3 confirmed that all selected AI libraries have Python 3.13 builds for Apple silicon (OQ14 closed).
- *Validation:* clean-checkout setup (Section F); versions recorded in Section I.

**ADR-014 — SQLAlchemy 2.1 with Alembic migrations.**
- *Decision:* SQLAlchemy 2.1 ORM and Alembic 1.20 migrations, using the psycopg 3 driver also used by Procrastinate.
- *Alternatives:* SQLModel; raw SQL with psycopg.
- *Rationale / trade-offs:* standard tooling with versioned schema changes; one more layer to learn.
- *Validation:* Technical Validation 2.

The following ADRs were accepted on 2026-10-26 in Phase 3. ADRs marked *provisional* are confirmed or revised after Technical Validation 1.

**ADR-015 — Pretrained models only, no fine-tuning (project owner's decision).**
- *Decision:* no model is trained or fine-tuned. Models are used as published, adjusted only by configuration (thresholds, tiling) and example crops.
- *Alternatives:* limited fine-tuning on 10–15 labelled company drawings plus public datasets; fine-tuning on public datasets only.
- *Rationale / trade-offs:* the 69 available drawing pairs are needed for examples, rule development and evaluation, so no labelled training data exists. No training pipeline to maintain. Detection quality is limited to what pretrained models achieve; gaps are covered by Manual Add and Review.
- *Validation:* Technical Validation 1 shows the resulting coverage.

**ADR-016 — `dimtri009` RF-DETR detector for valves, fittings and instruments (provisional).**
- *Decision:* `dimtri009/rfdetr-pid-detector` (RF-DETR Base, Hugging Face revision `bc41b7c`, `rfdetr` 1.11, PyTorch 2.14 on Apple MPS), on overlapping 1280 px tiles; keep threshold 0.30, accept threshold 0.60.
- *Alternatives:* `ch-hristov/p-id-symbols` (YOLOv5, same classes, no licence stated); `DanielCerda/pid_yolov8` (5 classes); example-based OWLv2 detection for valves as well; a local VLM.
- *Rationale / trade-offs:* the only public pretrained detector covering the valve, fitting and instrument rows broadly; Apache-2.0. It was probably trained on synthetic drawings, so its accuracy on real scans is unknown (OQ17).
- *Validation:* Technical Validation 1.

**ADR-017 — OWLv2 one-shot detection with an example library for major equipment (provisional, project owner's decision).**
- *Decision:* OWLv2 (`google/owlv2-base-patch16-ensemble`, `transformers` 5.21) image-guided detection on a 150 DPI copy of the page, using a versioned library of 3–5 crops per class (pump, tank/vessel, heater, heat exchanger/cooler, filter/strainer, motor) cut by the project owner from the 13 unmarked drawings.
- *Alternatives:* template matching; VLM grounding (Qwen3.5-9B / Qwen3-VL); text-prompted open-vocabulary detectors; Manual Add only.
- *Rationale / trade-offs:* no pretrained detector covers these types and fine-tuning is excluded. Example crops capture the company's drawing style without training. No published P&ID evidence, so template matching and a VLM probe are measured against it. Crops are confidential and stay outside Git; their manifest hash is versioned (FR-25).
- *Validation:* Technical Validation 1.

**ADR-018 — A local VLM is not the primary detector or decision-maker (project owner's decision).**
- *Decision:* a local VLM used alone to find equipment and decide Include/Exclude/Review is rejected as the primary approach. It is used only in the Technical Validation 1 probe and as the Stage 3 alternative.
- *Alternatives:* VLM-only pipeline; VLM second opinion on every item.
- *Rationale / trade-offs:* published benchmarks show very poor box accuracy and near-chance connectivity reading for small VLMs on schematics; decisions would not be traceable to rule IDs (FR-07); A1 pages would need hundreds of VLM calls (D.2).
- *Validation:* VLM probe in Technical Validation 1.

**ADR-019 — PDF text layer first, PaddleOCR PP-OCRv5 otherwise (project owner's decision).**
- *Decision:* use the PDF's own words (PyMuPDF) when the page has a usable text layer; otherwise PaddleOCR 3.7 PP-OCRv5 server models on CPU, on overlapping tiles with 0° and 90° passes. RapidOCR (same models through ONNX Runtime) is the fallback.
- *Alternatives:* Apple Vision through `ocrmac`; docTR; EasyOCR; Tesseract; Surya (restrictive weights licence); VLM-based OCR.
- *Rationale / trade-offs:* the proposal's candidate; Apache-2.0; Python 3.13 builds for Apple silicon. CPU only, so OCR may dominate time on A1 pages (OQ20); possible library conflict with PyTorch (OQ19).
- *Validation:* Technical Validation 1.

**ADR-020 — Global tag association with KKS validation.**
- *Decision:* one-to-one matching of items and text (Hungarian algorithm) with a geometric cost, a maximum distance of 3 × the symbol diagonal and a 15% ambiguity margin; KKS pattern validation with position-based character correction. Ambiguous or invalid links fill no KKS automatically.
- *Alternatives:* nearest text per symbol; leader-line tracing; VLM association.
- *Rationale / trade-offs:* deterministic and explainable; prefers an empty KKS over a wrong one, which the user fills manually (FR-14).
- *Validation:* association accuracy on the held-out set (Section G).

**ADR-021 — Stage 3 by geometric line tracing (provisional, project owner's decision).**
- *Decision:* trace the drawing's lines as a skeleton graph (OpenCV 5.0, scikit-image 0.26, skan 0.13) from each undecided valve and classify where its branches end (D.6.1), in-process in the worker.
- *Alternatives:* local VLM on a crop with a fixed answer set (would need a local model service and a new ADR); hybrid geometry + VLM agreement; learned topology models (no released weights); nearest-neighbour heuristics.
- *Rationale / trade-offs:* deterministic, explainable, cannot invent equipment, no new service. Scan noise and crossing lines can break traces; such items stay Review (OQ21). If Phase 4 results are not satisfactory, the VLM or hybrid alternative is explored.
- *Validation:* Technical Validation 1; three-approach comparison (Section G).

**ADR-022 — Render resolution min(native, 300 DPI) and tiled inference (project owner's decision).**
- *Decision:* the canonical page image is rendered at the native scan resolution, capped at 300 DPI and never upscaled. Valve/instrument detection and OCR run on overlapping tiles; major-equipment detection runs on a 150 DPI copy.
- *Alternatives:* fixed 200 DPI (small KKS text about 24 px high, risking OCR); native resolution (A1 pages of 124–175 MP).
- *Rationale / trade-offs:* 3 mm text stays about 35 px high for OCR. A1 pages remain about 70 MP, so time per page (OQ20) and browser display (OQ12) are checked in Phase 4.
- *Validation:* Technical Validation 1 timing on A3 and A1 pages; Phase 4 browser test.

---

## B. System Architecture and Component Design

The component diagram is drawn in Phase 8. The AI models and algorithms inside component C5 are specified in Section D.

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
| Major-equipment detector | OWLv2 `google/owlv2-base-patch16-ensemble` with `transformers`, image-guided queries from an example library (ADR-017, provisional) | 5.21 |
| Text | PDF text layer (PyMuPDF); otherwise PaddleOCR PP-OCRv5 on PaddlePaddle (CPU); RapidOCR with ONNX Runtime as fallback (ADR-019) | 2.0 / 3.7 / 3.3; 3.10 / 1.31 |
| Image processing and Stage 3 | OpenCV (headless), scikit-image, skan, NumPy (ADR-021) | 5.0 / 0.26 / 0.13 / 2.5 |
| Tag matching | SciPy (ADR-020) | 1.18 |
| Tiling | SAHI or in-house tiler (chosen at implementation) | 0.12 |
| Logging and metrics | Section H (Phase 6) | – |

### B.2 Components

| # | Component | Technology / location | Responsibility | Inputs → Outputs | Depends on | Failure behaviour |
|---|---|---|---|---|---|---|
| C1 | Web UI | React application in the user's browser | Upload; drawing list and status; review canvas (overview and full resolution, add/move/resize boxes, "Not equipment"); item panel (type, KKS, status, rule ID, reason); save for later; approval with warnings; reopen; exports; "Delete my data"; counters | User actions, JSON, page images → REST/JSON requests, uploads | C2 | Shows the API's error message; never holds authoritative state and re-fetches after every change |
| C2 | API server | FastAPI on Uvicorn, process on the host | HTTP entry point containing modules C2.1–C2.7 | HTTP requests with session cookie → JSON, images, files | C3, C6, C7 | 4xx with a clear message for invalid input; unexpected errors logged as 500 while the process keeps running |
| C2.1 | Session module | Inside C2 | Create, validate and renew the session cookie; resolve the session ID | Cookie → session ID | C3 | Invalid or expired token → new empty session |
| C2.2 | Upload and validation | Inside C2 | Validate PDFs, store originals, create one drawing per page, queue jobs fairly (FR-01, FR-02) | Files → drawings, queued jobs | C3, C7, Procrastinate | Invalid files rejected; nothing partial stored |
| C2.3 | Review service | Inside C2 | Status changes, Manual Add, box edits, "Not equipment", type correction with rule re-suggestion, KKS edits, change log, counters (FR-09 to FR-17, FR-24) | Edits → updated items, change-log entries | C3 | Transaction rolled back; no partial edit |
| C2.4 | Workflow service | Inside C2 | Drawing state machine, approval gate, reopen, retry or manual review of failed drawings (FR-18, FR-19, FR-21) | Actions → state changes, re-queued jobs | C3, Procrastinate | Illegal transition → 409 with the reason |
| C2.5 | Export service | Inside C2, synchronous | Annotated PDF on a copy of the original, CSV of all items, CSV of Include items; outdated marking on reopen (FR-20) | Approved drawing → export files | C3, C7, PyMuPDF | Error message; drawing stays approved; export can be retried |
| C2.6 | Data deletion | Inside C2 | "Delete my data" (FR-22) | Request → empty session | C3, C7 | Files deleted after the database commit; leftovers removed by the cleanup task |
| C2.7 | File delivery | Inside C2 | Serve page images and exports after the session check | Resource ID → file | C3, C7 | Other session's or missing file → 404 |
| C3 | Shared domain library | Python package used by C2 and C4 | Data models; session-scoped data access; drawing state machine; rule engine (versioned rules, Stage 1–2 logic, rule IDs and reasons); file-store helper; version registry (FR-25) | Domain calls → domain objects, rule decisions | C6, C7, C8 | Errors raised to the caller |
| C4 | Worker | Procrastinate worker process(es) on the host | Process one drawing: render page images → AI pipeline → rule stages → store items with versions → In review or Failed; 10-minute limit; hourly cleanup task (FR-03, FR-06, FR-08, FR-23) | Job (drawing ID) → items, images, status | C3, C5, C6, C7, C8 | Any error → drawing Failed with a message; Stage 2/3 failure → items stay Review |
| C5 | AI pipeline | Python modules running inside C4 (`ai` dependency group) | Rendering inputs, preprocessing, two detectors and merge, text layer / OCR, KKS parsing, tag association, Stage 3 line tracing, each with a fixed Pydantic output format so models can be swapped (FR-04 to FR-06); intermediate results cached per drawing (Section D) | Canonical page image, 150 DPI copy, PDF page, example library + configuration → detections, text tokens, tag links, context evidence | Local model files (loaded offline), example library, C3, C8 | Step exceptions and time-budget overruns become a controlled failure or Review (D.7) |
| C6 | Database | PostgreSQL 18 on the host | Application data and job-queue tables (schema in Section E) | SQL | – | If unavailable: API returns 503, workers wait |
| C7 | File store | Local filesystem | Original PDFs (never modified), page images, exports; one directory per session | File I/O | – | Disk errors become controlled failures |
| C8 | Configuration and versions | YAML files in Git, `.env` | Thresholds, resolution rule, tiling, stage on/off flags, step time budgets, model identifiers and revisions, example-library manifest hash, rule-set version, limits | – | – | Invalid configuration or a missing model file → the process does not start |
| C9 | Evaluation harness | Offline command-line tool | Runs the AI pipeline and rules on the held-out set; reruns the four stage configurations on the same cached AI results (D.8); metrics (Section G) | Evaluation set → metrics, experiment logs | C3, C5, C8 | – |
| C10 | Logging and metrics | Section H (Phase 6) | Logs, request and job timings, resource usage | Events from C2, C4 → logs, metrics | – | – |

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

Endpoints and request/response schemas are defined in Section C (Phase 5).

### B.4 Background Processing

- **One job per drawing.** On upload, the API checks each PDF, stores it unchanged, creates one drawing per page and queues one job per drawing in the same database transaction (to be confirmed in Phase 4, OQ15).
- **Status.** The drawing record is the only status shown to users. The job record is linked to it but internal.
- **Workers.** N worker processes, each running one job at a time with models loaded once. N = 1 initially, set from Phase 4 measurements (OQ5).
- **Order.** Sessions take turns page by page: each new job gets a lower priority than the jobs its session already has waiting.
- **Limits and failures.** 10 minutes per drawing; exceeded → Failed with "timed out". No automatic retry: the user chooses Retry or manual review (FR-21). A job interrupted by a crash or restart is detected when a worker starts and marked Failed (A4).
- **Cleanup.** An hourly worker task deletes sessions inactive for 7 days, with their files (FR-23).
- **Capacity.** One upload can contain up to 50 pages. With one worker and the provisional 3 minutes per page, that is about 2.5 hours of processing; turn-taking keeps other users' first pages moving. Real figures come from Phase 4.

### B.5 Session Isolation

- On the first visit, the API creates a random 256-bit token and sends it in an `HttpOnly; SameSite=Lax` cookie. The database stores only its SHA-256 hash. Each visit renews it for 7 days, matching the 7-day data deletion.
- Every user-facing database query goes through a data-access layer that requires the session ID. A request for another session's drawing, item, image or export returns 404.
- Files are stored per session under paths made from server-generated UUIDs; uploaded filenames are stored only as text. Files are delivered only through the API after the session check.
- A worker job carries only the drawing ID; the worker finds the session from the database and writes only inside that session's directory.
- Automated cross-session tests check that one session cannot list, read, change, approve, export, download or delete another session's data (NFR-05).

### B.6 Page Images and Coordinates

- The worker renders each PDF page once into a grayscale PNG. The AI and the review screen use the same image, so a box has the same coordinates everywhere. The resolution is the native scan resolution capped at 300 DPI (ADR-022).
- A smaller overview is also rendered from the PDF for the zoomed-out view; the full-resolution image is loaded when the user zooms in to read symbols and tags.
- *Amended (Phase 3, 2026-10-26):* the earlier assumption that most drawings are A3 or smaller holds for the ST drawings but not for the GT drawings. About half of the GT drawings are A1 or larger, scanned at about 400 DPI (D.1). Canonical images are about 17 MP for A3 and about 70 MP for A1, so the tiled display below is likely needed for A1 pages (OQ12).
- At export, box coordinates are converted from pixels to PDF points (points = pixels × 72 ÷ DPI, with a correction for rotated pages), and the marks are drawn on a copy of the original PDF page.
- If the full-resolution image proves too heavy for the browser (OQ12), the fallback is a set of image tiles rendered by PyMuPDF with the same coordinates. Coordinate accuracy is checked in Phase 4 (OQ16).

## C. Interface and Communication Architecture

*Not started (Phase 5).*

## D. AI/ML Technical Architecture

The AI pipeline is component C5. It runs in-process inside the worker (C4), one drawing per job, with models loaded once per worker (ADR-005). No model is trained (ADR-015). All model choices are **provisional until Technical Validation 1** (Section I). Values marked *estimate* are not measurements. The AI execution diagram is drawn in Phase 8.

### D.1 Input Characteristics

A read-only metadata scan of the original drawings (2026-10-26) found:

| Group | Page size | Native scan resolution |
|---|---|---|
| ST drawings (all but one) | A3 landscape (1191 × 842 pt) | 300 DPI (4,963 × 3,509 px) |
| About 12 GT drawings | A3 / A4 and long A3-height sheets | 300 DPI |
| About 17 GT drawings | A1 or extended A1 (2,384–3,371 × 1,684 pt) | About 400 DPI (13,246–18,727 × 9,356 px) |
| About 6 GT drawings | A1 at 200 DPI; small pages at 123–150 DPI; one very large sheet at 96 DPI | 96–200 DPI |
| About 11 drawings | No embedded scan identified (probably vector content); checked in Phase 4 | – |

Several PDFs contain a text layer; its quality is checked in Phase 4 (OQ22).

### D.2 Model Selection and Class Coverage

| Candidate | Major equipment (pump, tank, heater, heat exchanger) | Valves | Instruments | Fittings | Usable without training | Decision |
|---|---|---|---|---|---|---|
| `dimtri009/rfdetr-pid-detector` (RF-DETR Base, 32 classes, Apache-2.0) | None | 10 types | Field, panel, aux panel | Blinds, reducer, flange | Yes | **Selected** for valves, fittings, instruments (ADR-016) |
| OWLv2 one-shot (Apache-2.0) | Any type with example crops | – | – | – | Yes | **Selected** for major equipment (ADR-017) |
| Template matching (OpenCV) | Any type with example crops | – | – | – | Yes | Compared in Technical Validation 1 |
| Local VLM grounding (Qwen3.5-9B / Qwen3-VL) | By prompt | – | – | – | Yes | Probe in Technical Validation 1 only (ADR-018) |
| `DanielCerda/pid_yolov8`; Roboflow RF-DETR Small model | Pump only; heat exchanger only | 4–6 types | DCS, tag (Roboflow) | None | Partly | Rejected: too narrow |
| Relationformer / DTRT (P&ID topology models) | Coarse classes | – | – | – | No released weights | Rejected |

No public pretrained P&ID detector covers both major equipment and valves/instruments, which confirms the professor's observation. A local VLM alone was rejected as the primary approach (ADR-018): in the published OmniSch 2026 schematic benchmark, every VLM had symbol box IoU below 0.3% and Qwen3-VL-8B scored about 0 on connectivity, a VLM gives no per-item score, its decisions would not be traceable to rule IDs (FR-07), and A1 pages would need hundreds of VLM calls.

### D.3 Execution Pipeline

```text
PDF page (original, never modified)
 1. Render (PyMuPDF): canonical grayscale PNG at min(native, 300) DPI; 150 DPI copy; overview
 2. Preprocess: 3-channel copies for detectors; binarised copy for Stage 3 only
 3. Detect: 3a RF-DETR on 1280 px tiles (20% overlap) of the canonical image
            3b OWLv2 image-guided queries (example library) on 960 px tiles of the 150 DPI copy
            3c merge: canonical pixels, per-class NMS, cross-detector type conflicts
 4. Text: PDF text layer if usable, else PP-OCRv5 on tiles (0° and 90° passes), de-duplicate, merge split tags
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
| Major-equipment detection | OWLv2 `google/owlv2-base-patch16-ensemble`, image-guided | Revision pinned at implementation; `transformers` 5.21 | PyTorch 2.14, MPS | 960 px tile + example crop → boxes, similarity score |
| Example library | 3–5 crops per class from the 13 unmarked drawings | `exemplars_v1` (manifest hash) | – | – |
| Text layer | PyMuPDF `get_text("words")` | 2.0 | CPU | PDF page → words with boxes |
| OCR | PaddleOCR PP-OCRv5 server detection and recognition | PaddleOCR 3.7, PaddlePaddle 3.3 | CPU only | Tile (0° and 90°) → polygons, text, score |
| OCR fallback | RapidOCR with the same models (ONNX) | 3.10, ONNX Runtime 1.31 | CPU | As above |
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
| Usable text layer | ≥ 20 words in the drawing area | Otherwise OCR |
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
| 2. Type + nearby text | Linked text (score ≥ 0.80) | R03 Include (field codes such as PT, LT, TT, FT); R24 Review (controller, alarm, switch codes); R20/R31 "not installed" → Exclude; R26 Include if text confirms an operating unit; R23 Review on KKS–type conflict |
| 3. Context | Line-tracing evidence | R04 Include; R06 Exclude; R07 Exclude; R08/R10 Include only if the role is established; otherwise Review |
| Engineer | – | R11, R23, R25, R27, R28, R29, R30: always Review |

**Instrument handling (owner's decision, 2026-10-26).** Instrument symbols stay Review at Stage 1, because a Stage 1 Include could never be moved to Review by a controller code read at Stage 2 (FR-06). Stage 2 decides from the code in the bubble.

#### D.6.1 Stage 3: geometric line tracing (provisional)

1. Mask out all detected symbol and text boxes from the binarised page so only lines remain.
2. Thin the lines (scikit-image) and build a graph of junctions, endpoints and branches (skan); drop very short noise branches.
3. Measure stroke continuity and width along branches: regular gaps → dashed signal line; thicker strokes → candidate main process line.
4. Snap each undecided valve to the graph at its box edges.
5. From each side, follow the branch outward, passing through other symbol boxes, until an instrument bubble, equipment, open end, vent/drain symbol, main line junction or maximum length.
6. Classify: both sides lead only to instruments or dashed lines → Exclude (R06); one side ends at an open end, vent or drain → Exclude (R07); on a continuous line between equipment or main lines → Include (R04); otherwise Review.

The method is deterministic, explainable and cannot invent equipment. Published classical pipelines report about 88–96% line recall/precision on P&IDs but only 65% on noisy scans, so reliability on the company drawings is tested in Phase 4 (OQ21). If unsatisfactory, a local VLM answering only from {main path, instrument branch, drain/vent end, Review}, or a hybrid accepting the VLM only when it agrees with the geometry, is explored under a new ADR.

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

Cases needing context are the R04/R06/R07/R09 manual-valve rows and the R08/R10 drain, bypass and recirculation rows. Metrics and the evaluation protocol are defined in Section G.

### D.9 Data Use

| Set | Drawings | Use | Never used for |
|---|---|---|---|
| Pairs whose annotated copy has no marks (4 GT + 9 ST) | 13 | Example crops; Phase 4 test drawings | Evaluation |
| Rule-development pairs (3 GT + 10 ST) | 13 | Rule regression tests; threshold tuning | Reported results |
| Remaining marked pairs (about 37 GT + 6 ST) | ~43 | Held-out evaluation only | Tuning, example crops, thresholds |

Example crops are confidential: they stay in the local data directory, and only their manifest (class, source drawing, box, DPI, SHA-256) is kept in Git. A change of the example library is versioned and evaluated like a model change.

### D.10 Resources and Runtime (estimates, measured in Phase 4)

| Item | Estimate |
|---|---|
| Memory per worker | About 3–6 GB (RF-DETR about 1 GB, OWLv2 about 1 GB, PaddleOCR about 1–2 GB, page images up to about 0.3 GB), within the 24 GB limit (NFR-12); N = 2–3 workers may be possible (OQ5) |
| A3 page at 300 DPI (about 17 MP) | About 1 minute or less |
| A1 page at 300 DPI (about 70 MP) | About 2–4 minutes; OCR on CPU is the largest part |

The 3 min/page target (NFR-03) is plausible for A3 pages and uncertain for A1 pages (OQ20). Known runtime risks: some RF-DETR operations fall back from MPS to CPU, and PyTorch and PaddlePaddle may conflict in one process on macOS (OQ19, fallback RapidOCR). A local VLM is not part of the production pipeline, so no model server is needed and ADR-001 is unchanged.

### D.11 Validation Plan for the AI Choices

Technical Validation 1 (Section I) tests on 3–5 of the 13 unmarked drawings (at least one ST A3, one GT A3 and one GT A1):

- `dimtri009` on valves, fittings and instruments;
- OWLv2, template matching and a VLM probe (Qwen3.5-9B or Qwen3-VL) on major equipment;
- PP-OCRv5 and the text layer on KKS tags;
- line tracing on a sample of manual valves;
- time per page and step, peak memory, MPS vs CPU, and installation in one Python 3.13 environment.

Decision gates: if `dimtri009` misses most visible valves, use OWLv2 example crops or the VLM for them; if OWLv2 is clearly weaker than an alternative, switch to it (revised ADR-017), or rely on Manual Add if all are weak; if line tracing is unreliable, explore the VLM or hybrid; if time is over budget, reduce tiling, use mobile OCR models or set a per-size target. Before release, every change of model, example library, threshold or rule set is evaluated on the held-out set (Section G).

## E. Data and Storage Architecture

*Not started (Phase 5).*

## F. Deployment and Infrastructure Architecture

*Not started (Phase 6).*

## G. DevOps, MLOps and Lifecycle Architecture

*Not started (Phases 6–7).*

## H. Reliability, Scalability, Security and Observability

*Not started (Phase 6).*

## I. Architecture Validation and Technical Feasibility

*Not started (Phase 4).* The scope of Technical Validation 1 is defined in D.11. At least two small, reproducible experiments will be reported here with their question, setup, commands/code, observed results, limitations and design implications. Their files will be stored in `Technical_Validation_1/` and `Technical_Validation_2/`.

---

## Mandatory Architecture Diagrams

| Diagram | Required content | Status |
|---|---|---|
| System context | Users, external systems, boundary and interactions | Not started |
| Component/container | Technologies, responsibilities and labelled interfaces | Not started |
| Sequence | Primary end-to-end use case, including failures | Not started |
| Data | Flows, stores, schemas and artifacts | Not started |
| AI execution | Preprocessing, model/algorithm, validation and output | Not started |
| Deployment | Hosts, containers, resources, networks, ports and storage | Not started |
| DevOps/MLOps lifecycle | Development, evaluation, release, monitoring and rollback | Not started |

Supporting diagram files will be stored in `figures/`.

---

## Proposal-to-Architecture Traceability Table

The rows below cover the requirement-level changes made after the professor's feedback, and the technology and AI decisions of Phases 2–3. The technical artifact column will be extended as later sections are completed.

| Proposal item | Architecture decision | Technical artifact | Change |
|---|---|---|---|
| Missed detections handled manually; adding boxes was future work | Manual Add Equipment, box move/resize, "Not equipment" and type correction are in scope | A.4 (FR-10 to FR-13) | Added (professor feedback, point 6) |
| KKS/tag extraction optional, OCR only | Manual KKS entry and correction on any item; a missing KKS gives an approval warning | A.3, A.4 (FR-14) | Added (professor feedback, point 7) |
| Optional VLM or topology analysis | Required progressive three-stage selection; three approaches evaluated independently | A.4 (FR-06), A.5, A.7 | Changed from optional to required (professor feedback, point 4) |
| Original equipment-selection criteria | Simplified updated criteria draft; rule ID and reason stored for every item | A.5, A.4 (FR-07) | Refined after drawing analysis |
| Approval when no Review items remain | Approval also requires acknowledged warnings; save for later; reopen | A.3, A.4 (FR-17 to FR-19) | Extended |
| One uploaded file reviewed as a whole | One PDF page is one drawing | A.3, A.4 (FR-02) | Clarified |
| Annotated P&ID export | Annotated PDF, plus CSV of all items and CSV of Include items | A.4 (FR-20) | Extended (open issue OQ1) |
| Reference labels from engineering validation where available | Department's original/annotated pairs; unmarked = Exclude, plus a discrepancy list; rule-development pairs excluded | A.7 | Defined |
| No workflow study | Manual vs AI-assisted review study with five measures | A.7 | Added (professor feedback, point 5) |
| False Exclude rate reported | Breakdown by rule, type and stage, plus a live Exclude→Include counter | A.4 (FR-24), A.7 | Extended |
| "<3 s", "5–6 users", AI time to be decided | p95 < 3 s at 6 sessions; headroom for 10; ≤ 3 min/page (provisional); upload limits; ≤ 24 GB peak AI memory | A.6 | Made measurable |
| Data kept "as long as needed" | 7-day inactivity deletion and "Delete my data" | A.4 (FR-22, FR-23), A.6 | Defined |
| Permission to use company drawings open | Confirmed for development, evaluation and demonstration | A.9 (A1) | Resolved |
| Upload of PDF or image files | PDF files only | A.2, A.4 (FR-01), ADR-010 | Narrowed: all department drawings are PDFs |
| "<3 s" for normal actions | 3 s target for interactive actions and simple exports; large/complex exports measured separately | A.6 (NFR-02, NFR-15), ADR-012 | Clarified |
| FastAPI backend (proposed) | FastAPI 0.162 on Uvicorn | ADR-002, B.1, B.2 (C2) | Confirmed |
| PostgreSQL database (proposed) | PostgreSQL 18, also hosting the job queue | ADR-003, B.1 (C6) | Confirmed; version fixed |
| Background worker; queue technology "chosen after runtime testing" | Procrastinate 3.10 on PostgreSQL; one job per drawing; worker count from Phase 4 | ADR-004, ADR-005, B.4 | Selected; behaviour validated in Phase 4 |
| Web frontend (technology not named) | React + TypeScript SPA with react-konva | ADR-006, B.2 (C1) | Selected |
| Anonymous session ID | HttpOnly cookie token and session-scoped data access with cross-session tests | ADR-008, B.5 | Defined |
| Local data directory for files | Local filesystem with UUID paths; database stores path, hash and size | ADR-009, B.2 (C7) | Defined |
| Annotation with PyMuPDF or OpenCV | PyMuPDF for page rendering and annotated export | ADR-010, B.6 | Selected |
| Deterministic rules "written as normal code" | Shared, versioned rule engine used by worker and API | ADR-011, B.2 (C3) | Defined |
| Fixed Python and dependency setup | Python 3.13, uv with lock file; AI libraries separated from the API | ADR-013 | Defined |
| Candidate detectors: RF-DETR P&ID detector, YOLO-based or other; combine detectors if justified | `dimtri009` RF-DETR for valves, fittings and instruments + OWLv2 one-shot detection with an example library for major equipment | ADR-016, ADR-017, D.2, D.4 | Selected (provisional until Technical Validation 1); two detectors combined because no single detector covers the required classes |
| Limited fine-tuning as an optional fallback | No training or fine-tuning | ADR-015 | Removed (no labelled data available) |
| OCR with PaddleOCR; simple KKS parser | PDF text layer first, PaddleOCR PP-OCRv5 otherwise; KKS validation and correction | ADR-019, D.5 | Selected; text layer added |
| Tag association by simple geometry first | Global one-to-one matching with ambiguity rule | ADR-020 | Defined |
| Confidence check sends uncertain items to Review | Keep/accept thresholds with a Review band, tuned only on rule-development drawings | D.5 | Defined |
| Optional local VLM for context-dependent items | Geometric line tracing as the context stage; a local VLM only as fallback and Phase 4 probe; VLM-only approach rejected | ADR-018, ADR-021, D.6.1 | Changed (professor's feedback, points 4 and 6; published evidence) |
| Preprocessing and page rendering | Native scan resolution capped at 300 DPI; tiled inference | ADR-022, D.3 | Defined; A1 drawings identified |
| Tuning part and held-out part of the evaluation data | 13 unmarked / 13 rule-development / ~43 held-out pairs | D.9 | Defined |

Unchanged from the proposal: no accounts or roles, local-only deployment, local-first data policy, the 60% target, the minimum prototype, and classmates as test users only.
