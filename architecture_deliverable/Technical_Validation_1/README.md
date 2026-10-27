# Technical Validation 1 — AI Feasibility on Real P&ID Drawings

**Status:** run on 2026-10-27 on the project laptop (MacBook Pro, Apple M4 Max, 14 CPU cores, 36 GB, macOS 15 / Darwin 24.6). Every number below is **measured** and copied from `results/`. Statements marked *what-if* or *estimate* are not measurements.

**Confidentiality:** the drawings are company data. They were read in place from a local folder; all renders, crops, OCR text, marks and detections stay in a local data directory (`~/pid_tv_data`, outside Git). This folder holds only code, model identities and numbers. Drawings are referred to by ID (G1, G2, S2, S5, S8). The AI assistant did not view drawing images, except the exemplar candidate crops and the review regions, which the owner cleared for viewing (Section 3.5).

## 1. Question

Can the provisional AI choices of Phase 3 find the required equipment types on the company's real scanned drawings, within the time and memory targets?

| Part | Phase 3 choice under test | ADR |
|---|---|---|
| 1 | `dimtri009/rfdetr-pid-detector` for valves, fittings, instruments | ADR-016 |
| 2 | OWLv2 one-shot detection with an exemplar library for major equipment | ADR-017 |
| 3 | Template matching (alternative to part 2) | ADR-017 alternative |
| 4 | Local VLM probe (Qwen3.5-9B) | ADR-018 |
| 5 | PDF text layer, else PaddleOCR PP-OCRv5 | ADR-019 |
| 6 | Stage 3 geometric line tracing | ADR-021 |
| 7 | All models in one Python 3.13 process | ADR-013, OQ19 |
| + | End-to-end time per page, memory, parallel workers, coordinates | NFR-03, NFR-12, OQ5, OQ16, OQ20 |

## 2. Preregistered gates (fixed before any run, approved by the owner)

Matching rule: a mark counts as detected if a detection's box centre lies inside the mark box expanded by 50% of its longer side (25% and 100% reported as sensitivity). Marks are typed by the KKS equipment-unit code read inside them; untyped marks count only in "all marks".

| Gate | Pass condition |
|---|---|
| D1 dimtri009 | Recall of valve/instrument marks ≥ 0.50 **and** precision ≥ 0.60 |
| D2 Major equipment | OWLv2 recall ≥ 0.40, precision ≥ 0.50, and no alternative better by ≥ 0.10 recall at precision ≥ 0.50 |
| D3 VLM | VLM beats both detectors by ≥ 0.10 recall and precision at ≤ 20 s per tile (else ADR-018 confirmed) |
| D4 Text | Valid KKS inside ≥ 0.60 of marks; text step ≤ 3 min per page |
| D5 Stage 3 | ≥ 0.70 of decided valves correct and ≤ 0.10 of marked valves Excluded |
| T Time | A3 ≤ 3 min, A1 ≤ 7 min end to end |
| M Memory / OQ5 | N = largest n with n × peak ≤ 24 GB and parallel time ≤ 1.5 × single |
| E Environment | PyTorch + PaddlePaddle run in one process |
| C Coordinates | Pixel ↔ PDF-point round trip ≤ 1 canonical pixel at 0/90/180/270° |

## 3. Setup

### 3.1 Software and models (exact)

