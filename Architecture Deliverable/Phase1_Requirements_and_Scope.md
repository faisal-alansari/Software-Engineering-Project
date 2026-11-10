# Phase 1 Specification — Requirements & Scope

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 1 of 8 (New Architecture Checklist): Requirements & Scope only
**Status:** Approved by project owner on 2026-10-26. Amended on 2026-10-26 during Phases 2 and 3 (see Section 14). Technology stack and AI models are NOT decided here (Phases 2–3).

## Context

The proposal was submitted and the professor returned feedback (`doctor_feedback.md`). The Architecture Deliverable (rubric section A, 10 pts) needs requirements, measurable NFR targets, scope, assumptions, constraints and traceability that show what changed because of the feedback. This spec fixes *what* the system must do so that Phases 2–8 can decide *how*.

Sources: `New Architecture Checklist.md`, `Architecture_Deliverable_Rubric.md`, `project_proposal.md`, `doctor_feedback.md`, `equipment_selection_criteria.md` (baseline A), `equipment_selection_criteria_updated.md` (31 rules + 5 marking rules, draft), `Memory.md`.

---

## 1. Users

| User | Description | Permissions |
|---|---|---|
| Prototype user | 5–6 total: classmates + project owner. Anonymous browser session, no account. | All identical. No roles. |
| Operator | Project owner: runs, configures, maintains, deletes data. | Host-level access (not an app role). |
| External VR company | Receives final verified annotated P&IDs in the real workflow only. | No access to the system. |

Classmates take part ONLY in the supervised multi-user demo/test (upload, processing, review, export, session isolation). They make no engineering decisions, produce no labels and do not evaluate AI accuracy.

## 2. Scope

**In scope (full system):** upload of scanned P&ID PDFs (multi-file); page rendering; equipment detection; OCR/KKS extraction and tag association where feasible; progressive 3-stage equipment selection; Include/Exclude/Review initial status with rule ID + reason; human review of all items; **Manual Add Equipment**; **box move/resize**; **mark detection as "Not equipment"**; **equipment type correction**; **manual KKS entry/correction**; full change log; save-for-later; approval with gates; reopen; exports (annotated PDF, CSV all, CSV Include); anonymous multi-user sessions; background processing with queue; local storage with retention and user deletion; automated tests; logging/monitoring; reproducible setup; AI evaluation and 3-approach comparison; manual vs AI-assisted study.

**Out of scope (unchanged from proposal):** VR application and VR linking; VR company access; user accounts/authentication/roles; cloud deployment; plant control; company-wide rollout; training a model from scratch; autonomous decisions or AI-created rules; processing every company P&ID; GT/ST system-type-specific rule selection (D18).

**Minimum prototype (unchanged fallback):** one clear single-page scanned P&ID → detection → Stage-1 type rules → Include/Exclude/Review (uncertain → Review) → CSV. Everything else belongs to the full system.

## 3. Workflow and states

**Drawing (one PDF page = one drawing):**
`Uploaded → Queued → Processing → In review ⇄ (saved for later) → Approved/verified → Exported`
`Processing → Failed → (Retry → Queued) | (Review manually → In review, zero detected items)`
`Approved → Reopened → In review` (previous export marked outdated; re-approval required)

**Item fields kept separately:** source (detected / user-added); detected type vs user-corrected type; original box vs user-adjusted box; OCR KKS vs user KKS; initial system status + deciding stage + rule ID(s) + reason/missing evidence; final user-confirmed status; "Not equipment" flag.

**Approval gate:** 0 unresolved Review items AND user acknowledges displayed warnings: (a) Include items without KKS, (b) "I checked the drawing for missed equipment".

## 4. Functional requirements

