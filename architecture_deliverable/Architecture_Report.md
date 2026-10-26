# Architecture Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Student:** Faisal Alansari (26021259), individual project
**Deliverable:** Architecture Deliverable (implementation-ready technical architecture)

## Document Status

This report is updated after each approved phase of the architecture work. Sections that are not yet complete are marked clearly. No result, measurement or technology choice is stated here before it has been decided or measured.

| Section | Content | Status |
|---|---|---|
| A | Architecture requirements and design decisions | Complete for Phases 1–2: requirements, scope, ADR-001 to ADR-014. Further ADRs added in later phases. |
| B | System architecture and component design | Technology stack, components, communication paths, background jobs and session isolation complete (Phase 2). Component diagram pending (Phase 8). AI models pending (Phase 3). |
| C | Interface and communication architecture | Not started (Phase 5) |
| D | AI/ML technical architecture | Not started (Phase 3) |
| E | Data and storage architecture | Not started (Phase 5) |
| F | Deployment and infrastructure architecture | Not started (Phase 6) |
| G | DevOps, MLOps and lifecycle architecture | Not started (Phase 6, evaluation plan in Phase 7) |
| H | Reliability, scalability, security and observability | Not started (Phase 6) |
| I | Architecture validation and technical feasibility | Not started (Phase 4) |
| – | Mandatory architecture diagrams | Not started (Phase 8, drafts earlier) |
| – | Proposal-to-Architecture Traceability Table | Started: requirement-level and Phase 2 technology changes recorded |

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
| Field instrument (R03) | Include if clearly a field instrument | Field codes (PT, LT, TT, FT, PI, TI, LI, FE, …) → Include. Controller, alarm or switch codes (PIC, FIC, PA, HOS, ZSC, GS, …) → Review (R24) | – | Review |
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

Exact detector classes and the Stage 3 method are defined in Section D.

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
- Existing pretrained models only. Limited fine-tuning is used only as a justified fallback.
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
- Detector class coverage is unknown until Phases 3 and 4.
- One laptop limits the number of parallel AI jobs.
- Disputes specific to a plant system type, such as gas-turbine instrument-support valves, are not handled specifically.

### A.11 Open Issues

| ID | Open issue | Resolved by |
|---|---|---|
| OQ1 | What does the VR team minimally need: the marked drawing only, or also a KKS list? The design supports both, and a missing KKS gives a warning only. | Company confirmation |
| OQ2 | Engineering validation of the draft rule proposals | Department |
| OQ3 | Approved marking colour and style | Department |
| OQ4 | Completeness of the annotated drawing archive | Department |
| OQ5 | Safe number of parallel AI jobs; confirmation of the 3 min/page target | Phase 4 |
| OQ6 | Detector class coverage for pumps, tanks, vessels and heaters | Phases 3–4 |
| OQ7 | Choice of the Stage 3 context-aware method | Phase 3 |
| OQ8 | Maximum acceptable false-Exclude rate | After baseline testing |
| OQ9 | Procrastinate with PostgreSQL 18, psycopg 3 and Python 3.13; synchronous AI tasks; detection of jobs stalled by a crash or restart | Phase 4 |
| OQ10 | How the 10-minute limit per drawing is enforced | Phase 4 |
| OQ11 | Criteria separating simple from large/complex exports and the NFR-15 target; interactive latency while an export runs | Phase 4 |
| OQ12 | Browser memory and clarity with the full-resolution page image; when to switch to the tile fallback | Phase 4 |
| OQ13 | Page rendering resolution (DPI), guided by the native resolution of the scans | Phase 3 |
| OQ14 | Python 3.13 compatibility of the selected models; whether the Stage 3 method needs its own local model process | Phase 3 |
| OQ15 | Creating drawings and queueing their jobs in one database transaction | Phase 4 |
| OQ16 | Accuracy of the conversion between page-image pixels and PDF coordinates, including rotated pages | Phase 4 |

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
- *Validation:* Phase 4 browser memory (OQ12) and coordinate round-trip accuracy (OQ16); resolution chosen in Phase 3 (OQ13).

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
- *Rationale / trade-offs:* Python 3.13 is the newest version with PaddlePaddle builds for Apple silicon, keeping the proposal's OCR candidate open; the API stays light (NFR-11). May be revisited if a Phase 3 model requires it (OQ14).
- *Validation:* clean-checkout setup (Section F); versions recorded in Section I.

