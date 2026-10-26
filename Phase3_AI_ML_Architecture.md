# Phase 3 Specification — AI/ML Architecture

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 3 of 8 (New Architecture Checklist): AI/ML Architecture only
**Status:** Approved by project owner on 2026-10-26, including the instrument handling in Section 5.3 and the amendments in Section 13.
**Nature of this phase:** desk research and design only. No model was run. Every model choice is **provisional until Technical Validation 1 (Phase 4)**. Statements marked *estimate* are not measurements.
**Not decided here:** API endpoints and database schema (Phase 5); deployment, observability tooling and MLOps tools (Phase 6); evaluation metrics and study protocol (Phase 7); diagrams (Phase 8).

## Context

Phase 1 fixed what the AI must deliver (FR-04 to FR-08, FR-13, FR-25, NFR-03, NFR-06, NFR-07, NFR-12). Phase 2 placed the AI pipeline as component C5, running in-process inside the worker C4, with adapters that return fixed internal formats. Phase 3 selects the models and algorithms and defines the pipeline steps, input/output formats, thresholds, runtime, fallbacks, and the design of the three-approach comparison requested by the professor (feedback point 4). This covers rubric section D (15 pts): "model, version, runtime, resource needs, preprocessing, execution steps, output format, validation and fallback", and, for vision projects, "image preprocessing, thresholds, postprocessing and human correction".

Sources: `New Architecture Checklist.md`, `Architecture_Deliverable_Rubric.md`, `Phase1_Requirements_and_Scope.md`, `Phase2_Technology_and_Architecture.md`, `architecture_deliverable/Architecture_Report.md`, `project_proposal.md` (§5–6), `doctor_feedback.md`, `equipment_selection_criteria_updated.md` (§2), `Memory.md` (§9), `history.md`, web research checked on 2026-10-26 (Section 15), and a read-only metadata scan of the owner's original PDFs (Section 2.3).

---

## 1. Decision Summary