| ID | Requirement | Origin |
|---|---|---|
| FR-01 | Upload up to 5 files at once; PDF only; ≤ 20 MB and ≤ 10 pages per file; invalid/oversized/corrupt files rejected with a clear message. *(Amended 2026-10-26: was PDF/PNG/JPG/TIFF.)* | Proposal + D27, D40, D45 |
| FR-02 | Each PDF page becomes a separate drawing for processing, review and approval. | D23 |
| FR-03 | Processing runs in the background; user sees status only (Queued / Processing / Done / Failed + message). | Proposal + D41 |
| FR-04 | Detect equipment: type, bounding box, confidence per item. | Proposal |
| FR-05 | Extract KKS/tag text and associate with items where feasible; store OCR value and confidence. | Proposal |
| FR-06 | Progressive selection: Stage 1 type rules → Stage 2 + nearby text/OCR → Stage 3 context-aware method. Only items still Review escalate; later stages never overturn an earlier Include/Exclude; unresolved → Review. | D10, D13, D14 |
| FR-07 | Every item stores and shows initial status, deciding stage, rule ID(s), reason and missing evidence. | D11 |
| FR-08 | If Stage 3 (or 2) fails/unavailable, job still completes; affected items stay Review with reason. Any AI failure → controlled error or Review, never a crash. | D15, proposal |
| FR-09 | User can change any item's status (all 4 transitions); initial status kept. | Proposal |
| FR-10 | **Manual Add Equipment:** draw a box, choose type, set Include/Exclude directly; flagged user-added; included in export if Include. | Feedback 6, D1, D5 |
| FR-11 | Move/resize any box (detected or added); original box kept. | D1 |
| FR-12 | Mark a detection "Not equipment": hidden from drawing/export, kept in DB, undoable. | D4 |
| FR-13 | Change a detected item's type; original type kept; rules re-suggest a status that the user confirms. | D6 |
| FR-14 | **Manual KKS/tag entry or correction** on any item at any time; OCR value kept separately. | Feedback 7, D2 |
| FR-15 | Every user edit logged (item, field, old value, new value, timestamp). | D7 |
| FR-16 | Working preview shows Include / Exclude / Review / user-confirmed clearly and updates after every change (stored data and preview always in sync). | Proposal |
| FR-17 | Save for later: leave a drawing in review with Review items remaining; return within the session. | D21 |
| FR-18 | Approval gate as in Section 3. | D20 |
| FR-19 | Reopen an approved drawing → In review; old export marked outdated. | D22 |
| FR-20 | Export after approval: annotated PDF (verified Include only, one-colour shape around item + its tag, tag text never covered); CSV of all items; CSV of Include items. | D24, D39 |
| FR-21 | Failed drawing: retry, or open for manual-only review. | D25 |
| FR-22 | "Delete my data" removes the session's files, results and exports immediately. | D32 |
| FR-23 | Auto-delete session data after 7 days of inactivity; operator can delete any time. | D31 |
| FR-24 | Live counters: Exclude→Include corrections per drawing/session/rule; Review rate; correction rate. | D12 |
| FR-25 | Every result traceable to model version, rule-set version and configuration version. | Proposal MLOps |

## 5. Equipment-selection rules (draft — needs engineering validation)

Basis: updated 31-rule draft, simplified. Only rules whose inputs the system can supply are implemented; everything else → Review (R22). Original baseline A remains the policy authority where the draft is unapproved. No GT/ST input; one general rule set.

Stage 1 = type only · Stage 2 = + nearby text/OCR · Stage 3 = context-aware (neighbours/connections/crop) · Eng = always Review for a human.

