# Phase 8 Specification — Diagrams & Final Architecture Document

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 8 of 8 (New Architecture Checklist): Diagrams & Final Architecture Document
**Status:** Draft for owner review (2026-10-27). Not yet approved. The submission zip is built (no PDF, P8-D14). The approval entry in the history and the checklist ticks follow after approval.

## Context

Phases 1–7 completed the content of report sections A–I. Phase 8:
- adds the seven mandatory diagram perspectives
- turns the report into a clean final document
- completes the traceability table
- checks the whole report against the 100-point rubric and its listed deductions
- prepares the submission

---

## 1. Decisions Taken in Phase 8

| # | Decision | By |
|---|---|---|
| P8-D1 | Mermaid diagrams rendered to SVG and PNG with Mermaid CLI 11.17.0; sources (`.mmd`) and images in `figures/` | Owner |
| P8-D2 | Nine diagrams for the seven perspectives (sequence: main + failures; data: flow + ER) | Owner |
| P8-D3 | Clean final text: in-place amendment notes removed; a "Changes During the Architecture Work" table keeps every original value and reason | Owner |
| P8-D4 | Markdown + PDF (the PDF is explicitly requested, an exception to the Markdown-only default). *Superseded by P8-D14.* | Owner |
| P8-D5 | Zip of `architecture_deliverable/` without local environments and synthetic images (about 2–5 MB) | Owner |
| P8-D6 | No rubric map table in the report | Owner |
| P8-D7 | Title block unchanged | Owner |
| P8-D8 | The report embeds the rendered SVGs; the `.mmd` files are the single source | Assistant (for review) |
| P8-D9 | Traceability table reordered by proposal section, duplicates merged, feedback points marked FB-2 to FB-7 | Assistant (for review) |
| P8-D10 | Both sequence figures placed in C.8; figure numbers follow reading order and equal the file numbers | Assistant (for review) |
| P8-D11 | The requirement → test table moved from the Phase 7 document into G.4.1, because phase documents are not part of the submission | Assistant (for review) |
| P8-D12 | Mermaid rendered with the installed Google Chrome (`puppeteer.json`), so no browser download was needed; the CLI was installed only in the session scratchpad, not in the repository | Assistant |
| P8-D13 | The submission's `figures/` holds only the SVG files. The `.mmd` sources, the `.png` copies (kept for the PDF build if needed) and the render README move to `diagram_sources/`, outside the submission folder | Owner |
| P8-D14 | No PDF. The submission is the Markdown report, the SVG figures and the two validation folders, packed as one zip | Owner |

---

## 2. Diagrams

| Fig. | File | Perspective | Report section | Visual check |
|---|---|---|---|---|
| 1 | `01_system_context` | System context | A.1 | Readable; all arrows labelled |
| 2 | `02_container_component` | Component/container | B.2 | Re-laid out twice (first versions had overlapping labels); final readable |
| 3 | `03_sequence_main` | Sequence (main) | C.8 | Readable; 30 numbered steps with transactions T1–T8 |
| 4 | `04_sequence_failures` | Sequence (failures) | C.8 | Readable; 8 failure branches |
| 5 | `05_ai_execution` | AI execution | D.3 | Two overlapping labels fixed; provisional parts in red |
| 6 | `06_data_flow` | Data (flow) | E.2 | Re-laid out (first version had crossing deletion lines) |
| 7 | `07_er_model` | Data (ER) | E.3 | Readable; 9 tables + library job table |
| 8 | `08_deployment` | Deployment | F.1 | Readable |
| 9 | `09_devops_mlops_lifecycle` | DevOps/MLOps | G.2 | Switched to top-down (the left-to-right version was too wide to read) |

**Content rules applied to every diagram:**
- Component IDs C1–C10, interfaces I1–I6, endpoints and transactions use the report's names.
- Every arrow is labelled with its mechanism (HTTP REST/JSON, SQL, LISTEN/NOTIFY, Unix socket, file I/O, in-process call).
- The provisional AI parts are marked.
- No company drawing content.

---

## 3. Final Text Changes to the Report

| Change | Detail |
|---|---|
| Document Status | Rewritten as a final status. It states that the deployment and evaluations are specifications and plans, that measured results come only from Section I, and what remains open or provisional. |
| Amendment notes | 21 in-place notes replaced by final wording: A.2, A.3 (new state diagram), FR-01, R03, NFR-03, NFR-15, A.8, A5, ADR-004, ADR-008, ADR-010, ADR-019 (now titled and decided as RapidOCR, with PaddleOCR listed under alternatives and its measurement kept as the Phase 4 result), B.1, B.4 (×2), B.6, D.4, D.9, D.11, H.1 |
| Changes table | New "Changes During the Architecture Work" (15 rows: original → final, when, reason) at the end of the traceability section |
| Traceability table | 35 rows in proposal order (§2–§11), plus rows for items not in the proposal (comparison, study, technical validation); feedback points FB-2 to FB-7 named |
| Future-phase wording | All "Phase 7/8", "pending" and "drawn in Phase 8" references replaced by section references |
| External references | References to phase documents removed, since they are not submitted. The requirement → test table now sits in G.4.1. |
| Consistency fixes | D.3 text step names RapidOCR; D.10 wording; the Drawing definition matches single-page uploads; C.7 points to Figure 4; the diagram index replaces "Not started" |

