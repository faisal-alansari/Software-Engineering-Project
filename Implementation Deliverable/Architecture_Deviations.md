# Architecture Deviations

**Project:** P&ID Equipment Scope
**Written:** 14 November 2026
**Compares:** the graded architecture (`../Architecture Deliverable/Architecture_Report.md`, references below such as ADR-016 or FR-10 point into it) with the system as built (`src/pid_scope/`, diagram `docs/figures/architecture_as_built.svg`).
**Decision log:** every change below is a decision of the project owner, recorded on the date given in `history.md`.

The rubric allows the architecture to change during implementation when a better solution is found, but asks that every significant deviation is documented and justified. This file lists them. Each row says what the architecture said, what was built, and why.

---

## 1. The Main Change: Data

Most other changes follow from this one.

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| D1 | Real company P&IDs (44 GT and 25 ST scanned drawing pairs), confidential, kept on the host machine (A.8, D.9). | 500 public **synthetic** P&IDs, each with an answer key of symbol boxes, classes and tags. The 12 public OPEN100 drawings were tried and then dropped. | The architecture's detectors failed their gates on the real drawings (Technical Validation 1). The synthetic drawings can be shared and processed freely, and their answer keys allow exact scoring. The selected reading setup met every target on synthetic drawings but stayed well below them on OPEN100. The owner informed the instructor by email. | 2026-11-10, 2026-11-12 |
| D2 | Selection criteria with KKS codes, 31 selection rules (R01–R31) and marking rules (A.5). | One final criteria file, `equipment_selection_criteria_final.md`, adjusted to the synthetic drawings: rules **S01–S27** and marks K01–K06. Type comes from the symbol shape, the kind (valve kind, instrument bubble) from a **tag prefix table**; no KKS. Rules that need evidence the synthetic drawings do not have are kept and marked "not tested". | The synthetic drawings have no KKS, random ISA-style tags, no pumps or tanks, and a random layout (no real main path, drains or bypasses). | 2026-11-10, 2026-11-12 (criteria points 1–7) |

## 2. AI Pipeline

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| A1 | Local pretrained models: RF-DETR for valves, fittings and instruments (ADR-016), OWLv2 with example crops for major equipment (ADR-017), RapidOCR for text (ADR-019), tag association by matching (ADR-020). A local VLM is not the primary detector (ADR-018). | **One cloud vision model, Gemini 3.8 Flash through OpenRouter**, reads each tile and returns class, box and tag for every symbol. Still a pretrained model used as published (ADR-015 kept). | RF-DETR, OWLv2 and the OCR coverage gate all failed in Technical Validation 1. Models were tested from the cheapest upward; Gemini 3.8 Flash was the cheapest that met every reading target (final run: 97.4% of symbols found, 90.4% precision, 94.0% correct class, $0.07 per drawing). One model replaces three components and the tag-matching step, because it reads the tag with its symbol. ADR-018's concern was small local VLMs; this is a large hosted model, tested against the same kind of targets. | 2026-11-10, 2026-11-11 |
| A2 | No external AI services; all processing on the host (NFR-07, A.8). | Drawings are sent to an external API (OpenRouter). | NFR-07 existed because the drawings were confidential. The synthetic drawings are public. | 2026-11-13 |
| A3 | Progressive selection in three stages: type rules, then nearby text, then context (FR-06, A.5). | **One rules step**: all rules run together on class, kind and tag, and give Include, Exclude or Review with rule IDs and a reason (FR-07 kept). | The model gives class, kind and tag at the same time, so there is no separate text stage. The context stage has nothing to work on (see A4). | 2026-11-13 |
| A4 | Stage 3 by geometric line tracing to find valve function: drain, vent, bypass, main path (ADR-021). | Line tracing was built and tested (84% of connections found, 89% correct), then **taken out of the pipeline**. The code and results are kept as a record. | On synthetic drawings valves are decided by shape only, so no rule uses connections. The random layouts have no real valve functions to find. | 2026-11-11, 2026-11-12 |
| A5 | Page rendered at the native resolution up to 300 DPI, 1,280 px tiles (ADR-022). | PDF pages rendered at **200 DPI**, then resized to **75%** and cut into **1,024 px tiles** with 160 px overlap. | Measured: smaller tiles (1,024 instead of 1,536 px) on a larger page (75% instead of 50%) raised reading accuracy sharply for every model. The full 100% size gave similar accuracy at a higher cost ($0.14 instead of $0.09 per page). | 2026-11-11 |
| A6 | Not in the architecture. | **New step `remove_duplicates.py`**: when the model reads one symbol as two classes, keep one (the tag decides). | Symbols reported twice were one of the two main error sources on drawings 111 and 412. Adding the step raised correctly assisted cases from 77.2% to 80.3% and removed the only false Exclude. | 2026-11-12 |
| A7 | Marks go around the item **and its tag** without covering the tag (FR-20). | One red mark **around the symbol** of every Include item (K03 and K06, the tag-block marks, are kept as policy but not tested). | The model returns symbol boxes, not tag boxes, and the answer keys hold symbol boxes, so symbol marks can be checked directly. | 2026-11-12 |
| A8 | Each item has a detection confidence and an OCR confidence (FR-04, FR-05). | No confidence values. | The selected model returns no confidence values. Uncertainty is handled by the rules instead: unclear items go to Review. | 2026-11-11 (model choice) |