| Item | Version / identity |
|---|---|
| Python | 3.13.13, uv 0.13.5, `uv.lock` in this folder |
| PyTorch / torchvision | 2.14.1 / 0.29.1 (Apple MPS, CPU fallback enabled) |
| rfdetr | 1.11.2 (`RFDETRBase`) |
| Detector weights | `dimtri009/rfdetr-pid-detector`, revision `bc41b7c6c2df…`, `checkpoint_best_total.pth`, SHA-256 `063a43b7fbc4…` |
| transformers / OWLv2 | 5.21.0 / `google/owlv2-base-patch16-ensemble`, revision `cfd3195ba4ea…` |
| PaddleOCR / PaddlePaddle / PaddleX | 3.7.0 / 3.3.1 / 3.7.2 |
| RapidOCR / ONNX Runtime | 3.10.0 / 1.31.1, PP-OCRv5 (server and mobile) |
| OpenCV (headless), scikit-image, skan, SciPy, NumPy | 5.0.0.93, 0.26.0, 0.13.1, 1.18.1, 2.3.5 |
| PyMuPDF / Pydantic | 2.0 / 2.14.1 |
| VLM | `qwen3.5:9b` through Ollama (local, 6.6 GB) |
| Exemplar library | `exemplars_v1-e463b403e316` (`exemplars_manifest.json`: 24 crops — pump 5, motor 4, tank 4, filter 5, heater 3, heat exchanger 3) |

Models were downloaded once (`download_models.py`) and run offline (`HF_HUB_OFFLINE=1`).

### 3.2 Drawings

| ID | Group | Page | Canonical image (300 DPI) | Marks in annotated copy |
|---|---|---|---|---|
| G1 | GT, rule-development | A3, page rotated 90°, scan 300 DPI | 4,963 × 3,509 | 60 |
| G2 | GT, rule-development | A1, scan 400 DPI | 9,935 × 7,017 | 14 |
| S2 | ST, rule-development | A3, 300 DPI | 4,963 × 3,509 | 89 |
| S5 | ST, rule-development | A3, 300 DPI | 4,963 × 3,509 | 26 |
| S8 | ST, rule-development | A3, 300 DPI | 4,963 × 3,509 | 51 |

The 13 rule-development pairs are the tuning set of P3-D10; the held-out evaluation set was not touched. Exemplars came from the 11 annotated copies that contain no marks (the script found 11 of the 13 "unmarked" pairs of P3-D10).

### 3.3 Reference (`inventory.py`, `extract_marks.py`, `marks.py`)

- Marks are the PDF annotation objects (`Circle`, `Square`) of the annotated copies: 240 marks in total.
- The ST annotated copies turned out to be vector redraws with a different page frame (rotated 180° or 270°, no embedded scan). Each annotated page was aligned to its original by ORB feature matching + RANSAC (similarity transform): inlier matches 4,099–15,323, normalised correlation after alignment 0.92–1.00, scale 1.000–1.0003. All 240 marks fall inside the page.
- Marks were typed by the KKS equipment-unit code read inside them (full KKS, or the unit part alone, which is how ST drawings write most tags): valve 61, instrument 61, major equipment 12, other 7, untyped 99. Many ST marks circle the symbol, not the tag (S2: 82 of 89 untyped).
- Precision review (Section 3.5): 10 regions of 1,920 × 1,920 px, two per drawing (the S2 and S5 pairs overlap; each box was judged once).

### 3.4 Methods as run

| Step | Configuration |
|---|---|
| Render | PyMuPDF, canonical grayscale at min(native, 300) DPI; 150 DPI copy for major equipment |
| RF-DETR | 1,280 px tiles, 20% overlap (also 640 px; also CPU), keep 0.30, accept 0.60, per-class NMS 0.5 |
| OWLv2 | 960 px tiles of the 150 DPI page (25% overlap), each exemplar embedded once, threshold 0.60 × class self-match. Run 1: query = highest-objectness box (transformers default). Run 2: query = box with highest IoU to the exemplar (OWL-ViT paper). |
| Template matching | OpenCV `TM_CCOEFF_NORMED`, scales 0.8–1.25, 4 rotations, threshold 0.60, NMS 0.5 |
| VLM probe | 960 px tiles of the 150 DPI page: up to 4 tiles with a major-equipment mark + 2 random per drawing (22 tiles); JSON schema output, temperature 0 |
| Text | Text layer checked first; OCR on 1,280 px tiles, 50% overlap, 0° and 90° passes, de-duplication, merging of split tags on one line and of the two-line ST form (system part above unit part; added after token-shape analysis of S2, a tuning drawing) |
| Stage 3 | Otsu binarisation, symbol and text boxes masked, skeleton, snap 0.5 × diagonal, trace with pass-through of valves/fittings, classification R06/R07/R04/Review (Phase 3 §6.1); uses RF-DETR items only, because the major-equipment outputs were unusable |