| Item / rule | Stage 1 | Stage 2 | Stage 3 | Otherwise |
|---|---|---|---|---|
| Pump, tank, expansion tank, vessel, heater, heat exchanger/cooler (R02) | Include | – | – | – |
| Operating filter/strainer/purifier (R26) | Review | Include if text confirms operating unit | – | Review |
| Field instrument (R03) | Review: symbol alone not enough *(amended 2026-10-26, Phase 3; was "Include if clearly field instrument")* | PT/LT/TT/FT/PI/TI/LI/FE… → Include; PIC/FIC/PA/HOS/ZSC/GS… → Review (R24) | – | Review |
| Confirmed DCS/logic/signal symbol (R01) | Exclude | – | – | Review if ambiguous |
| Off-page connector, line ID, note, legend, title block (R16/R17) | Exclude / no equipment record | – | – | – |
| Pipe fittings: reducer, flange, blind, spectacle blind (R12/A11) | Exclude (record kept) | – | – | – |
| Actuated valve: motorized/pneumatic/solenoid (R05, baseline A5) | Include | – | – | – |
| Manual valve, function unknown (R04/R06/R07/R09) | Review | text alone not enough | instrument-only branch → Exclude (R06); main path → Include (R04); minor drain/vent end → Exclude (R07) | Review |
| Operating drain/bypass/recirculation (R08/R10) | Review | Review | Include only if role established | Review |
| Relief/safety/emergency special (R11), check valve (R27), motor/driver/embedded (R28), terminal box (R25), hydraulic trip (R30), repeated tag identity (R29), conflict (R23) | Review | Review | Review | Eng |
| Optional/not installed (R20/R31) | Review | "not installed" text → Exclude | Review | Eng |
| No rule with required evidence (R22) | Review | Review | Review | Review |

Evaluation constraints (never assign status alone): R13, R14, R15, R18, R19, R21 (missing tag does not change scope). Exact detector classes and the Stage-3 method are decided in Phase 3.

## 6. Non-functional requirements and measurable targets

| ID | Area | Target | Status |
|---|---|---|---|
| NFR-01 | Concurrency | Pass at 6 simultaneous sessions completing upload→review→export; design headroom for 10 | Decided |
| NFR-02 | Latency (interactive) | p95 < 3 s for normal interactive web/API actions with 6 sessions while AI jobs run. Simple PDF and CSV exports also aim to finish within 3 s. *(Amended 2026-10-26.)* | Decided |
| NFR-03 | AI processing time | ≤ 3 min per page, all stages, single job | Provisional (Phase 4) |
| NFR-04 | Background processing | AI jobs never block non-AI actions; jobs beyond safe parallel limit queue | Decided (limit set in Phase 4) |
| NFR-05 | Session isolation | 0 cross-session file/job/result mix-ups | Decided |
| NFR-06 | Failure handling | 100% of AI/processing failures end in controlled error or Review; app keeps running | Decided |
| NFR-07 | Data locality | No drawing or result leaves the host; no external AI services | Decided |
| NFR-08 | Retention | Auto-delete after 7 days idle; user delete immediate | Decided |
| NFR-09 | Correctness | 100% predefined status-update, annotation-sync and export (Include-only) tests pass | Decided |
| NFR-10 | Traceability | 100% of results record model, rule-set and config versions | Decided |
| NFR-11 | Reproducibility | Clean setup from README + dependency/config files | Decided |
| NFR-12 | Resources | CPU/GPU/memory and time per page recorded; peak AI memory ≤ 24 GB of 36 GB (headroom for OS, web app, DB) | Decided (measured Phase 4) |
| NFR-13 | Availability | No crash/restart during supervised demo sessions | Decided |
| NFR-14 | Browser | Current desktop Chrome/Safari/Edge; mobile/tablet not required | Decided |
| NFR-15 | Export time | Large or complex annotated P&ID exports are excluded from the 3 s target and measured separately; simple vs large/complex criteria and target set during Phase 4 validation; exports must not degrade other users' interactive actions below NFR-02. *(Added 2026-10-26.)* | Provisional (Phase 4) |

## 7. Evaluation requirements

- **Reference:** department's existing original/annotated P&ID pairs. Only the original goes into the system; output compared with the annotated version. Marked = Include; unmarked = Exclude; system Includes clearly supported by the criteria but unmarked are listed separately as **annotation discrepancies** (not hidden, not relabelled).
- **Held-out set:** ~40–50 pairs from the archives, excluding the 13 pairs used to develop the criteria (those = rule development + regression tests only).
- **Metrics:** correctly assisted cases ≥ 60% (final progressive system), false Include, false Exclude, Review rate, detection precision/recall, OCR/KKS and association accuracy where implemented. False Exclude broken down by rule ID, equipment type and stage. False-Exclude cap set after baseline testing.
- **Three-approach comparison:** type-only, rules + nearby text, context-aware — each evaluated independently on the same held-out drawings, plus the combined progressive pipeline.
- **Manual vs AI-assisted study:** done by the project owner on two comparable drawing sets (matched complexity), measuring total time, correction time, missed equipment, false exclusions, final output quality. Limitation: single participant who built the system.
- Classmates' actions are never labels or accuracy evidence.