---

## 4. Consistency Review (checked 2026-10-27)

| Check | Method | Result |
|---|---|---|
| Section references resolve | Every `X.n` reference compared with the headings | All resolve |
| ADR references | ADR-001 to ADR-029 present; no reference beyond ADR-029 | Pass (29 ADRs) |
| Open questions | OQ1–OQ30 listed in A.11 without gaps | Pass |
| Leftover notes | grep for "amended", "was …", "withdrawn", "not started", "to be added", "pending (Phase" | None left, except the deliberate rows in the changes table |
| Upload limits | grep for "5 files", "10 pages", "50 pages" | Only in the changes table |
| OCR naming | All current-state statements say RapidOCR + PP-OCRv5 mobile; PaddleOCR appears only as history or measured evidence | Pass |
| Names in diagrams vs text | Components, versions, endpoints, transactions, program names (`api`, `worker`), ports | Match |
| Measured vs estimate | Measured numbers cite TV1/TV2; memory and size estimates are marked *estimate* | Pass |
| Confidentiality | No drawing images, tag text or titles in the report, figures or validation results; only synthetic PNGs exist (ignored by Git and excluded from the zip) | Pass |

---

## 5. Rubric Review (100 points)

The table records whether each criterion's required content is present and where. It does not predict a grade.

| Criterion (points) | Required by the rubric | Where answered | Assessment / remaining risk |
|---|---|---|---|
| A Requirements and decisions (10) | Users, FR/NFR, constraints, assumptions, scope, measurable targets, ADRs with alternatives and trade-offs | A.1–A.12 (29 ADRs), traceability | Met. Risk: rules are a draft without engineering validation (stated). |
| B System and components (15) | Detailed diagram with interfaces, workers, AI, DB, storage, trust boundaries, monitoring; per component: responsibility, technology, interfaces, I/O, dependencies, failure, location | B.1–B.6, Figure 2 | Met |
| C Interfaces (15) | Sync/async and why; per interface: caller, consumer, protocol, endpoint, schema, auth, timeout, retry, idempotency, errors, versioning; realistic example; sequence with failures | C.1–C.8, Figures 3–4 | Met |
| D AI/ML (15) | Model and version, runtime, resources, preprocessing, steps, output format, thresholds, post-processing, human correction, validation, fallback | D.1–D.11, Figure 5 | Content met. **Risk:** three AI choices failed their validation gates and remain provisional. This is reported honestly, but a grader may weigh the unresolved state. |
| E Data (10) | Data-flow and logical model diagrams; sources, validation, transformations, storage, retention, retrieval, deletion; keys, relationships, indexes, transactions, versioning; raw/processed/evaluation/output separated; sensitive data | E.1–E.7, Figures 6–7 | Met |
| F Deployment (10) | OS, host, containers, CPU/GPU, memory, storage, network, ports, volumes, secrets, environment variables, health checks, clean-checkout deployment, startup order | F.1–F.5, Figure 8 | Met. Specified, not yet run (stated). |
| G DevOps/MLOps (10) | Source control, tests, artifacts, environments, versioned models/configs, experiment tracking, evaluation gates, release approval, monitoring, rollback; tools named; DevOps vs AI lifecycle | G.1–G.4, Figure 9 | Met |
| H Security, reliability, observability (5) | Workload, bottlenecks, concurrency, queues, timeouts, retries, consistency, backup/restore, recovery; authN/Z, secrets, trust boundaries, validation, untrusted AI output; metrics, where collected, actions | H.1–H.6 | Met. The plain-HTTP risk is accepted and stated. |
| I Validation (5) | ≥ 2 experiments with question, setup, commands/code, results, limitations, design implication; measured vs estimates | I.1–I.4 + both validation folders | Met |
| Documentation and consistency (5) | Clarity, coherent names, traceability | Whole report; Section 4 above | Met. The report is long (about 1,960 lines), but it follows the rubric order. |
| Mandatory diagrams | 7 perspectives with mechanisms on connections | 9 figures | Met |
| Traceability table | Proposal item → decision → artifact → change, changes explained | Traceability section | Met |

**Listed deductions checked:**

| Deduction | Status |
|---|---|
| Proposal-level diagrams | Avoided: diagrams name technologies, versions and mechanisms |
| Fashionable technologies without roles | Avoided: each has an ADR or a role in B.1/G.1 |
| Unlabelled arrows or interfaces | Avoided |
| Infrastructure beyond resources | Avoided: one laptop, no containers, no extra services |
| Design presented as implemented, or estimates as measurements | Avoided: plans and estimates are labelled |
| Only successful flows | Avoided: Figure 4, C.7, H.4, D.7 |
| Unjustified agents or services | Avoided: VLM rejected with evidence; no model server |
| Inconsistent names | Checked in Section 4 |