## 3. Website and Functions

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| W1 | React + TypeScript single-page app with react-konva (ADR-006). | **Server-made pages** (Jinja templates) with one small plain JavaScript file for the review screen. | The website had to be finished in one day and be easy to explain. Server pages are enough for upload, review and export. | 2026-11-13 |
| W2 | Procrastinate job queue on PostgreSQL (ADR-004), separate worker processes (ADR-001, ADR-005), supervisord (ADR-023). | **One background worker thread** with a queue, inside the web app. One process in total. A failure marks the drawing Failed with a message. | The model runs in the cloud, so the server does no heavy work; one thread is enough (measured: 95% of actions under 0.3 s while a drawing is processing). Fewer moving parts to deploy and explain. | 2026-11-13 |
| W3 | Upload PDF only, exactly one page, at most 20 MB (FR-01, ADR-010). | **PDF, PNG or JPG**, at most 20 MB; a PDF may have **up to 10 pages**, each page becomes one drawing (FR-02). One upload at a time per user is still enforced. | The synthetic drawings are PNG images. Multi-page PDFs follow from FR-02. | 2026-11-13 |
| W4 | Manual Add Equipment: draw a new box (FR-10). Move or resize any box (FR-11). | **Not built.** | Dropped to finish the website in one day. Missed symbols are 2.4% in the final evaluation; the approval gate still asks the user to confirm they checked for missed equipment. | 2026-11-13 |
| W5 | Change an item's type (FR-13). | **Not built.** | Planned only "if time allows"; time did not allow. The user can still set the status and edit the tag. | 2026-11-13 |
| W6 | A failed drawing can be retried or reviewed manually (FR-21). | **Retry only.** | Manual-only review needs Manual Add (FR-10), which was dropped. | 2026-11-13 |
| W7 | Live counters per drawing, session and rule, plus Review and correction rates (FR-24). | **Counts per drawing** (Include, Exclude, Review). | Simplified for the one-day build. | 2026-11-13 |
| W8 | Exports: annotated PDF, CSV of all items, CSV of Include items (FR-20). | Annotated PDF and **one CSV** of all items with five columns: file name, page, type, tag, status. | The owner tested the website and asked for one simple CSV; the Include items are found by filtering the status column. | 2026-11-13 |
| W9 | Kept from the architecture, for reference: change any status with the first suggestion kept (FR-09), tag editing (FR-14), "not equipment" (FR-12), change log (FR-15), approval gate (FR-18), reopen (FR-19), "delete my data" (FR-22), 7-day clean-up (FR-23), versions per result (FR-25), anonymous sessions with isolation (ADR-008). | Built as specified. | – | 2026-11-13 |