### 3.5 Who judged precision

The plan foresaw a local check by the owner. The owner cleared the review regions and the exemplar candidate crops as non-confidential and asked the AI assistant to do both tasks on 2026-10-27. **Precision and Stage 3 correctness were therefore judged by the AI assistant, not by the owner.** Verdicts: *correct* (real symbol of the claimed type), *real symbol, wrong type*, *not a symbol*. Missed symbols were not counted.

## 4. Local data files and commands

The drawings and everything derived from their images stay outside Git, in `~/pid_tv_data` (override with `PID_TV_DATA`). The drawing folder is set with the variable read in `common.py` (`DRAWINGS_ROOT`). Before the commands below, the local data folder needs:

| File | Content | How it is created |
|---|---|---|
| `rule_dev_ids.json` | The 13 rule-development IDs (G1–G3, S1–S10), each mapped to a distinctive part of its PDF file name | Written by hand from `equipment_selection_criteria_updated.md`, Section 2. It is kept local because the file names contain drawing titles. Format: `{"G1": "<part of file name>", …}` |
| `registry.json` | ID → original and annotated file paths, group (GT/ST) and role (`rule_dev`, `unmarked`, `held_out`) | Written by `inventory.py` |
| `exemplar_review/exemplar_selection.json` | The 24 chosen exemplars (candidate ID, class, box in the crop) | A copy is in `results/exemplar_selection.json` (IDs and boxes only); copy it to this path to rebuild the identical library |
| `review/review_result.json` | Precision and Stage 3 verdicts for the review regions | A copy is in `results/review_verdicts.json` (IDs, boxes' types, scores and verdicts only); copy it to this path to recompute the same evaluation |

Everything else in the local folder (renders, marks, detections, OCR tokens, crops) is regenerated by the commands. The models are downloaded at the pinned revisions in `download_models.py`, and the RF-DETR checkpoint is checked against its SHA-256.


```bash
cd architecture_deliverable/Technical_Validation_1
uv sync
uv run python download_models.py
uv run python env_check.py torch_first && uv run python env_check.py paddle_first
uv run python inventory.py && uv run python extract_marks.py
uv run python run_ocr.py rapid_server test S2 G1 G2 S5 S8
uv run python run_ocr.py rapid_mobile test S2 G1 G2 S5 S8
uv run python ocr_microbench.py paddle_server_8      # also paddle_mobile_8, rapidocr_v5_server, rapidocr_v5_mobile
uv run python detect_rfdetr.py mps 1280 S2 G1 G2 S5 S8
uv run python detect_rfdetr.py mps 640 S2 G1 G2 S5 S8
uv run python detect_rfdetr.py cpu 1280 S2 G1 G2
uv run python run_ocr.py rapid_mobile unmarked GT-33 GT-35 ST-05 ST-06 ST-07 ST-08 ST-10 ST-11 ST-12 ST-14 ST-15
uv run python exemplar_candidates.py rapid_mobile
uv run python build_exemplars.py results/exemplar_selection.json
uv run python detect_major.py owlv2 G1 G2 S2 S5 S8
uv run python detect_major.py template G1 G2 S2 S5 S8
uv run python vlm_probe.py rapid_server G1 G2 S2 S5 S8
uv run python pipeline.py rapid_mobile single S2 G1 G2 S5 S8
uv run python stage3.py rapid_mobile G1 G2 S2 S5 S8
uv run python pipeline.py rapid_mobile parallelA S2 G1 S5 &  uv run python pipeline.py rapid_mobile parallelB S2 G1 S5
uv run python coords_roundtrip.py
uv run python review_package.py G1 G2 S2 S5 S8
uv run python evaluate.py rapid_server results/review_verdicts.json
```

The full PaddleOCR page run was stopped after S2 because of its time; its measurement is in `results/ocr_paddle_fullpage.json`.

## 5. Results

### 5.1 Environment (gate E) — `env_check_*.json`

PyTorch (RF-DETR and OWLv2 on MPS) and PaddlePaddle (PP-OCRv5 on CPU) ran in one Python 3.13 process in both import orders; the synthetic KKS tag was read. **Gate E: passed.**

### 5.2 dimtri009 RF-DETR (gate D1) — `rfdetr_*.json`, `tv1_evaluation.json`

| Configuration | Time per page | Peak memory | Valve/instrument mark recall (50%) | All marks, any detection (50%) |
|---|---|---|---|---|
| MPS, 1,280 px tiles | 0.4–1.9 s (A1: 1.7 s) | 2.0 GB | **59 / 122 = 0.484** | 142 / 240 = 0.592 |
| MPS, 640 px tiles | 1.4–5.4 s | 1.7 GB | 46 / 122 = 0.377 | 176 / 240 = 0.733 |
| CPU, 1,280 px tiles | 2.2–9.0 s | 2.8 GB | 48 / 70 = 0.686 (S2, G1, G2 only) | 91 / 163 = 0.558 |

Recall per drawing (MPS 1,280, 50%): G1 38/54, G2 9/13, S2 1/3, S5 3/14, S8 8/38. Sensitivity (MPS 1,280): 0.189 at 25%, 0.656 at 100%.

Precision in the review regions (215 boxes):

| Group | Correct | Real symbol, any type | Precision | Localisation precision |
|---|---|---|---|---|
| Valve + instrument types | 79 / 127 | 106 | **0.622** | 0.835 |
| Valve types | 76 / 115 | 97 | 0.661 | 0.843 |
| Instrument types | 3 / 12 | 9 | 0.250 | 0.750 |
| Other types (fittings, terminal box, rupture disk, sight glass) | 19 / 88 | 39 | 0.216 | 0.443 |
| Per drawing (all types) | G1 0.574, G2 0.80, **S2 0.00**, S5 0.381, S8 0.672 | | | |

Observations: on S2 (heavy-line ST style) none of 42 boxes was correct; most "Rupture_disk" and "Sight_glass" boxes are vertical pipe-line tag boxes or logic diamonds (0 of 46 correct). Pumps and motors are sometimes boxed as instruments or sight glasses; gate valves with a stem as check or control valves. *What-if (same data, not a gate):* without the Rupture_disk and Sight_glass classes, box precision would be 0.58 instead of 0.456.

**Gate D1: failed** (recall 0.484 < 0.50; precision 0.622 ≥ 0.60).

### 5.3 Major equipment (gates D2, D3) — `major_*.json`, `vlm_probe.json`

| Method | Boxes per page | Time per page | Peak memory | Major-mark recall | Precision (review) |
|---|---|---|---|---|---|
| OWLv2 run 1 (objectness query) | 16,048–24,466 | 3.0–7.3 s | 1.1 GB | 12 / 12 | not judgeable; upper bound ≈ 0.005 |
| OWLv2 run 2 (box-conditioned query) | 35,457–76,234 | 5.4–18.3 s | 1.2 GB | 12 / 12 | not judgeable; upper bound ≈ 0.003 |
| Template matching | 487–1,182 | 35–138 s | 1.6 GB | 12 / 12 (0.60); 4 / 12 at 0.70 | **0.021** (4 / 190 sampled) |
| VLM probe (22 tiles) | 4–76 per drawing | 3.3–11.2 s per tile (max 22.1 s) | 9.65 GB (Ollama) | 6 / 10 in probed tiles | **0.064** (5 / 78) |

OWLv2's image-guided scores saturate on these black-on-white drawings (score median 0.86–0.90, 99th percentile ≥ 0.999); the self-match of every exemplar is ≈ 1.0, so the Phase 3 threshold (0.60 × self-match) keeps tens of thousands of boxes. A threshold sweep up to 0.995 still left about 950 boxes per page. The precision upper bound assumes that every major symbol on a page (fewer than about 100) was found. Recall "12/12" is meaningless at these box counts. Template matching never matched a pump; most of its boxes are rectangles that fit any tag box or line corner. Only 12 marks could be typed as major equipment, so recall figures rest on a small sample.

**Gate D2: failed for all three methods. Gate D3: the VLM does not beat the detectors → ADR-018 confirmed with measured evidence.**

### 5.4 Text (gate D4) — `ocr_*.json`, `tv1_evaluation.json`

| Engine (PP-OCRv5) | s / tile | Text step per page | Peak memory | KKS-valid tokens per page | Full KKS inside mark |
|---|---|---|---|---|---|
| PaddleOCR 3.7 (PaddlePaddle CPU), server | 7.4–8.3 | **514.9 s** (S2; run stopped) | ≈ 10 GB (observed) | 8 (S2, before stacked-tag merge) | – |
| RapidOCR (ONNX Runtime), server | 1.5–2.6 (A1: 1.1) | 104–181 s (A3), **323 s (A1)** | 5.0 GB | 15–156 | 0.562 |
| RapidOCR (ONNX Runtime), mobile | 0.36–0.53 (A1: 0.17) | **25–37 s (A3), 50 s (A1)** | 2.6 GB | 13–129 | **0.567** |

Synthetic single-tile micro-benchmark: Paddle server 8.26 s, Paddle mobile 3.51 s, RapidOCR server 1.64 s, RapidOCR mobile 0.27 s.

Full KKS inside a mark, per drawing (mobile): G1 60/60, G2 13/14, S2 4/89, S5 13/26, S8 46/51 (within 50% / 100% expansion: 0.600 / 0.650 overall). No drawing has a usable text layer (0–27 words per page; G2's 27 words would wrongly pass the "≥ 20 words" rule, so the rule needs a better criterion).

**Gate D4: failed on coverage** (0.567 < 0.60); the time criterion passes with mobile models. The coverage gap is S2, where marks circle symbols, not tags.

### 5.5 Stage 3 line tracing (gate D5) — `stage3.json`

Of 70 accepted manual valves, Stage 3 decided 29 (Exclude R07: 21, Include R04: 8) and left 41 in Review; 0.3–3.3 s per page. Against the marks: 13 of 48 marked valves were Excluded (**0.271**). In the review regions 8 decisions could be rated: 1 correct, 7 wrong (2 unclear). Typical errors: "drain end" (R07) on valves that sit on continuous lines, "main path" (R04) on normally-closed drain branches, and one decision on a pipe tag misdetected as a valve. Some G1 marked valves are instrument-isolation valves that the rules Exclude (R06), so part of the 0.271 reflects annotation policy, not tracing alone.

**Gate D5: failed.**

### 5.6 End-to-end time and memory (gates T, M) — `pipeline_*.json`

One process, models loaded once (10.8 s, 1.1 GB after loading): render → RF-DETR → OWLv2 → RapidOCR mobile → Stage 3. KKS parsing, tag association and rule Stages 1–2 were not part of this timing run; they are pure-Python steps with a 0.5-minute budget (Phase 3), so the totals below cover the heavy steps of the pipeline, not every step.

| Drawing | Render | RF-DETR | OWLv2 | OCR | Stage 3 | Total |
|---|---|---|---|---|---|---|
| S2 (A3) | 0.2 s | 0.9 s | 5.9 s | 29.4 s | 0.5 s | **0.61 min** |
| G1 (A3) | 0.1 | 0.5 | 5.4 | 26.3 | 0.5 | **0.55 min** |
| G2 (A1) | 0.7 | 1.6 | 18.1 | 52.5 | 3.3 | **1.27 min** |
| S5 (A3) | 0.1 | 0.5 | 5.6 | 26.6 | 0.3 | **0.55 min** |
| S8 (A3) | 0.1 | 0.5 | 5.6 | 38.6 | 0.6 | **0.76 min** |

Peak memory of the process: **4.4 GB**. **Gate T: passed** (A3 ≤ 0.76 min < 3 min; A1 1.27 min < 7 min).

Two such processes in parallel on S2, G1, S5: 52–63 s per page instead of 33–37 s (**1.58–1.67 ×**), peak 2.9 GB each; combined throughput about 20% higher (*derived*). **Gate M: N = 1** (slowdown > 1.5 ×; memory would allow 5).

### 5.7 Coordinates (gate C, OQ16) — `oq16_coordinates*.json`

60 markers per page drawn at canonical pixel positions through the export conversion (pixel × 72 / DPI, then derotation), re-rendered and located with sub-pixel, colour-weighted centres: max error **0.085 px**, mean 0.045–0.048 px on all five pages (including G1, a real 90° page) and on S2 rotated to 90/180/270°. **Gate C: passed.** Run 1 reported up to 7.2 px; the cause was randomly placed markers that overlapped and merged (59 of 60 found on those pages). It is kept as `oq16_coordinates_run1_overlapping_markers.json`.

## 6. Limitations

- Five tuning drawings (two GT, three ST); the ST results come from one drawing style per sheet. Thresholds and the stacked-tag merge were set on these drawings, so the numbers are optimistic for unseen drawings.
- The reference marks cover only items the department selected; many marks circle symbols, others tags, so 99 of 240 marks could not be typed. Only 12 marks were major equipment.
- Precision and Stage 3 correctness were judged by the AI assistant (owner-permitted), not by an engineer; missed symbols were not counted, so recall comes only from the marks.
- OWLv2 was tested with two query methods and the specified threshold rule only; other score calibrations were not explored.
- The VLM probe covered 22 tiles; the VLM was not tested as a Stage 3 context method.
- Timing on one laptop with nothing else running, except the parallel-worker test.

## 7. Design implications and owner decisions (2026-10-27)

| Topic | Evidence | Proposed implication | Owner decision |
|---|---|---|---|
| ADR-016 dimtri009 | Best available detector; fast (≤ 2 s per page); valve precision 0.66, but D1 recall 0.484 and S2 style fails | Keep as the only automatic detector, still provisional; disable the Rupture_disk and Sight_glass classes (or send them straight to Review); rely on Manual Add and the approval check for missed items | Not decided; revisited after discussion with the course instructor |
| ADR-017 OWLv2 + exemplars | Scores saturate; precision ≈ 0; template matching 0.02 | Reject both; major equipment is added with Manual Add (Phase 3 fallback), recorded as a limitation; exemplar library kept for future work only | Not accepted; ADR-017 stays provisional with this failed result; revisited after discussion with the course instructor |
| ADR-018 VLM | Precision 0.064, 9.7 GB | Confirmed: not used as detector | Confirmed |
| ADR-019 OCR | PaddlePaddle 515 s per A3 page; RapidOCR mobile 25–52 s with equal KKS yield | Switch the OCR runtime to RapidOCR + PP-OCRv5 mobile (the ADR's named fallback); no text-layer step is needed for these drawings; manual KKS entry stays the fallback | **Accepted**: RapidOCR + PP-OCRv5 mobile |
| ADR-021 Stage 3 tracing | 27% of marked valves Excluded; 1 of 8 rated decisions correct | Not acceptable as an automatic decision-maker. Options: keep it off (context valves stay Review) or replace it (VLM/hybrid, new ADR, needs its own test) | Not decided; revisited after discussion with the course instructor |
| NFR-03 / OQ20 | A3 ≤ 0.76 min, A1 1.27 min | NFR-03 confirmed; A1 target 7 min confirmed with margin | **Accepted** |
| ADR-005 / OQ5 | 1.6 × slowdown with 2 workers | N = 1 worker | **Accepted** |
| ADR-010 / OQ16 | ≤ 0.085 px | Coordinate conversion confirmed | **Accepted** |

No further experiments were run before submission (owner's decision, 2026-10-27); the failed tests are documented as they are.
