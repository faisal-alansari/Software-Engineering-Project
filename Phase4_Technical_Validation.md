# Phase 4 Specification — Technical Validation

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 4 of 8 (New Architecture Checklist): Technical Validation only
**Status:** Approved by the project owner on 2026-10-27. Experiments run and documented; owner decisions on the results in Section 7.
**Evidence:** `architecture_deliverable/Technical_Validation_1/` (AI feasibility) and `architecture_deliverable/Technical_Validation_2/` (integration), each with README, code, lock file and `results/`.
**Not done here:** API endpoints and schemas (Phase 5), deployment and observability (Phase 6), evaluation on the held-out set (Phase 7), diagrams (Phase 8).

## Context

Phases 2 and 3 left several choices provisional until Phase 4. Rubric section I requires at least two small, real, reproducible experiments, each reported with question, setup, commands/code, observed results, limitations and design implication, and with measurements kept apart from estimates. The checklist asks for a detector test (TV1) and an API → database → background-job test (TV2).

---

## 1. Decisions Taken During Phase 4

| # | Decision | By |
|---|---|---|
| P4-D1 | TV1 runs all seven parts of the Phase 3 §11 plan | Owner |
| P4-D2 | TV1 uses rule-development pairs (G1, G2, S2, S5, S8), original + annotated; the held-out set is untouched. Amends P3-D10: rule-development pairs also serve TV1. | Owner |
| P4-D3 | Reference = marks of the annotated copies, extracted by script; plus a local precision check | Owner |
| P4-D4 | Exemplar candidates found by script from KKS codes on the unmarked drawings | Owner |
| P4-D5 | Deliverable and Git hold numbers only (drawing IDs, no images, no tag text, no drawing titles) | Owner |
| P4-D6 | Phase 4 also measures OQ5, OQ11, OQ12, OQ16 | Owner |
| P4-D7 | PostgreSQL 18 from Homebrew, on the host | Owner |
| P4-D8 | All model and package downloads approved | Owner |
| P4-D9 | Pass/fail gates preregistered before any run (Section 2) | Owner |
| P4-D10 | Target for A1 pages: 7 min (instead of 9.5 min), because 9.5 min is too close to the ~10 min manual time per drawing | Owner |
| P4-D11 | The AI assistant may view the exemplar candidate crops and choose the exemplars (24 chosen, `exemplars_v1-e463b403e316`) | Owner |
| P4-D12 | The AI assistant may view the review regions and judge precision and Stage 3 decisions itself (instead of the owner) | Owner |

---

## 2. Preregistered Gates and Outcomes

Matching rule (fixed in advance): a mark counts as detected when a detection's box centre lies inside the mark box expanded by 50% of its longer side; 25% and 100% are reported as sensitivity.

| Gate | Condition | Measured | Outcome |
|---|---|---|---|
| D1 dimtri009 | Recall of valve/instrument marks ≥ 0.50 and precision ≥ 0.60 | Recall 0.484 (59/122); precision 0.622 (79/127) | **Failed** (narrowly, on recall) |
| D2 Major equipment | OWLv2 recall ≥ 0.40, precision ≥ 0.50; no better alternative | OWLv2: 16,000–76,000 boxes per page, precision ≈ 0; template matching 0.021; VLM 0.064 | **Failed** (all methods) |
| D3 VLM | Beats detectors by ≥ 0.10 recall and precision, ≤ 20 s per tile | Precision 0.064; up to 22 s per tile; 9.7 GB | VLM does not beat them → **ADR-018 confirmed** |
| D4 Text | Full KKS inside ≥ 0.60 of marks; text step ≤ 3 min/page | 0.567; RapidOCR mobile 25–52 s per page | **Failed on coverage**; time passes |
| D5 Stage 3 | ≥ 0.70 of decided valves correct; ≤ 0.10 of marked valves Excluded | 1 of 8 rated decisions correct; 0.271 of marked valves Excluded | **Failed** |
| T Time | A3 ≤ 3 min, A1 ≤ 7 min | A3 0.55–0.76 min; A1 1.27 min | **Passed** |
| M Memory / OQ5 | n × peak ≤ 24 GB and parallel ≤ 1.5 × single | Peak 4.4 GB; 2 workers 1.58–1.67 × | **N = 1** |
| E Environment / OQ19 | PyTorch + PaddlePaddle in one process | Works in both import orders | **Passed** |
| C Coordinates / OQ16 | ≤ 1 px round trip at 0/90/180/270° | ≤ 0.085 px | **Passed** |
| Q Queue / OQ9, OQ10, OQ15 | Stalled → Failed ≤ 120 s; hung → Failed ≤ limit + 30 s; no orphans | 37.1 s; 9.79 s (limit 10 s); no orphans | **Passed** |
| X Export / OQ11 | Interactive p95 < 3 s with 6 sessions under AI load + export; CSV and A3 PDF < 3 s | p95 0.236 s; exports ≤ 0.145 s | **Passed** |
| B Browser / OQ12 | Renderer ≤ 2 GB, ≥ 30 fps | ≤ 0.93 GB at 98.6 MP; 88–120 fps | **Passed** |