## 4. Deployment and Operations

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| P1 | One MacBook on the local network, no cloud deployment (A.8, A.2 out of scope). PostgreSQL from Homebrew, no containers (ADR-024). Plain HTTP, reachable only in supervised sessions (ADR-025). | **Cloud:** one Docker container on **Railway** (HTTPS), database **PostgreSQL on Supabase**, files on a Railway volume. A shared **access code** protects the site. Locally the same app runs with SQLite and a local folder. Live at https://web-production-80afa8ab.up.railway.app | Cloud hosting became allowed once the drawings were public. A hosted link makes grading easy. PostgreSQL keeps the architecture's database choice (ADR-003). The access code stops strangers from spending the model credit. | 2026-11-13, 2026-11-14 |
| P2 | Python 3.13 (ADR-013); SQLAlchemy with Alembic migrations (ADR-014). | Python 3.14; SQLAlchemy creates the tables at start-up, no Alembic. | The database starts empty and its shape did not change after deployment, so migrations were not needed yet. | – (technical) |
| P3 | GitHub Actions CI (ADR-028); JSON logs, a metrics sampler and an operator command (ADR-027); release gate with tag-based rollback (ADR-029). | Tests run locally with one command (85 tests, all free). Plain text logs. Railway keeps every deployment and can roll back. Git tag `experiments-final` marks the experiment code. | Not set up within the five-day plan. | – (not decided separately) |

## 5. Evaluation

| # | Architecture said | Built | Why | History |
|---|---|---|---|---|
| E1 | Held-out set of 40–50 real annotated drawing pairs; the false-Exclude cap set after baseline testing (A.7, OQ8). | Development on synthetic drawings 91, 111 and 412 (labels confirmed by the owner); **final evaluation on 5 unseen synthetic drawings** (35, 130, 294, 311, 489, picked at random). False-Exclude cap set at **≤ 5%** before the final run. | Follows from D1. Each drawing costs about $0.07, and the truth labels must be checked by eye. | 2026-11-14 |
| E2 | Three-approach comparison: type rules, rules + text, context method, each scored alone (G.4.3). | **Not done.** | The three stages became one rules step (A3) and the context method was removed (A4), so there are no separate approaches left to compare. Instead, the model ladder compared several models on the same drawings. | 2026-11-11, 2026-11-13 |
| E3 | Manual vs AI-assisted review study by the owner on two matched sets (G.4.4). | **Not done.** No time comparison was measured. | The study was designed to time the department's work on its real drawings (D1). The synthetic drawings are not real plants: their layouts and connections are random and have no engineering meaning, so timing a manual review of them would not show the time saved in real work. The department does not use these drawings, so there was nothing real for them to test. The expected benefit is stated as an expectation, not a result: on real drawings, where the department's manual work takes about 10 minutes per drawing (proposal), the system is expected to save much of that time, because the user only checks the AI result and resolves the Review items instead of going through every symbol. | 2026-11-14 |
| E4 | Performance on the owner's MacBook with local models (NFR-02, NFR-03, NFR-12). | Measured in automated tests at full drawing size: 6 users, 95% of actions within 0.28 s while a drawing was processing; about 15 s per drawing for the model. Memory limit NFR-12 no longer applies (no local models). | Same targets, new setup. | 2026-11-14 |

---

## Not a Deviation

- **Escalation to a stronger model** for uncertain items was an implementation-phase idea, not part of the graded architecture. It was dropped on 2026-11-12; uncertain items go to Review, as the architecture says (FR-08).
- **Pretrained models only, no fine-tuning (ADR-015)** still holds. A fine-tuned detector was considered and rejected on 2026-11-10.
