# Phase 7 Specification — Testing & Evaluation Strategy

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 7 of 8 (New Architecture Checklist): Testing & Evaluation Strategy only
**Status:** Approved by the project owner on 2026-10-27, including the assistant's proposals P7-D8 to P7-D12.
**Nature of this document:** a **plan**. The software tests, the held-out AI evaluation, the three-approach comparison and the manual vs AI-assisted study run after the system is implemented (P7-D4). No expected outcome here is a result. The only measured numbers are from Technical Validations 1 and 2 (Phase 4), cited as such.

## Context

Phases 1–6 fixed the requirements, architecture, AI pipeline, interfaces, data, deployment and release process. Phase 7 defines how to verify that the system meets its objectives:
- a software testing plan
- an AI evaluation plan on held-out drawings
- a fair comparison of the three equipment-selection approaches (professor's feedback, point 4)
- a manual vs AI-assisted review study (professor's feedback, point 5)

These complete report section G.4 and support rubric D (AI validation), H (failure handling) and I (measured vs planned).

**Reused and not repeated:**
- the reference labels and discrepancy list (A.7)
- the data split (D.9)
- the definition of a correctly assisted case (proposal §8: the initial Include or Exclude is correct; Review and missed items do not count)
- the stage configurations A1, A2, A3 and P on cached AI outputs (D.8)
- the TV1 reference extraction and mark-matching rule (I.1)
- the timing events and study export (C.3: E7, E20)
- CI and the local-only tests (G.1)
- the release gate (G.2)
- the experiment records (G.3)
- the failure table (H.4)

---

## 1. Decisions Taken in Phase 7

| # | Decision | By |
|---|---|---|
| P7-D1 | **Evaluation item set = reference marks + unmatched detections.** Each mark is a reference Include item. Each detection that matches no mark is a reference Exclude item. A mark with no detection is a missed item and counts against the system. Limitation: unmarked equipment that the detector also missed is never counted. | Owner |
| P7-D2 | **The false-Exclude cap stays open (OQ8).** It is decided together with the next AI steps after the discussion with the professor. It must be fixed and recorded before the final held-out run (Section 3.6). | Owner |
| P7-D3 | **The KKS and tag-association reference is open (new OQ30).** It is decided after the professor discussion of the Phase 4 tests. Until then, the defined measure is KKS coverage (Section 3.4). | Owner |
| P7-D4 | **The held-out evaluation, the comparison and the study run after implementation.** This phase contains plans only. | Owner |
| P7-D5 | **In the study, the manual condition is the same system with the AI turned off** (Manual Add only): same screen, timing events and output format | Owner |
| P7-D6 | **The study uses 2 × 5 held-out drawings**, matched by size, style and mark count, with alternating order | Owner |
| P7-D7 | **Automated browser end-to-end tests (Playwright)** for the main workflow, run locally and in CI with synthetic PDFs and mocked AI | Owner |
| P7-D8 | Study timing definitions (Section 5.4; closes OQ28) | Assistant proposal, approved by owner |
| P7-D9 | Study bias controls: the owner does not open the study drawings' annotated copies beforehand; the order alternates (ABBA); results are descriptive only | Assistant proposal, approved by owner |
| P7-D10 | AI statistics: 95% bootstrap confidence intervals resampling whole drawings; breakdowns by GT/ST and A3/A1; the false-Exclude breakdown | Assistant proposal, approved by owner |
| P7-D11 | False-Include review and detection precision: the owner reviews every system Include that matches no mark, and a random sample of 100 unmatched detections | Assistant proposal, approved by owner |
| P7-D12 | Software test targets: every rule-table row, state transition and error code has a test; ≥ 80% line coverage for C2 and C3, reported in CI | Assistant proposal, approved by owner |

---

## 2. Software Testing Plan

### 2.1 Test levels

| Level | What is tested | Tool | Runs in | Test data | Pass criterion |
|---|---|---|---|---|---|
| **Unit** | Rule engine: every row of the rule table (A.5), Stage 1 and Stage 2 logic, "later stages never overturn" (FR-06), re-suggestion after a type change; drawing state machine and approval gate; item status lifecycle (initial values never change); KKS parser and OCR-confusion correction; tag-association cost and ambiguity rule; pixel ↔ PDF-point conversion including rotated pages; CSV and annotated-PDF content (Include only, hidden items absent, tag not covered); upload validation; configuration and model-manifest checks | pytest | CI and local | Synthetic items, rule fixtures, synthetic PDFs | All pass; every rule row, transition and error code covered (P7-D12) |
| **Integration** | Transactions T1–T10 (E.4): atomic upload and job deferral, no orphan rows, files written before and deleted after their rows; worker with a mocked pipeline (success, exception, Stage 2/3 skipped → Review); cleanup task; heartbeat recovery | pytest + PostgreSQL 18 (service container in CI) | CI and local | Synthetic PDFs, mocked `PipelineResult` | All pass; no orphan rows; only orphan files that the cleanup task removes |
| **API contract** | Every endpoint E1–E22: request and response schemas, every error code in C.2, `upload_in_progress`, `csrf_rejected`, idempotency by state, last-write-wins logging; OpenAPI schema snapshot (a change must be intentional) | pytest + FastAPI test client | CI | Synthetic | All pass; snapshot unchanged or updated in the same commit |
| **Workflow (end-to-end)** | In a real browser: upload → wait → review (status change, Manual Add, move/resize, type correction with re-suggestion, KKS entry, Not equipment and undo) → approval blocked by Review items → approve with acknowledgements → export three kinds → reopen (exports outdated); failed drawing → retry and manual review; "Delete my data" | Playwright | CI (mocked AI) and local (real worker) | Synthetic single-page PDFs | All pass; the preview always matches the stored state after each step (FR-16) |
| **Failure** | Pipeline exception → Failed, no automatic retry; watchdog time-out → Failed, worker restarted by supervisord; `kill -9` of the worker → Failed after restart; PostgreSQL stopped → 503 and recovery; deletion during processing; full disk (small test volume); invalid configuration or model hash → refuses to start; invalid AI output (schema violation) → controlled failure or Review | pytest + scripts | Local | Synthetic; fault injection as in TV2 | 100% of failures end in a controlled error or Review; the API keeps running (NFR-06, NFR-13) |
| **Security** | Cross-session isolation: session B gets 404 for every resource of session A on every endpoint; CSRF (missing header, foreign origin); malformed and oversized PDFs; path-like and very long file names; OCR text containing instruction-like strings is treated as data; the API never imports AI modules (ADR-013) | pytest | CI | Synthetic | 0 cross-session leaks (NFR-05); all rejections as specified |
| **Performance and multi-user** | Scripted load at 6 and at 10 simulated sessions with the real worker (TV2 `load_test.py` pattern): each session uploads one page, polls, edits, approves, exports; p95 of interactive requests; queue waits against H.2; peak memory | Python load script + metrics file (H.6) | Local, demo setup | Rule-development drawings | p95 < 3 s at 6 sessions (NFR-02); waits within H.2 ±20%; peak AI memory ≤ 24 GB (NFR-12); 0 errors other than intended rejections |
| **Supervised multi-user session** | 6 classmates on the demo setup each complete upload → review → approve → export at the same time; isolation spot checks | Runbook (F.5) + `pid-admin metrics` | Demo | Drawings provided by the owner | All 6 complete the workflow; no crash or restart (NFR-01, NFR-13); p95 < 3 s |
| **AI smoke and regression** | Full pipeline on the rule-development pairs: completes, versions recorded, time per page; rule regression on the 13 rule-development pairs (expected status per item fixed at rule-set release) | pytest + evaluation harness (C9) | Local only | Rule-development pairs | Completes; no unexplained status change against the previous rule-set version; time and memory within NFR-03 and NFR-12 |
| **Setup reproducibility** | Fresh clone following F.4 only | Manual procedure | Local | – | `/health` 200, tests pass, one drawing from upload to export (NFR-11) |

**AI robustness cases** (from proposal §8, applied in the AI smoke tests):
- rotated pages (0/90/180/270°, as in TV1)
- A1 scans at 400 DPI
- low-contrast or noisy scans
- pages with no detections
- crowded regions
- disagreement between detectors (conflict → Review, R23)

VLM-specific tests (hallucination, prompt injection) apply only if a VLM is adopted after the professor discussion. They would then be added with the new ADR.

### 2.2 When tests run

| Trigger | Tests |
|---|---|
| Every push and pull request (CI, G.1) | Unit, integration, API contract, security, Playwright with mocked AI, linting, coverage report |
| Before every release (G.2) | All of the above plus failure, performance, AI smoke and rule regression (local) |
| AI behaviour change (G.3) | Also the held-out evaluation (Section 3) and, if rules or Stage 3 changed, the comparison (Section 4) |
| Before the first demo, and once before submission of the implemented system | Setup reproducibility and the supervised multi-user session |

### 2.3 Requirement → test traceability

| Requirement | Verified by |
|---|---|
| FR-01, FR-02 | Unit (upload validation); API (E1 codes, `upload_in_progress`); E2E |
| FR-03 | Integration (states); E2E (polling) |
| FR-04, FR-05 | AI smoke; held-out evaluation (detection recall, KKS) |
| FR-06, FR-07, FR-08 | Unit (rule engine, no overturn); integration (Stage 2/3 skipped → Review); held-out evaluation |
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

### 2.4 Acceptance gates (from the proposal's Measurable Test Criteria)

| Area | Target |
|---|---|
| Status updates, annotation synchronisation, final output (Include only) | 100% of predefined tests pass (NFR-09) |
| Session separation | 0 cross-session mix-ups (NFR-05) |
| Multi-user operation | 6 simultaneous users complete upload → export (NFR-01) |
| Interactive actions | p95 < 3 s at 6 sessions while AI runs (NFR-02) |
| Background processing | AI jobs never block interactive actions (NFR-04) |
| Failure handling | 100% of failures end in a controlled error or Review (NFR-06) |
| Reproducibility | Setup from README and lock files (NFR-11) |
| Resources | Time per page and peak memory recorded; within NFR-03 and NFR-12 |
| AI | Section 3.6 |

---

## 3. AI Evaluation Plan

### 3.1 Dataset

- **`eval_set_v1`:** the held-out pairs from D.9, about 43 drawings (about 37 GT and 6 ST). The exact list, with the GT/ST and A3/A1 counts, is fixed in a manifest (drawing IDs only, in Git) before any run.
- **Excluded:** the 13 unmarked pairs (exemplars) and the 13 rule-development pairs (tuning and TV1).
- **Never used for:** thresholds, exemplars or rules are never tuned on these drawings. A drawing that is looked at during development is moved out of the set and recorded in the manifest's change log.
- Only the original drawing goes into the system. The annotated copy is used only to extract the reference.

### 3.2 Reference extraction and matching

- **Marks** are extracted from each annotated copy by the TV1 method (I.1): annotation objects, or the difference image after automatic alignment for the ST vector redraws.
  - Each mark is typed by the KKS equipment-unit code read inside it where possible.
  - Untyped marks count in "all marks" only.
- **Matching rule** (fixed in TV1): a mark is matched by a detection whose box centre lies inside the mark box expanded by 50% of its longer side. 25% and 100% are reported as a sensitivity check.
  - If several detections match one mark, the one with the highest score represents the mark. The others are counted and reported as duplicates, not as separate items.
- **Item set (P7-D1):**
  - M = all marks (reference Include)
  - U = all detections that match no mark (reference Exclude)
  - N = M ∪ U
  - Detector classes that create no item (for example flow arrows) are not in U.

### 3.3 Outcomes per item

Every item in N gets exactly one outcome for a given configuration. The outcomes sum to 100%.

| Outcome | Item | System's **initial** status |
|---|---|---|
| Correct Include | Mark | Include |
| Correct Exclude | Unmatched detection | Exclude |
| False Exclude | Mark | Exclude |
| False Include | Unmatched detection | Include |
| Review | Mark or unmatched detection | Review |
| Missed | Mark | No matching detection |

### 3.4 Metrics

| Metric | Definition |
|---|---|
| **Correctly assisted cases** | (Correct Include + Correct Exclude) ÷ \|N\|. **Target ≥ 60% for configuration P** (A.7). |
| False Include rate | False Include ÷ \|N\| |
| False Exclude rate | False Exclude ÷ \|N\| (also reported ÷ \|M\|, the share of marked equipment lost) |
| Review rate | Review ÷ \|N\| |
| Missed rate | Missed ÷ \|N\| (also ÷ \|M\| = 1 − detection recall) |
| Correctly assisted on marks only | Correct Include ÷ \|M\|. Shows how much of the real VR scope the system handles correctly, independent of how many extra detections it Excludes. |
| Detection recall | Matched marks ÷ \|M\|, overall and per mark type (valve, instrument, major equipment, other) |
| Detection precision (estimate) | (Matched detections + detections judged real equipment in the owner's random sample of 100 from U) ÷ all detections (P7-D11) |
| Annotation discrepancies | False Includes that the owner judges clearly supported by the criteria. They are listed with their rule ID, **still counted** as False Include (not relabelled, A.7), and their count is reported. |
| False Excludes by rule, type and stage | A table of every False Exclude by rule ID, equipment type and deciding stage (A.7). Rule-based Excludes that conflict with the annotation (for example R06 on a marked instrument-isolation valve) are labelled "policy conflicts" in the table, but still counted. |
| KKS coverage | Share of matched marks whose item has a valid KKS, read inside or next to the mark (TV1 measure D4). This is the defined measure until OQ30 is decided (P7-D3). |
| KKS and tag-association accuracy | Defined after OQ30 is decided |
| Time and memory | Time per page (A3, A1) and peak memory per run (NFR-03, NFR-12) |

**Note on the item set.** Because every unmatched detection is a reference Exclude, a detection that is not real equipment and is Excluded by the system counts as correctly assisted. To keep this visible, the report always shows \|U\|, "correctly assisted on marks only" and the detection-precision estimate next to the headline figure.

### 3.5 Reporting

- Every metric with a **95% bootstrap confidence interval**, resampling whole drawings (2,000 resamples), because items on one drawing are not independent (P7-D10).
- Breakdowns by style (GT / ST) and size (A3 / A1). ST results are marked low-weight (about 6 drawings).
- A per-drawing table (drawing ID, counts per outcome, time) and the false-Exclude table (Section 3.4).
- One experiment record in `experiments/` (G.3): Git commit, version set, `eval_set_v1` manifest hash, configuration, all metrics. Numbers and drawing IDs only (P4-D5).

### 3.6 Protocol and acceptance

1. Freeze the configuration, rule set and model versions (version set) and tag the candidate.
2. Freeze `eval_set_v1` and the reference extraction (the reference is extracted once and stored with its own hash).
3. **Fix the false-Exclude cap (OQ8) and record it in the experiment plan before the run** (P7-D2).
4. Run the harness (C9) once: the AI pipeline runs once per drawing, and the four configurations are computed from the cached outputs (Section 4).
5. The owner reviews the False-Include list (discrepancy or not) and the 100-detection precision sample. These judgements are recorded in the experiment record.
6. Compute the metrics, confidence intervals and tables, and write the experiment record.
7. Acceptance for P:
   - correctly assisted ≥ 60%
   - false-Exclude rate within the cap
   - time and memory within NFR-03 and NFR-12

   The result is reported as measured, whether it passes or fails.

A re-run after any change is a new experiment record. The held-out set is not reused for repeated tuning. If several candidate changes are tried, they are compared on the rule-development pairs, and only the selected one is run on the held-out set.

**Phase 4 evidence relevant to this target.** These are measurements on 5 tuning drawings, not predictions for the held-out set:
- the valve and instrument detector found 48% of marks
- no tested method found major equipment
- line tracing Excluded 27% of marked valves (I.1)

These make the 60% target **at risk**, and the next AI steps are decided after the professor discussion (A.11, OQ6, OQ7, OQ17).

---

## 4. Three-Approach Comparison

### 4.1 Configurations

| Configuration | Stages | Question answered |
|---|---|---|
| A1 Type-only | 1 | What can equipment type alone decide? |
| A2 Rules + nearby text | 1 + 2 | What does nearby text (instrument codes, "not installed", filter text, KKS consistency) add? |
| A3 Context-aware | 1 + 3 | What does process context (connections) add, without text? |
| P Progressive system | 1 + 2 + 3 | The deployed system |

### 4.2 Fairness controls

- **Same drawings and same reference:** `eval_set_v1` and one reference extraction.
- **Same AI outputs:** the pipeline runs once per drawing, and the four configurations reuse the cached detections, text tokens, tag links and Stage 3 evidence (D.8). So detection and OCR errors are identical for all four, and differences come only from the selection method.
- **Same item set N, same outcome table and same metrics** (Section 3).
- **Same rule-set version** for all four. If Stage 3 is replaced after the professor discussion, A3 and P use the new method, and its version is recorded.
- **No tuning on held-out drawings** for any configuration.

### 4.3 Analysis

| Analysis | Purpose |
|---|---|
| All Section 3.4 metrics for each configuration, with confidence intervals | Overall comparison |
| Paired differences (A2 − A1, A3 − A1, P − A2, P − A3) in correctly assisted, false-Exclude and Review rates, with paired bootstrap confidence intervals over drawings | Whether each added stage helps, and at what cost in false Excludes |
| Same metrics on the **context-needed subset** (items whose type maps to rule rows R04/R06/R07/R09 and R08/R10: manual valves and drain, bypass and recirculation items) | Where the context method is supposed to help |
| For P: the share of items decided at Stage 1, 2 and 3 and left in Review, with correctness per stage | Answers the professor's question of **which decisions can be made from type alone, which need text, and which need context**, with measured shares |
| Review rate per configuration | Shows whether a configuration "wins" only by sending more items to Review |

The findings are reported as measured, including the case where a later stage adds no benefit or increases false Excludes (as Phase 4 found for Stage 3).

---

## 5. Manual vs AI-Assisted Review Study

### 5.1 Purpose

To find out whether the AI assistance actually makes the review faster and more reliable (professor's feedback, point 5), measuring:
- total completion time
- correction time
- missed equipment
- false exclusions
- final output quality

### 5.2 Participant

The project owner, who does the department's drawing review work. Classmates do not take part (A.1). Limitation: a single participant who also built the system (A.10).

### 5.3 Drawings and conditions

- **Drawings (P7-D6):** 10 drawings from `eval_set_v1`, split into two sets of 5, matched in pairs by:
  - style (GT/ST)
  - size (A3/A1)
  - number of reference marks (within ±20%)

  The owner does not open the annotated copies of these drawings before the study (P7-D9).
- **AI condition:** the full system (configuration P, current release). The owner checks and corrects the AI results, uses Manual Add for missed items, approves and exports.
- **Manual condition (P7-D5):** the same system and screen with AI processing turned off (a configuration switch). The drawing is rendered, but no items are created. The owner adds every item with Manual Add, sets its status, approves and exports.

### 5.4 Procedure and measures

**Procedure:**
- Practice first: one rule-development drawing in each condition, which is not measured.
- Matched pair *i* is reviewed with one drawing in each condition. The condition that goes first alternates by pair (ABBA order), to spread the learning and fatigue effects.
- There is a short break between drawings, and the study runs in at most two sittings.
- After each sitting, the owner downloads the study export (E20) before the 7-day cleanup.

**Measures (P7-D8; closes OQ28):**

| Measure | Definition | Source |
|---|---|---|
| Total completion time | From upload to approval of the drawing. It includes waiting for the AI in the AI condition. | `drawing_event` (queued → approved) |
| Hands-on time | From the first `review_opened` to approval | `drawing_event` |
| Correction time | AI condition: hands-on time, i.e. time spent checking and correcting AI output. Manual condition: hands-on time, since all work is manual. Reported together with the number of edits. | `drawing_event`, `change_log` |
| Number of edits | Change-log entries, by type (status, Manual Add, box, type, KKS, hidden) | `change_log` |
| Missed equipment | Reference marks with no visible Include item in the final output | Final items vs marks (matching rule of Section 3.2) |
| False exclusions | Reference marks whose matched item is finally Exclude or hidden | Final items vs marks |
| Final output quality | Precision, recall and F1 of the final Include set against the marks; share of Include items with a KKS; annotation discrepancies listed as in Section 3.4 | Final items vs marks |

**Reference for the department's own time:** about 10 minutes per drawing (workplace observation, proposal §1). This is context only, not a measurement of this study.

### 5.5 Analysis

- A per-drawing table of all measures for both conditions, and the per-pair differences (AI − manual).
- Medians and ranges per condition.
- With n = 5 pairs and one participant, **no statistical significance is claimed**. The results are presented as descriptive evidence of whether AI assistance helps in this setting (P7-D9).

### 5.6 Threats to validity

| Threat | Mitigation / reporting |
|---|---|
| Single participant who built the system | Stated as a limitation; the participant knows the UI equally well in both conditions |
| Learning effect (the same person reviews similar drawings) | Matched pairs, alternating order, practice drawings first |
| Prior knowledge of the drawings | Annotated copies not opened beforehand; drawings never used in development |
| Annotated copies may be incomplete (A2) | Discrepancies listed, not relabelled |
| Small sample | Descriptive reporting only |
| Manual condition uses this system, not the department's PDF tool | Chosen for a fair comparison (same tool, same timing); stated as a difference from real practice |

### 5.7 Confidentiality

All drawings stay on the laptop. Only times, counts and drawing IDs go into the experiment record and the report.

---

## 6. Open Questions

| ID | Question | Status |
|---|---|---|
| OQ8 | Maximum acceptable false-Exclude rate | **Open (P7-D2):** decided with the AI next steps after the professor discussion; must be fixed before the final held-out run |
| OQ28 | How total and correction time are derived | **Closed:** Section 5.4 |
| OQ30 (new) | Reference for KKS and tag-association accuracy (for example, owner-typed KKS on a subset of held-out drawings) | Open: after the professor discussion of the Phase 4 tests; until then KKS coverage is reported |

## 7. Decision Log (2026-10-27)

P7-D1 item set = marks + unmatched detections · P7-D2 false-Exclude cap open · P7-D3 KKS reference open (OQ30) · P7-D4 evaluations after implementation · P7-D5 manual condition = system without AI · P7-D6 2 × 5 drawings · P7-D7 Playwright end-to-end tests · P7-D8 to P7-D12 assistant proposals, approved by the owner. Phase 7 approved 2026-10-27.