## 8. Constraints

Individual one-semester project; single MacBook Pro M4 Max, 36 GB, macOS; local network only; no cloud, no paid APIs; pretrained models only, no fine-tuning *(amended 2026-10-26, Phase 3; was "fine-tuning only as justified fallback")*; confidential company drawings stay local; criteria owned by the department and not formally approved.

## 9. Assumptions

- A1 Company P&IDs may be used for development, evaluation and the supervised demo (confirmed by owner).
- A2 The department's annotated versions represent real selection decisions, but may be incomplete (criteria doc V02).
- A3 Manually added items take Include or Exclude only (not Review).
- A4 A job interrupted by a restart is marked Failed and can be retried.
- ~~A5 The annotated output is a PDF even when the input was an image.~~ *Withdrawn 2026-10-26: uploads are PDF-only.*
- A6 Draft rules are used as-is for the prototype; they are labelled "draft, needs engineering validation" and are not presented as company policy.

## 10. Limitations and accepted risks

No access control beyond anonymous sessions while company drawings are shown (mitigated by local network + supervision); rules not engineer-validated; annotation-based labels may inflate false Include; study has one participant; detector class coverage unknown until Phase 3/4; single laptop limits parallel AI jobs; GT/ST-specific disputes (e.g., GT instrument-support valves) not handled specifically.

## 11. Open questions

| ID | Question | Owner / when |
|---|---|---|
| OQ1 | Minimum info the VR team needs: marked drawing only, or drawing + KKS list? (Design supports both; KKS is warning-only.) | Company, before final system |
| OQ2 | Engineering validation of the 30 draft rule proposals (V01–V20) | Department, may not happen this semester |
| OQ3 | Approved marking colour/style (V01, V19) | Department |
| OQ4 | Completeness of the annotated archive (V02) | Department |
| OQ5 | Safe number of parallel AI jobs; confirm ≤ 3 min/page | Phase 4 |
| OQ6 | Detector class coverage for pumps, tanks, vessels, heaters (Phase 3: no pretrained detector covers them; OWLv2 with example crops selected provisionally) | Phase 4 |
| OQ7 | Stage-3 context-aware method (Phase 3: geometric line tracing selected provisionally) | Phase 4 |
| OQ8 | False-Exclude cap value | After baseline testing |

## 12. Changes from the proposal (for the traceability table)

| Proposal | Phase 1 decision | Reason |
|---|---|---|
| Manual add = future work | Manual Add + box edit + "Not equipment" + type correction in scope | Feedback 6 (functional gap) |
| KKS optional (OCR only) | Manual KKS entry/correction on any item; missing KKS = approval warning | Feedback 7 |
| Optional VLM/topology | Required progressive 3-stage pipeline; 3 approaches evaluated independently | Feedback 4 |
| Original criteria (13 sections) | Updated draft, simplified; rule ID + reason per item | GT/ST analysis; traceability |
| Approval when no Review left | + warning acknowledgement; save-for-later; reopen | Usability, missed-equipment check |
| Drawing = file | Drawing = PDF page | Multi-sheet archives |
| Annotated PDF export | + CSV of all items, CSV of Include items | OQ1 uncertainty |
| Upload of PDF or image files | PDF only (amended 2026-10-26) | All department drawings are PDFs |
| Labels "from engineering validation where available" | Department annotated pairs; unmarked = Exclude + discrepancy list; 13 rule-dev pairs excluded | Practical, leakage control |
| No workflow study | Manual vs AI-assisted study, all 5 measures, by owner | Feedback 5 |
| False Exclude rate reported | + breakdown by rule/type/stage + live Exclude→Include counter | Feedback 5 emphasis |
| "<3 s", "5–6 users", AI time TBD | p95 < 3 s at 6; design for 10; ≤ 3 min/page provisional; upload limits | Rubric: measurable targets |
| Retention "as long as needed" | 7-day idle auto-delete + "delete my data" | Confidentiality |
| Company drawing permission open | Confirmed for dev, eval and demo | Owner confirmation |

