# Architecture Report

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Student:** Faisal Alansari (26021259), individual project
**Deliverable:** Architecture Deliverable (implementation-ready technical architecture)

## Document Status

This report is updated after each approved phase of the architecture work. Sections that are not yet complete are marked clearly. No result, measurement or technology choice is stated here before it has been decided or measured.

| Section | Content | Status |
|---|---|---|
| A | Architecture requirements and design decisions | Requirements and scope complete. ADRs pending (Phase 2). |
| B | System architecture and component design | Not started (Phase 2) |
| C | Interface and communication architecture | Not started (Phase 5) |
| D | AI/ML technical architecture | Not started (Phase 3) |
| E | Data and storage architecture | Not started (Phase 5) |
| F | Deployment and infrastructure architecture | Not started (Phase 6) |
| G | DevOps, MLOps and lifecycle architecture | Not started (Phase 6, evaluation plan in Phase 7) |
| H | Reliability, scalability, security and observability | Not started (Phase 6) |
| I | Architecture validation and technical feasibility | Not started (Phase 4) |
| – | Mandatory architecture diagrams | Not started (Phase 8, drafts earlier) |
| – | Proposal-to-Architecture Traceability Table | Started: requirement-level changes recorded |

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

- Upload of scanned P&ID PDFs and images, including several files at once.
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
| FR-01 | Upload up to 5 files at once (PDF, PNG, JPG, TIFF), each at most 20 MB and 10 pages. Invalid, oversized or corrupted files are rejected with a clear message. | Proposal; refined |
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
| NFR-02 | Response time (non-AI actions) | 95% of requests under 3 s with 6 sessions while AI jobs are running | Decided |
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
- A5. The annotated output is a PDF, even when the input was an image.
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

### A.12 Architecture Decision Records (ADRs)

*Pending (Phase 2).* Technology and architecture decisions, such as frontend, backend, database, file storage and background worker, will be recorded here with alternatives, trade-offs and rationale. Requirement-level scope decisions and the reasons for them are listed in the Traceability Table.

---

## B. System Architecture and Component Design

*Not started (Phase 2).*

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

Unchanged from the proposal: no accounts or roles, local-only deployment, local-first data policy, the 60% target, the minimum prototype, and classmates as test users only.