**ADR-014 — SQLAlchemy 2.1 with Alembic migrations.**
- *Decision:* SQLAlchemy 2.1 ORM and Alembic 1.20 migrations, using the psycopg 3 driver also used by Procrastinate.
- *Alternatives:* SQLModel; raw SQL with psycopg.
- *Rationale / trade-offs:* standard tooling with versioned schema changes; one more layer to learn.
- *Validation:* Technical Validation 2.

---

## B. System Architecture and Component Design

The component diagram is drawn in Phase 8. AI models inside component C5 are selected in Section D (Phase 3).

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
| AI models and runtime | Section D (Phase 3) | – |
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
| C5 | AI pipeline | Python modules running inside C4 | Preprocessing, detector, OCR, tag association and Stage 3 adapters, each with a fixed output format so models can be swapped (FR-04 to FR-06); models selected in Section D | Page image + configuration → detections, OCR results, context decisions | Local model files, C8 | Adapter errors become a controlled failure or Review |
| C6 | Database | PostgreSQL 18 on the host | Application data and job-queue tables (schema in Section E) | SQL | – | If unavailable: API returns 503, workers wait |
| C7 | File store | Local filesystem | Original PDFs (never modified), page images, exports; one directory per session | File I/O | – | Disk errors become controlled failures |
| C8 | Configuration and versions | YAML files in Git, `.env` | Thresholds, resolution, model identifiers, rule-set version, limits | – | – | Invalid configuration → the process does not start |
| C9 | Evaluation harness | Offline command-line tool | Runs the AI pipeline and rules on the held-out set; metrics; three-approach comparison (Section G) | Evaluation set → metrics, experiment logs | C3, C5, C8 | – |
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

- The worker renders each PDF page once into a grayscale PNG. The AI and the review screen use the same image, so a box has the same coordinates everywhere. The resolution is chosen in Section D (OQ13).
- A smaller overview is also rendered from the PDF for the zoomed-out view; the full-resolution image is loaded when the user zooms in to read symbols and tags. Most drawings are A3 or smaller.
- At export, box coordinates are converted from pixels to PDF points (points = pixels × 72 ÷ DPI, with a correction for rotated pages), and the marks are drawn on a copy of the original PDF page.
- If the full-resolution image proves too heavy for the browser (OQ12), the fallback is a set of image tiles rendered by PyMuPDF with the same coordinates. Coordinate accuracy is checked in Phase 4 (OQ16).

## C. Interface and Communication Architecture

*Not started (Phase 5).*

## D. AI/ML Technical Architecture

*Not started (Phase 3).*

## E. Data and Storage Architecture

*Not started (Phase 5).*

## F. Deployment and Infrastructure Architecture

*Not started (Phase 6).*

## G. DevOps, MLOps and Lifecycle Architecture

*Not started (Phases 6–7).*

## H. Reliability, Scalability, Security and Observability

*Not started (Phase 6).*

## I. Architecture Validation and Technical Feasibility

*Not started (Phase 4).* At least two small, reproducible experiments will be reported here with their question, setup, commands/code, observed results, limitations and design implications. Their files will be stored in `Technical_Validation_1/` and `Technical_Validation_2/`.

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

The rows below cover the requirement-level changes made after the professor's feedback. The technical artifact column will be extended as later sections are completed.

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

Unchanged from the proposal: no accounts or roles, local-only deployment, local-first data policy, the 60% target, the minimum prototype, and classmates as test users only.