Unchanged: no accounts/roles, local-only, local-first data policy, 60% target, minimum prototype, classmates as test users only.

## 13. Decision log (Q&A, 2026-10-26)

D1 Manual Add + move/resize + delete · D2 KKS editable anytime · D3 KKS warning only · D4 delete = "Not equipment" · D5 manual items: user sets status · D6 type change + rule re-suggest · D7 full change log · D8 updated draft simplified · D9 unknown valve → Review · D10 progressive 3 stages + independent comparison · D11 rule ID + reason · D12 false-Exclude eval breakdown + live counter · D13 escalate Review only · D14 no overturn · D15 stage failure → Review · D16 actuated valve Include · D17 fittings Exclude · D18 no GT/ST input · D19 rule table accepted · D20 approval gate · D21 save for later · D22 reopen · D23 page = drawing · D24 exports · D25 failed → retry/manual · D26 ≤ 3 min/page · D27 20 MB/10 pages · D28 p95 < 3 s · D29 6 tested/10 design · D30 company drawings allowed · D31 7-day retention · D32 delete my data · D33 no access control · D34 5–6 equal users, classmates demo only · D35 annotated pairs as reference · D36 60% + cap later · D37 all 5 study measures · D38 unmarked = Exclude + discrepancy list; 13 pairs excluded · D39 one-colour mark around item + tag · D40 ≤ 5 files per upload · D41 status only · D42 minimum prototype unchanged · D43 study by owner.

Amendments during Phase 2 (2026-10-26): D44 NFR-02 limited to interactive actions + NFR-15 for large/complex exports · D45 PDF-only uploads (FR-01, scope, A5 withdrawn).

Amendments during Phase 3 (2026-10-26): D46 no fine-tuning (§8) · D47 instrument symbols Review at Stage 1, Stage 2 decides from the bubble code; panel symbols Exclude only if confirmed DCS/logic (§5).

## 14. Amendments (2026-10-26, during Phase 2)

Approved by the project owner while making Phase 2 decisions. Original wording is kept in `history.md` and in this section.

| Item | Original | Amended | Reason |
|---|---|---|---|
| NFR-02 | p95 < 3 s for non-AI actions with 6 sessions while AI jobs run | p95 < 3 s for normal interactive web/API actions; simple PDF and CSV exports also aim for < 3 s | Export is non-AI and was covered by the original wording; large annotated exports may not reliably meet 3 s |
| NFR-15 (new) | – | Large/complex annotated exports excluded from 3 s and measured separately; classification criteria and target from Phase 4; no degradation of other users' interactive actions | Export generation is synchronous (Phase 2, ADR-012) |
| Scope, FR-01 | PDFs/images; PDF/PNG/JPG/TIFF | PDFs only | All department inputs are PDFs; no image-handling code or extra image library needed |
| A5 | Annotated output is a PDF even for image input | Withdrawn | No image inputs remain |

### Amendments during Phase 3 (2026-10-26)

Approved by the project owner together with the Phase 3 specification (`Phase3_AI_ML_Architecture.md`, Section 13).

| Item | Original | Amended | Reason |
|---|---|---|---|
| §8 Constraints | Pretrained models only; fine-tuning only as justified fallback | Pretrained models only; no fine-tuning (ADR-015) | Owner's decision: no labelled data available beyond the 69 pairs needed for examples, rule development and evaluation |
| §5 Field instrument row (R03), Stage 1 | Include if clearly field instrument | Review: the symbol alone is not enough. Stage 2 decides from the bubble code (field codes → Include R03; controller, alarm, switch codes → Review R24). Panel and aux-panel symbols stay Review at Stage 1 and are Excluded (R01) only when confirmed as DCS, logic or signal symbols. | A Stage 1 Include could never be moved to Review by the Stage 2 code, because later stages never overturn earlier decisions (FR-06) |