---

## 6. Submission Package

**Contents of `architecture_deliverable/`:**
- `Architecture_Report.md` (no PDF, owner decision P8-D14)
- `figures/`: the 9 `.svg` files only (owner decision P8-D13); the `.mmd` sources, `.png` copies and render `README.md` are in `diagram_sources/` in the project root
- `Technical_Validation_1/` and `Technical_Validation_2/`: README, code, lock files and `results/`

**Excluded from the zip:** `.venv`, `node_modules`, `browser_test/dist` and `public` (synthetic images), `__pycache__` and `.DS_Store`. All of these can be rebuilt from the lock files.

**Zip:** `Architecture_Deliverable_Faisal_Alansari.zip` in the project root, excluded from Git. Built on 2026-10-27 from the committed files of `architecture_deliverable/` (commit `0f4c774`): 88 files, 535 KB. Checked: it contains no environments, caches, PNG images, `.mmd` sources or `rule_dev_ids.json`, and it opens without errors.

## 7. Fixes After the External Review (2026-10-27)

An independent review by Codex of commit `39cfc18` found 8 issues and 4 smaller inconsistencies. The owner asked for all of them to be fixed, except the open AI decisions, which wait for the professor discussion (failed AI gates, the false-Exclude limit OQ8, the KKS accuracy reference OQ30).

| # | Finding | Fix | Where |
|---|---|---|---|
| R1 | "Not installed" text could not override a Stage 1 Include (for example a pump) | Conflict checks (R20/R31 not-installed text, R23 KKS–type conflict) run on every item. A conflicting Stage 1 decision goes to Review, never flips Include ↔ Exclude. | FR-06, A.5, D.6, Figure 5, G.4.1 |
| R2 | The 60% metric could be reached by Excluding false detections | Acceptance also needs ≥ 60% correctly assisted on the marked equipment alone; the release gate checks both | A.7, G.4.2, G.2 |
| R3 | The watchdog did not end the worker when marking the drawing failed | The exit always happens. New test; TV2 suite re-run on a brand-new database: 10/10 passed | `tv2app/jobs.py`, tests, TV2 README §5.4, B.4, C.7, H.4, I.2, Figure 4 |
| R4 | The documented TV2 test run failed on a fresh database | The fixture creates the tables before emptying them; the database name comes from the configuration | `tests/conftest.py`, TV2 README |
| R5 | TV1 not reproducible: the rule-development ID file was missing and model revisions were not pinned | Local data files documented (the ID file stays local because it contains drawing titles); exemplar selection and review verdicts copied into `results/` (IDs, boxes, verdicts only); `download_models.py` pins both revisions and checks the RF-DETR hash | TV1 README §4, `download_models.py`, `results/` |
| R6 | Restoring a database dump could leave references to deleted files | New step `pid-admin reconcile` after any restore | G.1, G.2, H.5, Figure 9 |
| R7 | The study's manual condition had no API path | `processing=manual` on upload: render only, no AI, then In review with no items; `drawing.processing_mode` column | C.3 (E1), C.6, E.3, G.4.4, Figure 7 |
| R8 | Held-out count stated as about 43 | 45 held-out (39 GT + 6 ST) and 11 unmarked, as in the inventory | D.9, G.4.2 |
| R9 | No way to reject a wrong OCR tag and leave KKS empty | `kks: ""` = explicitly no KKS | C.3, E.3 |
| R10 | "End-to-end" timing omitted tag association and Stages 1–2 | Wording corrected to "full pipeline" with a footnote; these are pure-Python steps with a 0.5-min budget | D.10, I.1, OQ20, ADR-022, TV1 README |
| R11 | NFR-07 said no drawing leaves the host, although browsers receive images | Reworded: processing and storage on the host; drawings leave it only to the user's own browser session on the local network | A.6 |

Also fixed: the OWLv2 revision is now stated as pinned (`cfd3195`) in D.4. All changes appear in the report's "Changes During the Architecture Work" table.

**Verification:** the TV2 suite ran on a new database (`pid_tv2_fresh`, dropped afterwards) and passed 10/10. The original `tv2_scenarios.json` is unchanged. PostgreSQL was stopped again afterwards. The changed TV1 script was syntax-checked but not run, to avoid re-downloading the models.

## 8. Decision Log (2026-10-27)

P8-D1 Mermaid + SVG/PNG · P8-D2 nine diagrams · P8-D3 clean final text + changes table · P8-D4 Markdown + PDF (superseded by P8-D14: no PDF) · P8-D5 zip without environments · P8-D6 no rubric map · P8-D7 title unchanged · P8-D8 to P8-D12 assistant proposals, for owner review.