The integration and infrastructure gates all pass. The AI-accuracy gates D1, D2, D4 and D5 fail.

---

## 3. Technical Validation 1 — Summary

Full report: `architecture_deliverable/Technical_Validation_1/README.md`.

**Question:** can the selected pretrained models find the required equipment on the company's real scans, within the time and memory targets?

**Setup:** five rule-development drawings (GT A3 rotated, GT A1 at 400 DPI, three ST A3). Reference: 240 marks taken from the annotated copies. The ST annotated copies are vector redraws with a different page frame and were aligned automatically (correlation 0.92–1.00). Marks were typed by the KKS unit code inside them (valve 61, instrument 61, major 12, other 7, untyped 99). Precision was judged in 10 review regions.

**Main findings:**

1. **dimtri009 is usable for valves but not complete.**
   - Fast: 0.4–1.9 s per page on MPS.
   - Valve precision 0.66, instrument precision 0.25.
   - It fails on the heavy-line ST style of S2 (0 of 42 boxes correct).
   - Its Rupture_disk and Sight_glass classes produced no correct box (0 of 46); they fire on pipe tags and logic diamonds.
   - Recall of marked valves/instruments is 0.48, weakest on ST instrument tags.
2. **No training-free method finds major equipment.**
   - OWLv2 image-guided scores saturate on line drawings, with both the transformers default query and the paper's box-conditioned query.
   - Template matching matches rectangles everywhere and never matched a pump.
   - The local VLM's boxes are mostly wrong (precision 0.064).
3. **PaddlePaddle is too slow on this Mac.** Its CPU runtime needs 515 s for one A3 page. RapidOCR runs the same PP-OCRv5 models 5× faster with server models and about 18× faster with mobile models, with equal KKS yield. None of the drawings has a usable text layer.
4. **Stage 3 line tracing is not reliable.** Drain/main-line decisions are often reversed, and 27% of marked valves were Excluded.
5. **The production configuration easily meets the time target** (A3 ≤ 0.76 min, A1 1.27 min end to end, 4.4 GB). Two parallel workers slow each page by 1.6×, so one worker is kept.
6. **The coordinate conversion for the annotated export is exact** to 0.085 px, including rotated pages.

**Changes made during TV1, documented as such:**
- OWLv2 was run with two query methods.
- The OCR runtime was switched to RapidOCR after the PaddleOCR measurement, as allowed by the D4 fail path and ADR-019's fallback.
- Two-line ST tag merging and unit-only tag parsing were added after token-shape analysis of S2, a tuning drawing.
- The OQ16 test was corrected after overlapping markers produced false errors; the first run is kept.

---

## 4. Technical Validation 2 — Summary

Full report: `architecture_deliverable/Technical_Validation_2/README.md`.

**Question:** do FastAPI, PostgreSQL 18 and Procrastinate work together as designed, including failure cases, export timing and the browser display?

**Setup:**
- FastAPI 0.162.0, SQLAlchemy 2.1.6, psycopg 3.3.6, Procrastinate 3.10.0, PostgreSQL 18.6 (Homebrew, localhost).
- One API process and one worker. A stub pipeline renders the real page and then succeeds, raises, hangs or sleeps.
- Browser test: React 19.3.1, react-konva 19.3.2 and Konva 10.9.0 in Google Chrome.

**Results:**
- **Scenarios:** 9 of 9 passed on the first run.
  - Saving and retrieving results works.
  - A forced failure after deferral leaves no drawing or job behind.
  - Invalid uploads are rejected with nothing stored.
  - A pipeline exception fails the drawing without an automatic retry; the user's Retry works.
  - A hung step is ended by the watchdog at 9.79 s (10 s test limit).
  - A worker killed with `kill -9` is detected 37.1 s after restart.
  - Other sessions get 404; a stopped database gives 503.
- **Load:** with 6 sessions, a real OCR process and continuous A1 annotated-PDF exports, interactive p95 was 0.236 s. Exports take 0.12–0.15 s (PDF) and 4 ms (CSV).
- **Browser:** one full-resolution page image up to 98.6 MP stays at ≤ 0.93 GB renderer memory and 88–120 fps.

**Mechanisms confirmed for Phase 5–6:**
- Jobs are deferred through the request's own database connection (`configure(connection=...)`).
- Stalled jobs are detected by heartbeat at worker start and every 10 s.
- A per-drawing watchdog marks the drawing Failed ("timed out") and ends the worker process, so a process supervisor must restart it.

---

## 5. Open Questions — Status After Phase 4