| # | Decision | Status |
|---|---|---|
| P3-D1 | **No fine-tuning.** Only pretrained models, used as published. VLMs are also used only as published. The Phase 1 constraint "fine-tuning only as justified fallback" is replaced (Section 13). | Selected (owner) |
| P3-D2 | Valve, fitting and instrument detector: `dimtri009/rfdetr-pid-detector` (RF-DETR Base, Apache-2.0), used as published | Provisional (Phase 4, TV1) |
| P3-D3 | Major-equipment detector: **OWLv2 one-shot image-guided detection** with a small versioned exemplar library. Template matching and VLM grounding are compared against it in TV1. Manual Add (FR-10) is the guaranteed fallback. | Provisional (Phase 4, TV1) |
| P3-D4 | Exemplar library: 3–5 crops per major-equipment class, cut from the PDF drawings by the owner, taken only from the 13 unmarked drawings | Selected (owner) |
| P3-D5 | A local VLM used alone to find equipment and decide Include/Exclude/Review is **rejected as the primary approach**. A small VLM probe in TV1 adds measured evidence. | Selected (owner); evidence added in Phase 4 |
| P3-D6 | Text: **PDF text layer first**, otherwise **PaddleOCR 3.7 with PP-OCRv5** on CPU. RapidOCR (same models through ONNX Runtime) is the fallback. | Selected (owner); runtime measured in Phase 4 |
| P3-D7 | Tag association: global one-to-one matching with a geometric cost, KKS pattern validation and an ambiguity rule | Selected (Phase 3 approval) |
| P3-D8 | Stage 3: **geometric line tracing** (skeleton graph of the drawing's lines). A local VLM or a hybrid is the alternative if Phase 4 results are not satisfactory. | Provisional (owner); validated in Phase 4 |
| P3-D9 | Canonical render resolution = **min(native scan DPI, 300 DPI)**, never upscaled. Closes OQ13. | Selected (owner) |
| P3-D10 | Data split: 13 unmarked pairs → exemplars and Phase 4 test drawings; 13 rule-development pairs → rule regression and threshold tuning; about 43 marked pairs → held-out evaluation only | Selected (owner) |
| P3-D11 | All AI models run in-process inside the worker (no model server); ADR-001 unchanged. Closes OQ14. | Selected (Phase 3 approval) |

---

## 2. Findings

### 2.1 Detector class coverage (checklist item 1)

The rule table (Phase 1 §5) needs these types: pump, tank/vessel/expansion tank, heater, heat exchanger/cooler, filter/strainer/purifier, field instrument, DCS/logic symbol, actuated valve, manual valve, check valve, relief/safety valve, pipe fittings (reducer, flange, blind, spectacle blind), off-page connector, motor/driver, terminal box.

| Candidate | Type | Major equipment (pump, tank, heater, heat exchanger) | Valves | Instruments | Fittings | License | Usable without training? |
|---|---|---|---|---|---|---|---|
| `dimtri009/rfdetr-pid-detector` (DocEng 2026) | RF-DETR Base, 32 classes | **None** | Gate, ball, globe, butterfly, plug, check, diaphragm, needle, control, rotary (open/closed variants) | Field, panel, aux panel | Paddle blind, spectacle blind, reducer, flange/nozzle | Apache-2.0 | Yes |
| `DanielCerda/pid_yolov8` | YOLOv8, 5 classes | Centrifugal pump only | 4 valve types | None | None | Not stated; Ultralytics AGPL-3.0 | Yes, very narrow (152 training images) |
| Roboflow RF-DETR Small P&ID model (blog, 2026) | RF-DETR Small, 11 classes | Heat exchanger only | 6 valve types | DCS, tag | None | Model Apache-2.0; weights download not confirmed | Unclear |
| `ch-hristov/p-id-symbols` | YOLOv5 | None (same 32 classes as `dimtri009`) | Yes | Yes | Yes | Not stated | Yes |
| Relationformer on P&IDs; DTRT (CVPR 2026) | Symbol + connection models | Coarse classes | – | – | – | – | **No released weights** |
| OWLv2 (`google/owlv2-base-patch16-ensemble`) | Open-vocabulary detector with image-guided (one-shot) queries | **Any class with an exemplar** | Any class with an exemplar | – | – | Apache-2.0 | Yes; no published P&ID evidence |
| Template matching (OpenCV) | Classical | Any class with an exemplar | – | – | – | Apache-2.0 | Yes; a 2026 paper reports F1 0.992 on real P&IDs using legend symbols |
| Local VLM grounding (Qwen3.5-9B, Qwen3-VL 4B/8B) | Vision-language model | Any class by prompt | – | – | – | Apache-2.0 | Yes; poor box accuracy on schematics |

**Conclusions:**
- No public pretrained P&ID detector covers both major equipment and valves/instruments. The professor's observation (feedback point 2) is confirmed.
- `dimtri009` covers the valve, instrument and fitting rows. Its reported mAP50 of 99.96% is self-reported, and its class list (including typos) matches the synthetic Dataset-P&ID. Its accuracy on real scans is therefore **unknown** and is the first question for TV1 (OQ17).
- It has no class for: pump, tank/vessel, heater, heat exchanger, filter, motor, relief/safety valve, solenoid or motor-operated valve, or off-page connector.
- With fine-tuning excluded (P3-D1), major equipment needs a training-free method that works from a few examples. OWLv2 one-shot is selected (P3-D3), template matching is the deterministic alternative, and VLM grounding is the third option. All three are compared in TV1.

### 2.2 Why a local VLM is not the primary approach (P3-D5)

The owner asked whether a local VLM (for example Qwen3.5-9B, a native vision-language model of about 9B parameters that runs on this Mac) could find the equipment and decide its status alone. The reasons for rejecting this as the primary approach:

1. **Box accuracy.** The review canvas, Manual Add, "Not equipment", box editing and the annotated PDF all need accurate boxes. In the OmniSch 2026 benchmark on schematics, every tested VLM had symbol box IoU below 0.3%.
2. **Completeness and auditability.** A page holds 50–300 symbols. A VLM listing items can silently skip or invent items, with no per-item score. A detector gives a box and a confidence for every item.
3. **Connectivity.** Qwen3-VL-8B scored about 0 on net detection (OmniSch), and leading multimodal models were "near chance" on connectivity checks (V2G, ICASSP 2026).
4. **Traceability.** FR-07 requires a rule ID and reason for every status. The proposal states that AI never creates rules. A VLM decision replaces the department's rules with a judgement nobody can inspect. The rubric also says "Do not add LLMs without justification".
5. **Runtime.** A1 pages are up to 18,727 × 9,356 px (Section 2.3). A VLM would need hundreds of crops per page, against a 3 min/page target. An M4 Max measurement in the literature shows about 22 s for a cold first query with an image.

A VLM keeps two roles: a measured **probe in TV1** (Section 11), and the **Stage 3 fallback** if geometric tracing fails (P3-D8).

### 2.3 The owner's drawings (read-only metadata scan, 2026-10-26)

Page sizes and embedded scan sizes were read from the PDF files of the original drawings (`GT/GT`, 44 files; `ST/ST`, 25 files). No drawing content was copied or modified.

| Group | Page size | Embedded scan | Native resolution |
|---|---|---|---|
| ST pages (all but one) | 1191 × 842 pt (A3 landscape) | 4,963 × 3,509 px | 300 DPI |
| One ST page (`40602`) | 2,384 × 3,370 pt (A1 portrait) | No embedded scan found by the scan | To be checked in Phase 4 |
| About 12 GT pages | A3 / A4 sizes and long A3-height strips | about 3,500 × 4,960 px and similar | 300 DPI |
| About 17 GT pages | 2,384 × 1,684 pt (A1) or 3,371 × 1,684 pt (extended A1) | 13,246 × 9,356 to 18,727 × 9,356 px (124–175 MP) | about 400 DPI (one at about 566) |
| About 6 GT pages | A1 at 200 DPI (3); small pages at 123–150 DPI (2); one 14,045 × 7,017 pt sheet at 96 DPI | – | 96–200 DPI |
| About 10 GT pages | Embedded image not identified by the scan (probably vector content or compressed object streams) | – | To be checked in Phase 4 |

Many files contain a font resource, so several pages probably have a text layer. Its quality is unknown (OQ22).

**Consequence:** the Phase 2 assumption that "most department drawings are A3 or smaller" is **not true for the GT drawings**. About half are A1 or larger. This affects render resolution, AI time per page and browser memory (amendment proposed in Section 13).

### 2.4 Data available and its use (P3-D10)

The owner has 44 GT and 25 ST original/annotated pairs, and no other company drawings.

| Set | Drawings | Use | Never used for |
|---|---|---|---|
| Unmarked pairs (annotated copy has no visible marks): 4 GT + 9 ST | 13 | Exemplar crops (P3-D4); Phase 4 test drawings | Evaluation (no reference labels) |
| Rule-development pairs: 3 GT (G1–G3) + 10 ST (S1–S10) | 13 | Rule regression tests; tuning of thresholds | Reported results |
| Remaining marked pairs: about 37 GT + 6 ST | ~43 | Held-out evaluation only (Phase 7) | Tuning, exemplars, thresholds |

**Limitation:** only about 6 ST drawings are in the held-out set, so ST results will have low statistical weight.

---

## 3. AI Pipeline (checklist item 2)

The pipeline is component C5. It runs in-process in the worker C4 for one drawing (one PDF page) per job.

```text
PDF page (original, never modified)
  │
  ├─ 1. Render (PyMuPDF): canonical grayscale PNG at min(native, 300) DPI
  │                        + low-resolution page (150 DPI) for major equipment
  │                        + overview for the UI
  ├─ 2. Preprocess: grayscale → 3-channel copies for the detectors;
  │                 binarised and cleaned copy for Stage 3 only
  ├─ 3. Detect
  │     ├─ 3a. RF-DETR (dimtri009) on overlapping tiles of the canonical image
  │     ├─ 3b. OWLv2 image-guided queries (exemplar library) on the low-resolution page
  │     └─ 3c. Merge: coordinates to canonical pixels, per-class NMS, cross-detector conflicts
  ├─ 4. Text: PDF text layer if usable, else PP-OCRv5 on tiles (0° and 90° passes)
  ├─ 5. KKS parsing and validation of text tokens
  ├─ 6. Tag association (global matching)
  ├─ 7. Confidence gate: low-confidence or unmapped items → Review
  ├─ 8. Stage 1: type rules (rule engine, C3)
  ├─ 9. Stage 2: type + nearby text rules (only items still Review)
  ├─ 10. Stage 3: geometric line tracing (only items still Review that need context)
  └─ 11. PipelineResult + versions → stored by C4 → drawing "In review"
```

### 3.1 Step details

| Step | What it does | Technology | Output |
|---|---|---|---|
| 1. Render | Reads the native resolution of the scanned image on the page and renders the canonical PNG at min(native, 300) DPI (P3-D9). Pages without a scan image are rendered at 300 DPI. Also renders a 150 DPI copy for major-equipment detection and the UI overview (Phase 2 ADR-010). | PyMuPDF 2.0 | Canonical PNG (grayscale), 150 DPI page, overview; render DPI recorded |
| 2. Preprocess | Detectors get the grayscale image copied to 3 channels (no other change). Stage 3 gets an Otsu-binarised copy with small specks removed. Page rotation is handled by PyMuPDF; deskewing is not planned unless Phase 4 shows skewed scans. | NumPy 2.5, OpenCV 5.0 (headless) | In-memory arrays |
| 3a. Valve/instrument detection | Runs RF-DETR on tiles of 1280 px with 20% overlap (as recommended on the model card). Each tile is resized internally to the model's input size. Tile results are merged with NMS. Tile size {640, 1280} is compared in TV1. | `rfdetr` 1.11, PyTorch 2.14 (Apple MPS, with automatic CPU fallback for unsupported operations), SAHI 0.12 or a small in-house tiler | Boxes, raw class, score |
| 3b. Major-equipment detection | For each exemplar crop, runs an OWLv2 image-guided query on 960 px tiles of the 150 DPI page (major equipment symbols are large, so a lower resolution is enough and much faster). Boxes are scaled to canonical pixels (× canonical DPI ÷ 150). | `transformers` 5.21, PyTorch 2.14 | Boxes, exemplar class, similarity score |
| 3c. Merge | Per-class NMS (IoU 0.5). Overlapping boxes from both detectors with different project types (IoU ≥ 0.5) become one item with a type conflict, which goes to Review (R23). | NumPy | Unified detection list |
| 4. Text | If the page has a usable text layer (at least 20 words inside the drawing area, rule tuned in Phase 4), words come from PyMuPDF `get_text("words")` and are converted to canonical pixels. Otherwise PP-OCRv5 (server models) runs on 1280 px tiles with 50% overlap, plus a second pass on the image rotated 90°. Duplicates from overlapping tiles are removed by IoU and containment, and split tags on one line are merged. | PyMuPDF 2.0; PaddleOCR 3.7 (PaddlePaddle 3.3, CPU) | Text tokens: text, polygon, score, source, rotation |
| 5. KKS parsing | Each token is checked against the KKS structure (total plant G, system F0/F/FN, equipment unit A/AN, component B/BN). Common OCR confusions are corrected by character position (O↔0, I↔1, S↔5, B↔8). The KKS never decides type or scope on its own (proposal). A KKS whose equipment-unit code contradicts the detected type (for example AP = pump on a box detected as a valve) sends the item to Review (R23). The exact pattern is set from the company's tags in the 13 rule-development pairs. | Python `re` | Parsed KKS or "not a KKS" |
| 6. Tag association | One-to-one Hungarian matching between items and text tokens. Cost: distance between the token and box edges, normalised by symbol size; bonus for text inside an instrument bubble; alignment; valid KKS or instrument-code pattern. Maximum distance is 3 × symbol diagonal. If the second-best candidate's cost is within 15% of the best, the link is ambiguous and no automatic KKS is filled in. | SciPy 1.18 (`linear_sum_assignment`) | Links with cost and ambiguity flag |
| 7. Confidence gate | Score below the keep threshold → discarded. Score in the Review band, or a raw class with no project mapping → item created with status Review and reason "low confidence" or "type not supported" (R22). | – | Items ready for the stages |
| 8–10. Stages | Section 6. | Rule engine (C3, Phase 2 ADR-011); Stage 3 uses OpenCV, scikit-image 0.26, skan 0.13 | StageDecision per item |
| 11. Result | PipelineResult with all items, decisions and versions (Section 4.3). Intermediate results (detections, text tokens, links, Stage 3 evidence) are cached per drawing so the evaluation harness (C9) can rerun the stage configurations on identical inputs (Section 7). | Pydantic 2.14 | JSON written by C4 to the database and file store (schema in Phase 5) |

### 3.2 Time budget inside the 10-minute job limit

Phase 2 set a 10-minute limit per drawing (ADR-004). Each step gets a budget so that a slow step degrades to Review instead of failing the job:

| Step | Budget (provisional) | If exceeded |
|---|---|---|
| Render + preprocess | 1 min | Drawing Failed ("rendering failed") |
| Detection (3a–3c) | 3 min | Drawing Failed ("detection timed out"); user retries or reviews manually |
| Text + KKS + association | 3 min | Text steps stopped; Stage 2 skipped; affected items stay Review ("text not available") |
| Stages 1–2 | 0.5 min | Not expected (pure Python); treated as an error |
| Stage 3 | 2 min | Stage 3 stopped; remaining items stay Review ("context not available") |

The budgets total 9.5 minutes. The NFR-03 target of at most 3 minutes per page remains the goal and is measured in Phase 4. Section 9 explains why A1 pages may need their own target.

---

## 4. Selected Models and Algorithms (checklist item 4)

### 4.1 Model and library table

Versions follow the Phase 2 policy (P2-D20): major.minor here, exact versions pinned in `uv.lock` and recorded in the Phase 4 evidence. All were checked on PyPI or Hugging Face on 2026-10-26. All have macOS arm64 builds for Python 3.13.

| Role | Selected | Version / revision | License | Runtime | Input | Output |
|---|---|---|---|---|---|---|
| Valve, fitting and instrument detector | `dimtri009/rfdetr-pid-detector` (RF-DETR Base, EMA checkpoint `checkpoint_best_total.pth`, 128 MB) | Hugging Face revision `bc41b7c` (2026-10-01); `rfdetr` 1.11 | Apache-2.0 | PyTorch 2.14, Apple MPS with CPU fallback | 3-channel tile of the canonical image | Boxes (tile pixels), class ID 0–32, score 0–1 |
| Major-equipment detector | OWLv2 `google/owlv2-base-patch16-ensemble`, image-guided detection | Hugging Face revision pinned at implementation; `transformers` 5.21 | Apache-2.0 | PyTorch 2.14, MPS | 960 × 960 tile of the 150 DPI page + exemplar crop | Boxes, similarity score per query |
| Exemplar library | 3–5 crops per major-equipment class (Section 5.2) | `exemplars_v1` (manifest hash) | Company data (confidential) | – | – | – |
| Tiling | SAHI or in-house tiler (chosen at implementation) | SAHI 0.12 | MIT | Python | Image, detector | Merged detections |
| Text layer | PyMuPDF `get_text("words")` | PyMuPDF 2.0 | AGPL-3.0 or commercial (already selected in Phase 2) | Python | PDF page | Words with boxes in PDF points |
| OCR | PaddleOCR PP-OCRv5 server detection + server recognition, text-line orientation (0°/180°) on | PaddleOCR 3.7, PaddlePaddle 3.3 | Apache-2.0 | CPU only on macOS | Tiles (0° and 90°) | Polygons, text, recognition score |
| OCR fallback | RapidOCR with the same PP-OCRv5 models in ONNX format | RapidOCR 3.10, ONNX Runtime 1.31 | Apache-2.0 / MIT | CPU | As above | As above |
| Image operations | OpenCV (headless) | 5.0 | Apache-2.0 | CPU | Arrays | Arrays |
| Skeleton and graph | scikit-image, skan | 0.26, 0.13 | BSD-3 | CPU | Binary image | Skeleton graph (nodes, branches, endpoints) |
| Matching | SciPy | 1.18 | BSD-3 | CPU | Cost matrix | Assignment |
| Schemas | Pydantic | 2.14 (Phase 2) | MIT | – | – | Typed results |

**Phase 4 only (not in the production pipeline):** VLM probe with Qwen3.5-9B (or Qwen3-VL 8B/4B, depending on availability) through Ollama or MLX-VLM 0.7, Apache-2.0 models. Template matching uses OpenCV `matchTemplate`.

**Model files.** Weights are downloaded once to a local model directory and loaded offline (`HF_HUB_OFFLINE=1`). Nothing is fetched while drawings are processed (NFR-07). Each model is identified by its repository ID, revision and file SHA-256.

### 4.2 Thresholds (provisional starting values)

Thresholds are tuned only on the 13 rule-development pairs (P3-D10), never on the held-out set. Each value is part of the versioned configuration (C8).

| Threshold | Starting value | Meaning |
|---|---|---|
| Detector keep threshold | 0.30 | Below: detection discarded |
| Detector accept threshold | 0.60 | 0.30–0.60: item created as Review ("low confidence"); ≥ 0.60: passed to the rules |
| OWLv2 similarity threshold | Set per class from the exemplar library (starting at 0.60 of the best self-match, Phase 4) | Below: discarded |
| NMS IoU | 0.5 | Same-class duplicates removed |
| Cross-detector conflict IoU | 0.5 | Different types overlapping → one item, Review (R23) |
| OCR recognition score for rules | 0.80 | Below: token not used by Stage 2 |
| OCR candidate score | 0.50 | 0.50–0.80: stored as a candidate only, shown to the user |
| Usable text layer | ≥ 20 words in the drawing area | Otherwise OCR runs |
| Association maximum distance | 3 × symbol diagonal | Beyond: no link |
| Association ambiguity margin | 15% | Second-best within margin → no automatic KKS |
| Stage 3 snap distance | 0.5 × symbol diagonal | Valve not connected to any line → Review |

### 4.3 Internal output formats (adapter contracts)

All adapters return Pydantic models. All coordinates are canonical-image pixels `[x0, y0, x1, y1]` (Phase 2 B.6). Database tables are defined in Phase 5.

| Model | Fields |
|---|---|
| `Detection` | `det_id`, `source` (`rfdetr` / `owlv2`), `raw_class`, `project_type`, `bbox_px`, `score`, `tile_id`, `conflict` (bool) |
| `TextToken` | `token_id`, `text`, `polygon_px`, `bbox_px`, `score`, `source` (`pdf_text` / `ocr`), `rotation` (0 / 90 / 180 / 270), `kks` (parsed fields or null) |
| `TagLink` | `item_id`, `token_id`, `cost`, `ambiguous` (bool), `kind` (`kks` / `instrument_code`) |
| `ContextEvidence` | `item_id`, `snapped` (bool), `branches`: list of {`end_type` (`instrument`, `dashed_line`, `open_end`, `vent_drain`, `equipment`, `main_line`, `unknown`), `length_px`, `end_item_id`} |
| `StageDecision` | `item_id`, `status` (Include / Exclude / Review), `stage` (1 / 2 / 3), `rule_ids`, `reason`, `missing_evidence` |
| `PipelineResult` | `drawing_id`, `render_dpi`, `items` (detection + decision + links + evidence), `timings` per step, `skipped_steps` with reasons, `versions` {detector, owlv2, exemplar library, OCR, rule set, configuration, pipeline code} with SHA-256 hashes (FR-25, NFR-10) |

Example (one item):

```json
{
  "item_id": "a3f1…",
  "detection": {"source": "rfdetr", "raw_class": "Gate_Valve", "project_type": "manual_valve",
                "bbox_px": [2210, 1408, 2268, 1450], "score": 0.82},
  "tag": {"text": "10LAB20AA101", "source": "ocr", "score": 0.91, "ambiguous": false},
  "decision": {"status": "Exclude", "stage": 3, "rule_ids": ["R06"],
               "reason": "Both branches end at an instrument bubble",
               "missing_evidence": []},
  "evidence": {"branches": [{"end_type": "instrument", "length_px": 140},
                            {"end_type": "instrument", "length_px": 95}]}
}
```

---

## 5. Class Mapping and Exemplar Library

### 5.1 Detector class → project type → rule

| Detector class(es) | Project type | Rule row (Phase 1 §5) |
|---|---|---|
| Gate, Ball, Globe (NO/NC), Butterfly, Plug, Diaphragm, Needle, Half_Filled_Gate, Rotary (`dimtri009`) | Manual valve | R04/R06/R07/R09: Stage 1 Review → Stage 3 |
| Control_Valve | Actuated valve | R05: Stage 1 Include |
| Check_valve | Check valve | R27: Review (Engineer) |
| Paddle_blind, Spectacle_blind (open/closed), Reducer, Flange_or_Nozzle | Pipe fitting | R12: Stage 1 Exclude (record kept) |
| Instrument_Field | Field instrument | R03 (see Section 5.3) |
| Instrument_Panel, Instrument_Aux_Panel | Panel / control-room instrument | R01 candidate (see Section 5.3) |
| Box | Terminal box | R25: Review (Engineer) |
| Rupture_disk | Relief/safety device | R11: Review (Engineer) |
| Sight_glass | Not in the rule table | R22: Review |
| Pipe_Insulation_or_Tracing, Flow_Arrow, Not_used | Not equipment | No item created |
| OWLv2 exemplar classes: pump, tank/vessel/expansion tank, heater, heat exchanger/cooler | Major equipment | R02: Stage 1 Include |
| OWLv2 exemplar class: filter/strainer/purifier | Filter | R26: Stage 1 Review → Stage 2 |
| OWLv2 exemplar class: motor/driver | Motor | R28: Review (Engineer) |

**Types without a detector:** relief/safety valve (other than rupture disk), solenoid and motor-operated valves (an actuator symbol may be detected as Control_Valve or a manual valve), off-page connectors, notes, legends and title blocks. Off-page connectors, notes, legends and title blocks need no record (R16/R17). Missing equipment of the other types is added by the user with Manual Add, and the approval step asks the user to confirm that they checked for missed equipment.

### 5.2 Exemplar library

- **Content:** 3–5 crops per class for pump, tank/vessel/expansion tank, heater, heat exchanger/cooler, filter/strainer/purifier and motor (about 20–35 crops in total), plus valve-type crops if TV1 shows that `dimtri009` is weak (Section 11).
- **Source:** the owner cuts the crops from the PDF drawings (not photographs), only from the 13 unmarked drawings, choosing different drawing styles (GT/ST, A3/A1) and orientations.
- **How it is used:** at run time only, as OWLv2 image queries. The model is not retrained.
- **Storage:** crops of company drawings are confidential, so they stay in the local data directory, outside Git. A manifest in Git lists each crop's class, source drawing ID, page, box, DPI and SHA-256. The library version (for example `exemplars_v1`) is the hash of the manifest and is stored with every result (FR-25). Any change creates a new version and is evaluated like a model change (Phase 6–7).

### 5.3 Instrument rows (confirmed by the owner)

Phase 1 §5 says a field instrument is "Include if clearly field instrument" at Stage 1, and at Stage 2 controller, alarm and switch codes (PIC, FIC, PA, HOS, ZSC, GS, …) → Review (R24). Because later stages never overturn an earlier decision (FR-06), an `Instrument_Field` symbol included at Stage 1 can never be moved to Review by its PIC or FIC code at Stage 2.

**Resolution (approved by the owner, 2026-10-26):**
- The instrument symbol alone is not "clearly a field instrument", so every detected `Instrument_Field` symbol stays Review at Stage 1.
- Stage 2 reads the code inside the bubble: field codes (PT, LT, TT, FT, PI, TI, LI, FE, …) → Include (R03); controller, alarm and switch codes → Review (R24).
- `Instrument_Panel` and `Instrument_Aux_Panel` also stay Review at Stage 1. They become Exclude (R01) only if the symbol is confirmed as a DCS, logic or signal symbol. The detector class alone does not confirm this.

Consequence: the type-only approach (A1) leaves all instruments in Review. This is consistent with the rule table and gives a fair comparison.

---

## 6. Progressive Stages and Context Handling (checklist item 3)

The stages follow FR-06: only items still Review move to the next stage; a later stage never overturns an earlier Include or Exclude; unresolved items stay Review. Stages 1 and 2 live in the shared rule engine (C3, ADR-011). Stage 3 is part of C5 and returns evidence that the rule engine turns into a decision, so all rule IDs are applied in one place.

| Stage | Evidence used | Rules decided |
|---|---|---|
| 1. Type | Project type, detection score | R02 Include; R05 Include; R12 Exclude; R16/R17 no record; R01 only for confirmed DCS symbols; everything else Review |
| 2. Type + nearby text | Linked text tokens (score ≥ 0.80): instrument codes, "NOT INSTALLED" / "OPTIONAL", filter function text, KKS consistency | R03 Include (field codes); R24 Review; R20/R31 "not installed" → Exclude; R26 Include if the text confirms an operating unit; R23 Review on KKS–type conflict |
| 3. Context | `ContextEvidence` from line tracing | R04 Include (main process path); R06 Exclude (instrument-only branch); R07 Exclude (minor drain/vent end); R08/R10 Include only if the operating role is established; otherwise Review |
| Engineer | – | R11, R25, R27, R28, R29, R30, R23 conflicts: always Review |

**Which cases need context:** manual valves of unknown function (R04/R06/R07/R09) and operating drains, bypasses and recirculations (R08/R10). The type-only and text rules cannot decide these (Phase 1 §5: "text alone not enough").

### 6.1 Stage 3 method: geometric line tracing (provisional, P3-D8)

1. **Line image.** Take the binarised page and remove (mask out) every detected symbol box and text box, so that only lines remain.
2. **Skeleton graph.** Thin the lines to one pixel (scikit-image `skeletonize`) and build a graph of junctions, endpoints and branches (skan). Branches shorter than a few pixels (noise) are removed.
3. **Line style.** Along each branch, measure stroke continuity and width (distance transform). Regular gaps → dashed (signal) line; thicker strokes → candidate main process line. Thresholds are set on the rule-development pairs.
4. **Snap.** Connect each Review valve to the skeleton endpoints at its box edges (snap distance 0.5 × symbol diagonal). Not connected → Review ("not connected to a traced line").
5. **Trace.** From each side of the valve, follow the branch outward. Symbol boxes act as pass-through nodes, so the trace can continue through other valves or fittings. Stop at the first: instrument bubble, other equipment, open line end, vent/drain symbol, junction with a main process line, or a maximum length.
6. **Classify** (decision made by the rule engine):
   - Both sides lead only to instrument bubbles or dashed lines → **Exclude (R06)**.
   - One side reaches an open end, vent or drain within a short distance while the other joins a line → **Exclude (R07)**.
   - The valve sits on a continuous line between equipment or main process lines → **Include (R04)**.
   - Drain, bypass or recirculation with an established role (R08/R10) → **Include** only when the trace shows the operating connection; otherwise Review.
   - Anything else, or contradictory evidence → **Review**.

**Why this method:** it is deterministic, explainable (the evidence can be shown with the item), cannot invent equipment or tags, runs in-process, and needs no training. The published classical pipelines report about 88–96% line recall/precision on P&IDs, but only 65% on noisy scans. That is why it is provisional and why its reliability is tested on the owner's drawings in Phase 4 (OQ21).

**Alternatives if Phase 4 is not satisfactory:** (a) a local VLM (Qwen3.5-9B / Qwen3-VL) shown a crop around the valve, answering only from a fixed set {main path, instrument branch, drain/vent end, Review}, with Review as the default; (b) a hybrid, where the VLM's answer is accepted only when it agrees with the geometric evidence. Either would need a new ADR because the VLM runs as a separate local model service (Ollama), which the owner has said is acceptable if justified.

### 6.2 Untrusted text and AI output

- Text read from a drawing is data only. It is matched against fixed patterns (instrument codes, KKS, "not installed") and never interpreted as instructions.
- No pipeline step can create rules. The rule set is versioned code (ADR-011).
- Every AI output is validated by its Pydantic schema. An invalid output is treated as a failure of that step (Section 8).
- If a VLM is ever added (Stage 3 alternative), it may only choose from a fixed answer set about an existing item ID, at temperature 0, with schema-constrained output, and may never create items or tags.

---

## 7. Three-Approach Comparison Design (checklist item 3)

The professor asked for a comparison of deterministic type rules, rules plus nearby text, and a context-aware method. The pipeline supports this with stage on/off flags in the configuration (C8). The evaluation harness (C9) runs every configuration on the **same cached detections, text and links** for the same held-out drawings, so differences come only from the selection method.

| Configuration | Stages | What it shows |
|---|---|---|
| A1 Type-only | 1 | Baseline: what equipment type alone can decide |
| A2 Rules + nearby text | 1 + 2 | Added value of text and OCR |
| A3 Context-aware | 1 + 3 | Added value of context, without text |
| P Final progressive system | 1 + 2 + 3 | The system as deployed |

Each configuration produces the same per-item record (status, stage, rule IDs), so the Phase 7 metrics (correctly assisted cases, false Include, false Exclude, Review rate, false Excludes by rule, type and stage) can be computed identically for all four. Metric definitions, the reference-label matching and the study protocol are defined in Phase 7.

---

## 8. Fallback Behaviour (checklist item 5, NFR-06, FR-08)

| Situation | Detection | Behaviour | Human correction |
|---|---|---|---|
| Model file missing or fails to load | Worker start check | The worker refuses to start; the operator sees the error. No job runs with a missing model. | – |
| Exception during rendering or detection | Exception in step 1–3 | Drawing Failed with a message | Retry, or review manually with Manual Add (FR-21) |
| Detection over its time budget | Step timer | Drawing Failed ("detection timed out") | As above |
| Equipment missed | Not detectable automatically | – | Manual Add (FR-10); approval asks "I checked the drawing for missed equipment" |
| False detection | – | – | "Not equipment" (FR-12) |
| Wrong type | – | – | Type correction; rules re-suggest a status (FR-13) |
| Low detection score (0.30–0.60) | Score threshold | Review, reason "low confidence" | User decides |
| Raw class not mapped | Mapping table | Review (R22), reason "type not supported" | User sets the type |
| Two detectors disagree on type | Conflict check | Review (R23) | User sets the type |
| OCR fails, crashes or exceeds its budget | Exception or timer | Stage 2 skipped; items stay Review with reason "text not available"; job completes | Manual KKS entry (FR-14) |
| Text layer present but unusable | Word-count rule | OCR runs instead | – |
| Vertical or rotated text | – | Second OCR pass on the image rotated 90° | Manual KKS entry |
| OCR score low or KKS pattern fails | Thresholds, KKS parser | Stored as a candidate only; no automatic KKS | User confirms or corrects |
| Ambiguous tag link | Ambiguity margin | No automatic KKS; candidates kept | User chooses or types the KKS |
| KKS contradicts the detected type | KKS parser | Review (R23) | User decides |
| Stage 3 fails, crashes or exceeds its budget | Exception or timer | Items stay Review with reason "context not available"; job completes (FR-08) | User decides |
| Valve not connected to a traced line | Snap step | Review | User decides |
| Invalid output from any step | Pydantic validation | Treated as a failure of that step (rows above) | – |
| Very large page (A1 and above) | Page size | Tiled processing; tiled display if the browser test fails (OQ12) | – |

Every failure or skip is recorded in `PipelineResult.skipped_steps` and in the job log (logging tooling in Phase 6).

---

## 9. Runtime and Resources (estimates, measured in Phase 4)

| Item | Estimate | Basis |
|---|---|---|
| RF-DETR Base in memory | About 1 GB | 128 MB checkpoint, 29M-parameter model, plus activations |
| OWLv2 Base in memory | About 1 GB | Base-size ViT model |
| PaddleOCR server models in memory | About 1–2 GB | 84 MB detection and 81 MB recognition models plus framework |
| Page images | Up to about 0.3 GB | A1 at 300 DPI ≈ 70 MP grayscale, plus 3-channel tile copies |
| **Peak memory per worker** | **About 3–6 GB** | Sum above; well within the 24 GB limit (NFR-12), so N = 2–3 workers may be possible (OQ5) |
| A3 page at 300 DPI (≈ 17 MP) | About 1 minute or less | About 12–20 detector tiles, about 40 OCR tiles (both orientations) |
| A1 page at 300 DPI (≈ 70 MP) | About 2–4 minutes | About 70 detector tiles; about 150 OCR tiles (both orientations) at about 0.4–1 s each on CPU |

**Consequences:**
- The 3 min/page target (NFR-03) is plausible for A3 pages but uncertain for A1 pages. Phase 4 measures both. If A1 pages exceed the target, the options are fewer OCR tiles (less overlap, mobile OCR models) or a separate target per page size (OQ20).
- PyTorch and PaddlePaddle may load conflicting OpenMP libraries in one macOS process (OQ19). If they do, RapidOCR (ONNX Runtime) replaces PaddlePaddle with the same models.
- RF-DETR on MPS falls back to CPU for some operations; the effect on time is measured in Phase 4.
- No model server is needed. The Phase 2 ADR-001 (modular monolith) and ADR-005 (models loaded once per worker) remain valid.

---

## 10. Validation of AI Behaviour (summary)

- **Before release (Phase 6–7):** unit tests for the class-mapping table, KKS parser, association, stage logic and Stage 3 classification; rule regression tests on the 13 rule-development pairs; evaluation on the held-out set for every change of model, exemplar library, threshold or rule set.
- **During use:** per-job timings, skipped steps, Review rate and the live correction counters (FR-24). Tools and alert thresholds are defined in Phase 6.
- **Human correction:** every AI output can be corrected by the user (FR-09 to FR-14); the original AI values are kept separately for evaluation.

---

## 11. Preparation for Phase 4 (Technical Validation 1)

**Question:** can the selected pretrained models find the required equipment types on the company's real scans, within the time and memory targets?

| Part | What is tested | Measured |
|---|---|---|
| Drawings | 3–5 of the 13 unmarked drawings: at least one ST A3, one GT A3 and one GT A1 at 400 DPI | – |
| 1. `dimtri009` | Valves, fittings and instruments | Classes found; owner's hit/miss count per class on selected regions; time per page; peak memory; MPS vs CPU fallback; tile size 640 vs 1280 |
| 2. Major equipment: OWLv2 one-shot | Pumps, tanks/vessels, heaters, heat exchangers, filters, motors with the exemplar library | Hits and misses against the owner's count; false matches (for example pump vs instrument bubble); time; memory |
| 3. Major equipment: template matching | Same exemplars, OpenCV multi-scale and 4 rotations | Same measures |
| 4. VLM probe | Qwen3.5-9B (or Qwen3-VL 8B/4B) through Ollama or MLX-VLM on tiles: asked to list major equipment with boxes as JSON | Box accuracy, missed and invented items, time per tile, memory |
| 5. OCR | Text layer use where present; PP-OCRv5 on the same pages | Time per page; readable KKS tags in selected regions; vertical-text pass |
| 6. Stage 3 | Line tracing on a sample of manual valves | Owner's judgement of each traced result (correct / wrong / Review) |
| 7. Environment | Install in one Python 3.13 environment | OpenMP conflict (OQ19); exact versions recorded |

**Decision gates (applied after Phase 4):**
- `dimtri009` misses most visible valves or instruments → use OWLv2 exemplars for those classes too, or the VLM if the probe shows it is better.
- OWLv2 is clearly weaker than template matching or the VLM → switch the major-equipment detector to the better method (new or revised ADR). If all are weak → major equipment is added with Manual Add, recorded as a limitation.
- Stage 3 tracing is unreliable on the samples → VLM or hybrid alternative (Section 6.1).
- A page exceeds the time budget → reduce tiling and overlap, use mobile OCR models, or set a per-size target.

Technical Validation 2 (FastAPI → database → background job) is unchanged from Phase 2.

---

## 12. Architecture Decision Records

Format (MADR-lite, as in Phase 2): Status · Context · Decision · Alternatives · Trade-offs / Consequences · Validation. All records below: accepted 2026-10-26 with Phase 3 approval. Records marked provisional are confirmed or revised after Phase 4.

### ADR-015 — Pretrained Models Only, No Fine-Tuning

- **Status:** Accepted (owner's decision).
- **Context:** The owner has only the 69 paired drawings, which are needed for exemplars, rule development and evaluation. Labelling drawings for training is not possible within the project.
- **Decision:** No model is trained or fine-tuned. All models are used as published, with configuration (thresholds, tiling) and exemplar crops only.
- **Alternatives:** Limited fine-tuning on 10–15 labelled drawings plus public datasets (better coverage, but needs labelled data not available); fine-tuning only on public datasets (mostly synthetic, licence and domain gaps).
- **Trade-offs / Consequences:** No training pipeline or training data to version. Detection quality is limited to what pretrained models can do on these drawings; gaps are covered by Manual Add and Review. Replaces the Phase 1 constraint "fine-tuning only as justified fallback".
- **Validation:** TV1 shows the resulting coverage.

### ADR-016 — `dimtri009` RF-DETR for Valves, Fittings and Instruments

- **Status:** Accepted; provisional until TV1.
- **Context:** The valve, fitting and instrument rows are the most frequent items on the drawings. Only one public pretrained detector covers them broadly.
- **Decision:** `dimtri009/rfdetr-pid-detector` (RF-DETR Base, revision `bc41b7c`, `rfdetr` 1.11, PyTorch 2.14 on MPS), tiled at 1280 px with 20% overlap, thresholds 0.30 / 0.60.
- **Alternatives:** `ch-hristov/p-id-symbols` YOLOv5 (same classes, older, no licence stated); `DanielCerda/pid_yolov8` (5 classes); OWLv2 exemplars for valves too (no trained valve knowledge); a VLM (poor boxes).
- **Trade-offs / Consequences:** Apache-2.0 and a maintained framework. Probably trained on synthetic drawings, so real-scan accuracy is unknown (OQ17). Some operations fall back to CPU on MPS. Licence note: Ultralytics-based alternatives are AGPL-3.0; PyMuPDF (Phase 2) is already AGPL-3.0 or commercial, which matters only for a future company deployment (Section 14).
- **Validation:** TV1 parts 1 and 7.

### ADR-017 — OWLv2 One-Shot Detection with an Exemplar Library for Major Equipment

- **Status:** Accepted; provisional until TV1 (owner's decision).
- **Context:** No pretrained detector covers pumps, tanks/vessels, heaters, heat exchangers, filters or motors, and fine-tuning is excluded (ADR-015). These are the main Include items (R02).
- **Decision:** OWLv2 (`google/owlv2-base-patch16-ensemble`, `transformers` 5.21) image-guided detection on the 150 DPI page, using a versioned library of 3–5 owner-made crops per class from the 13 unmarked drawings.
- **Alternatives:** Template matching (deterministic, no model; sensitive to scale, rotation and noise; pump circles may match instrument bubbles); VLM grounding (Qwen3.5-9B / Qwen3-VL; weak boxes, slow, needs a model server); text-prompted open-vocabulary detectors (Grounding DINO, "pump"; P&ID symbols do not look like the photos these models learned from); Manual Add only (simplest; no automatic help for the main Include items).
- **Trade-offs / Consequences:** Uses examples from the company's own drawing style without training; same PyTorch runtime as ADR-016. No published evidence on P&IDs, so TV1 compares it with template matching and the VLM probe. The exemplar crops are confidential and stay outside Git; their manifest hash is versioned (FR-25).
- **Validation:** TV1 parts 2–4.

### ADR-018 — A Local VLM Is Not the Primary Detector or Decision-Maker

- **Status:** Accepted (owner's decision); evidence added by the TV1 VLM probe.
- **Context:** The owner considered a local VLM (for example Qwen3.5-9B) to find equipment and decide Include/Exclude/Review directly.
- **Decision:** Not used as the primary approach. The VLM is used only in the TV1 probe and as the Stage 3 alternative (ADR-021).
- **Alternatives:** VLM-only pipeline; VLM as a second opinion on every item.
- **Trade-offs / Consequences:** Keeps boxes accurate, every item scored, and every status traceable to a rule ID (FR-07). Avoids a model server and hundreds of VLM calls per page. Loses the VLM's flexibility for unusual symbols; those go to Review or Manual Add. Reasons and sources in Section 2.2.
- **Validation:** TV1 part 4.

### ADR-019 — PDF Text Layer First, PaddleOCR PP-OCRv5 Otherwise

- **Status:** Accepted (owner's decision).
- **Context:** KKS tags and instrument codes are small, sometimes vertical, and needed for FR-05 and Stage 2. Several PDFs probably contain a text layer.
- **Decision:** Use PyMuPDF words when the page has a usable text layer; otherwise PaddleOCR 3.7 PP-OCRv5 server models on CPU, 1280 px tiles with 50% overlap, 0° and 90° passes, de-duplication and merging of split tags. RapidOCR with ONNX Runtime is the fallback.
- **Alternatives:** Apple Vision through `ocrmac` (fast, macOS only, weak on vertical text, Python 3.13 untested); docTR; EasyOCR (inactive); Tesseract; Surya (weights licence restricts commercial use); VLM-based OCR (large, no reliable boxes).
- **Trade-offs / Consequences:** The proposal's candidate, Apache-2.0, Python 3.13 builds for Apple silicon. CPU only, so OCR may dominate time on A1 pages. Possible OpenMP conflict with PyTorch in one process (OQ19).
- **Validation:** TV1 parts 5 and 7.

### ADR-020 — Global Tag Association with KKS Validation

- **Status:** Accepted.
- **Context:** A wrong tag link gives an item the wrong identity, which matters to the VR team (professor's point 7). Crowded regions are the known failure case.
- **Decision:** One-to-one Hungarian matching with a geometric cost (distance, text inside bubble, alignment, pattern validity), maximum distance 3 × symbol diagonal, and a 15% ambiguity margin; KKS pattern validation with position-based character correction. Ambiguous or invalid → no automatic KKS.
- **Alternatives:** Nearest text to each symbol (simple, gives one text to several symbols); leader-line tracing (more accurate where leaders exist, more work); VLM association (unreliable).
- **Trade-offs / Consequences:** Simple, deterministic and explainable; prefers leaving the KKS empty over filling a wrong one. Users fill the rest manually (FR-14).
- **Validation:** Association accuracy on the held-out set (Phase 7).

### ADR-021 — Stage 3 by Geometric Line Tracing

- **Status:** Accepted; provisional until Phase 4 (owner's decision).
- **Context:** Manual valves of unknown function need process context (professor's point 4). Small VLMs perform near chance on connectivity, and learned topology models have no released weights.
- **Decision:** Skeleton-graph line tracing (OpenCV 5.0, scikit-image 0.26, skan 0.13) as described in Section 6.1, in-process in the worker.
- **Alternatives:** Local VLM on a crop with a fixed answer set (needs a model server, new ADR); hybrid geometry + VLM agreement; Relationformer/DTRT (no weights); nearest-neighbour heuristics without tracing (too weak to separate instrument branches from main lines).
- **Trade-offs / Consequences:** Deterministic and explainable, cannot hallucinate, no new service. Scan noise, crossing lines and text on lines can break traces; such cases stay Review. Requires adding OpenCV, scikit-image and skan to the AI dependency group (amends ADR-010).
- **Validation:** TV1 part 6; three-approach comparison (Phase 7).

### ADR-022 — Render Resolution min(native, 300 DPI) and Tiled Inference

- **Status:** Accepted (owner's decision). Closes OQ13.
- **Context:** Native scans are 300 DPI (A3) or 400 DPI (many A1 GT pages, up to 175 MP). Rendering above the native resolution adds size, not detail.
- **Decision:** Canonical image at min(native DPI, 300). Valve/instrument detection and OCR on overlapping tiles of the canonical image; major equipment on a 150 DPI copy.
- **Alternatives:** Fixed 200 DPI (faster; small KKS text drops to about 24 px, risking OCR); native resolution (A1 pages stay at 124–175 MP: slow AI and heavy browser memory).
- **Trade-offs / Consequences:** 3 mm text stays about 35 px high for OCR. A1 pages are still about 70 MP, so time per page and browser display must be checked (OQ12, OQ20).
- **Validation:** TV1 timing on A1 and A3 pages; Phase 4 browser memory test.

---

## 13. Proposed Amendments to Approved Phases 1 and 2

Approved by the owner on 2026-10-26 and applied to the Phase 1 and Phase 2 documents and the Architecture Report, following the Phase 1 §14 pattern (original wording kept).

| Item | Before | After | Reason |
|---|---|---|---|
| Phase 1 §8 Constraints | "pretrained models only; fine-tuning only as justified fallback" | Pretrained models only; no fine-tuning (ADR-015) | Owner's decision; no labelled data available |
| Phase 1 §5, field instrument row (R03) | Stage 1: "Include if clearly field instrument" | Stage 1: Review (the symbol alone is not enough); Stage 2 decides from the bubble code (field codes → Include R03; controller, alarm, switch codes → Review R24). Panel and aux-panel symbols stay Review at Stage 1 and are Excluded (R01) only when confirmed as DCS, logic or signal symbols. | Owner's decision (Section 5.3): a Stage 1 Include could never be moved to Review by the Stage 2 code, because later stages never overturn earlier decisions (FR-06) |
| Phase 2 §4.3 / B.6 | "Most department drawings are A3 or smaller (owner)" | All ST drawings but one and many GT drawings are A3; about half of the GT drawings are A1 or larger, scanned at 400 DPI. Canonical images: A3 ≈ 17 MP, A1 ≈ 70 MP at 300 DPI. The tiled display is likely needed for A1 pages (OQ12). | Metadata scan of the owner's PDFs (Section 2.3) |
| Phase 2 ADR-010 | "No other image library unless Phase 3 or 4 shows a need" | OpenCV (headless), scikit-image and skan are added to the `ai` dependency group for preprocessing and Stage 3. Pillow arrives indirectly through `rfdetr` and `transformers`. The API process still uses PyMuPDF only. | Need shown in Phase 3 (ADR-021) |
| Phase 2 OQ13 | Render DPI open | Closed: min(native, 300) (ADR-022) | – |
| Phase 2 OQ14 | Python 3.13 compatibility; possible separate model process | Closed: all selected libraries have Python 3.13 macOS arm64 builds; no separate process (P3-D11). The in-process OpenMP check moves to OQ19. | – |

---

## 14. Open Questions, Limitations and Licence Note

### 14.1 Open questions added or changed

| ID | Question | When |
|---|---|---|
| OQ6 (updated) | Coverage and accuracy of major-equipment detection with OWLv2 exemplars, compared with template matching and the VLM probe | Phase 4 (TV1) |
| OQ7 (updated) | Stage 3 provisionally selected (geometric tracing); reliability on real drawings still open (OQ21) | Phase 4 |
| OQ17 | Accuracy of `dimtri009` on real company scans (trained on synthetic drawings) | Phase 4 (TV1) |
| OQ18 | Exact KKS pattern used in the company's drawings | While writing the rule engine, from the 13 rule-development pairs |
| OQ19 | PyTorch and PaddlePaddle in one Python 3.13 process on macOS (OpenMP) | Phase 4 |
| OQ20 | Time per page for A1 pages; whether NFR-03 needs a target per page size | Phase 4 |
| OQ21 | Reliability of line tracing on scanned drawings | Phase 4 |
| OQ22 | Quality of the existing PDF text layers and the "usable text layer" rule | Phase 4 |

### 14.2 Limitations

- No fine-tuning: equipment types without a pretrained detector or exemplar are handled by Manual Add and Review.
- `dimtri009` and OWLv2 have no published evaluation on real power-plant P&IDs.
- The held-out set contains only about 6 ST drawings.
- Thresholds are starting values until tuned on the rule-development pairs.
- Line tracing is sensitive to scan noise; uncertain cases stay Review.

### 14.3 Licence note

The selected models and most libraries are Apache-2.0, MIT or BSD. PyMuPDF (selected in Phase 2) is AGPL-3.0 or commercial. This has no practical effect on a local student prototype, but a future company deployment would need a PyMuPDF commercial licence or a review of AGPL obligations. Ultralytics-based detectors would add the same AGPL question, which is a minor reason against them; the main reason is that no suitable pretrained Ultralytics P&ID model exists.

---

## 15. Sources (checked 2026-10-26)

- `dimtri009/rfdetr-pid-detector` model card: https://huggingface.co/dimtri009/rfdetr-pid-detector
- `ch-hristov/p-id-symbols`: https://github.com/ch-hristov/p-id-symbols
- `DanielCerda/pid_yolov8`: https://huggingface.co/DanielCerda/pid_yolov8
- Roboflow P&ID symbol detection blog: https://roboflow.com/blog/pid-symbol-detection
- OWLv2 in transformers: https://huggingface.co/google/owlv2-base-patch16-ensemble
- Legend-based template matching on P&IDs (EC3 2026): https://ec-3.org/publication/ec32026_241/
- Relationformer on P&IDs: https://arxiv.org/abs/2411.13929 ; PID2Graph: https://zenodo.org/records/14803338 ; DTRT: https://github.com/Tianyou-Bai/DTRT-Diagram-Parsing-in-Scene-Graph
- OmniSch benchmark: https://arxiv.org/html/2604.00270 ; V2G: https://arxiv.org/abs/2602.11678 ; "VLMs are blind": https://arxiv.org/html/2407.06581v4 ; ChatP&ID: https://arxiv.org/abs/2603.22528
- M4 Max VLM latency: https://arxiv.org/abs/2601.19139
- Qwen3.5-9B: https://huggingface.co/Qwen/Qwen3.5-9B ; Qwen3-VL: https://huggingface.co/collections/Qwen/qwen3-vl
- PaddleOCR OCR pipeline and PP-OCRv5: https://www.paddleocr.ai/latest/en/version3.x/pipeline_usage/OCR.html ; PaddlePaddle macOS install: https://www.paddlepaddle.org.cn/documentation/docs/en/install/pip/macos-pip_en.html
- P&ID text pipeline with tiling and Hungarian association (DocEng 2026): https://github.com/dimitri009/STA
- Classical P&ID line extraction: https://arxiv.org/pdf/1901.11383 ; skan: https://peerj.com/articles/4312
- KKS structure: https://de.wikipedia.org/wiki/Kraftwerk-Kennzeichensystem
- PyMuPDF text extraction: https://pymupdf.readthedocs.io/en/latest/textpage.html
- Package versions: PyPI pages of rfdetr, transformers, torch, paddleocr, paddlepaddle, rapidocr, onnxruntime, sahi, opencv-python-headless, scikit-image, skan, scipy, numpy, pymupdf

---

## 16. Decision Log (Q&A, 2026-10-26)

P3-D1 no fine-tuning (owner) · P3-D2 `dimtri009` RF-DETR for valves/fittings/instruments, provisional · P3-D3 OWLv2 one-shot for major equipment, provisional, compared with template matching and VLM grounding in TV1 (owner) · P3-D4 exemplar library from the 13 unmarked drawings, prepared by the owner · P3-D5 VLM-only rejected as primary; VLM probe in TV1 (owner) · P3-D6 text layer + PaddleOCR PP-OCRv5, RapidOCR fallback (owner) · P3-D7 global tag association with KKS validation · P3-D8 Stage 3 geometric line tracing, provisional; VLM or hybrid if Phase 4 fails (owner) · P3-D9 render at min(native, 300 DPI) (owner) · P3-D10 data split 13 / 13 / ~43 (owner) · P3-D11 all models in-process, no model server.

P3-D12 instrument symbols stay Review at Stage 1; Stage 2 decides from the bubble code; panel symbols Exclude only if confirmed DCS/logic (owner) · P3-D13 ADR-015 to ADR-022 accepted · P3-D14 amendments to Phases 1–2 (Section 13) approved, including the Phase 1 field-instrument row.