| ID | Question | Status |
|---|---|---|
| OQ5 | Number of parallel workers | **Closed:** N = 1 (1.6 × slowdown with 2) |
| OQ6 | Major-equipment detection | **Closed:** no training-free method works; Manual Add (decision needed, Section 7) |
| OQ7 / OQ21 | Stage 3 method and its reliability | **Answered:** geometric tracing unreliable; next step is an owner decision (Section 7) |
| OQ9 | Stalled jobs after a crash | **Closed:** detected after 37 s |
| OQ10 | Time-limit enforcement | **Closed:** watchdog + worker restart |
| OQ11 | Export timing and interactive latency | **Closed:** all exports ≤ 0.15 s; p95 0.24 s under load |
| OQ12 | Browser memory | **Closed** on this Mac and Chrome: single image is enough up to 98.6 MP; tile fallback kept for weaker clients |
| OQ15 | Atomic upload | **Closed:** shared-connection deferral |
| OQ16 | Coordinate round trip | **Closed:** ≤ 0.085 px |
| OQ17 | dimtri009 on real scans | **Answered:** valve precision 0.66, recall 0.48; fails on ST heavy-line style |
| OQ19 | PyTorch + PaddlePaddle in one process | **Closed:** works, but PaddlePaddle is too slow (Section 7) |
| OQ20 | A1 time per page | **Closed:** 1.27 min |
| OQ22 | Text-layer quality and rule | **Answered:** no usable text layer on the test drawings; the "≥ 20 words" rule would misfire on G2 |
| NFR-15 | Separate class for large exports | **Answered:** not needed for current page sizes |
| New | Major-equipment automation, instrument recall on ST drawings, Stage 3 replacement | Open (future work or later phases) |

---

## 6. Limitations of the Validation

- Only five tuning drawings; settings were tuned on the same drawings, so the results are optimistic for unseen drawings. The held-out evaluation remains Phase 7.
- Reference marks cover only selected items, and many could not be typed (99 of 240). Only 12 marks were major equipment.
- Precision and Stage 3 correctness were judged by the AI assistant with the owner's permission, not by an engineer. Missed symbols were not counted.
- One laptop, one browser, one run per scenario; the TV2 pipeline is a stub.

---

## 7. Proposed Changes and Owner Decisions

Proposals based on the measurements, with the owner's decision of 2026-10-27.

| # | Proposal | Evidence | Affects | Owner decision |
|---|---|---|---|---|
| PR-1 | Keep dimtri009 as the only automatic detector (still provisional). Send its Rupture_disk and Sight_glass detections straight to Review, or drop them. | Best available; 0 of 46 correct for those classes; what-if precision 0.456 → 0.58 | ADR-016, D.4–D.6, rule mapping | **Not decided.** Results recorded; next step after discussion with the professor |
| PR-2 | Reject OWLv2 and template matching. Major equipment (pump, tank, heater, heat exchanger, filter, motor) is added with Manual Add, and the approval step's "I checked for missed equipment" covers it. | D2 failed for all methods | ADR-017, D.2–D.4, FR-10 | **Not accepted.** The owner does not abandon the detection models or make Manual Add the main solution now. ADR-017 stays provisional with a failed validation; the failure is documented and discussed with the professor after submission. |
| PR-3 | Switch the OCR runtime to RapidOCR (ONNX Runtime) with PP-OCRv5 **mobile** models. Remove PaddlePaddle from the environment. Keep the text-layer check, but replace the "≥ 20 words" rule with a KKS-based rule. | 515 s vs 25–52 s per page; equal KKS yield | ADR-019, D.4, B.1 stack | **Accepted** (RapidOCR with PP-OCRv5 mobile models) |
| PR-4 | Stage 3: (a) turn geometric tracing off, so context-dependent valves stay Review (simplest, safe), or (b) design and test a VLM/hybrid context method (new ADR and its own validation). The three-approach comparison (Phase 7) keeps A3 as a measured configuration either way. | D5 failed | ADR-021, FR-06, D.6.1, Phase 7 plan | **Not decided.** Stage 3 stays as designed and documented, with its failed validation; next step after discussion with the professor |
| PR-5 | One worker process (N = 1). | 1.6 × slowdown with 2 | ADR-005, capacity note | **Accepted** |
| PR-6 | Confirm NFR-03 (≤ 3 min per A3 page) and set the A1 target at 7 min. Close NFR-15's separate class. | Gate T, OQ11 | A.6 NFR table | **Accepted** |
| PR-7 | Record the time-limit mechanism (watchdog + supervisor restart), shared-connection deferral and heartbeat recovery as validated mechanisms. | TV2 | ADR-004, B.4 | **Accepted** |
| PR-8 | Keep the single full-resolution PNG display; the tile pyramid stays as a documented fallback. | OQ12 | ADR-010, B.6 | **Accepted** |

**No further experiments in Phase 4 (owner, 2026-10-27).** The deliverable documents both successful and failed tests with their limitations. The failed tests (D1, D2, D4, D5) are discussed with the professor after submission, and the next technical steps are decided then.

---

## 8. Decision Log (2026-10-27)

P4-D1 to P4-D12 above. Gate outcomes in Section 2. P4-D13 OCR runtime: RapidOCR + PP-OCRv5 mobile (PR-3) · P4-D14 one worker (PR-5) · P4-D15 NFR-03 confirmed, A1 target 7 min, no separate large-export class (PR-6) · P4-D16 validated job mechanisms adopted (PR-7) · P4-D17 single full-resolution display, tile fallback kept (PR-8) · P4-D18 no further experiments now; ADR-016, ADR-017 and ADR-021 stay provisional with their measured results; PR-1, PR-2 and PR-4 not decided, to be revisited after the professor's feedback.
