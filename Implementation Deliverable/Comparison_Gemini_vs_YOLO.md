# Comparison: Current System (Gemini, Synthetic) vs New Model (YOLO, Real GT)

**Written:** 18 November 2026
**Compares:**
- **Current system:** everything outside `PID_GT_dataset/` (`src/pid_scope/`, `history.md`, `Implementation_Report.md`, `Architecture_Deviations.md`), as of commit `75fa617` "before RoboFlow".
- **New model:** `PID_GT_dataset/` (its `history.md`, `HANDOFF_PID_KKS_GT.md`, `PORTFOLIO_SUMMARY.md`, package `pid_kks/`, model `runs/fixed/weights/best.pt`).

---

## 1. In One Paragraph

The current system sends **public synthetic drawings** to a **cloud LLM (Gemini 3.8 Flash)**, which finds every **symbol** and reads its tag; code rules then give Include / Exclude / Review. The new work goes back to the **real GT drawings** of the plant and **fine-tunes a YOLO11s detector** on 50 of them, labelled by hand in Label Studio. It finds the **KKS tag frames** (not the symbols) and sorts them into **2 classes** (valve tag `AA…` / other tag). It runs locally, costs nothing per drawing and is very good at **finding** tags. But it does **not read the tag text**, and its two classes are **not Include / Exclude decisions**. So it replaces the reading step, but the rules step and the evaluation must be rethought.

---

## 2. Side by Side

| Topic | Current system | New model |
|---|---|---|
| Drawings | 500 public synthetic P&IDs (no KKS, random ISA tags, random layout) | 50 real GT P&IDs (`M11-GT-*`), real KKS tags; 25 ST sheets not labelled |
| Confidential? | No (public) | **Yes** (client drawings, DEWA Jebel Ali). Uploading to RunPod was allowed by the owner |
| Truth labels | Generator answer keys (symbol boxes, classes) + owner-confirmed Include/Exclude labels on 8 drawings | Hand labels in Label Studio: 2,577 tag boxes (74% pre-annotated by a script, all reviewed; 23 class errors fixed) |
| What is found | The **symbol** (valve, instrument, fitting, …) | The **KKS tag frame** (the tag block) |
| Classes | Several symbol classes, plus a "kind" from a tag prefix table | 2: "Control Valve" (code `AA…`) and "Instrument DCS" (every other tag frame) |
| Model | Gemini 3.8 Flash, pretrained, via OpenRouter | YOLO11s, **fine-tuned** (Ultralytics), local |
| Reads the tag text? | Yes (the model returns the tag) | **No.** OCR was planned (handoff §5) but not built |
| Confidence per item | None (deviation A8) | Yes (threshold 0.25, chosen on val) |
| Drawing preparation | PDF at 200 DPI → 75% → 1,024 px tiles, 160 px overlap | Short side → 3,508 px (never enlarge), greyscale, 1,024 px tiles, 256 px overlap |
| Double detections | `remove_duplicates.py` (tag decides) | Class-agnostic NMS + tile merge rule (overlap > 50%) |
| Time per drawing | ~15 s (model wait) | ~1 s on the Mac GPU (7 test drawings in 8 s). **Not measured on a server CPU** |
| Cost per drawing | ~$0.07 | $0 (one-time training ≈ $1.97 on RunPod) |
| Needs internet / API key | Yes (OpenRouter) | No |
| Rules after the model | S01–S27 adjusted to synthetic drawings (shape + tag prefix table) | None yet |
| Code | `src/pid_scope/core/` (owner-readable core, one file per step) | `PID_GT_dataset/pid_kks/` (separate project, own venv and **own git repo**) |

---

## 3. Results Side by Side

The two results come from **different drawings, different objects (symbols vs tags) and different labels**. They show how each method did on its own task; they are not a contest.

### 3.1 Detection

| Measure (IoU ≥ 0.5) | Current: Gemini, 5 unseen synthetic drawings | New: YOLO, 7 test GT drawings (used once) | Target (`config/targets.toml`) |
|---|---|---|---|
| Found (recall, any class) | 97.4% | **96.8%** (393 of 406) * | ≥ 85% |
| Found boxes that are real (precision) | 90.4% | **93.6%** (393 of 420) * | ≥ 85% |
| Correct class among found | 94.0% | **92.1%** (362 of 393) * | ≥ 90% |
| Time per drawing | 15 s | ~1 s (Mac GPU) | ≤ 180 s |
| Cost per drawing | $0.071 | $0 | ≤ $0.10 |

\* Worked out from the counts in `PID_GT_dataset/history.md` (Stage 6 table: 362 correct, 31 class mix-ups, 27 false alarms, 13 missed), using the same definitions as `evaluation/metrics.py` (found = box match regardless of class). The **official** YOLO numbers, which count a match only with the right class, are: **precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723**. Both views pass every reading target.

What the new test shows (from `PID_GT_dataset/history.md`):
- 5 of 7 drawings: **264 of 264 tags correct**, 3 false alarms.
- Drawing 39: every tag found, but its labels cover only 2 of the 3 frame rows, so many boxes fall under IoU 0.5 (a label problem).
- Drawing 45: every tag found, but **31 of 96 got the wrong class**. Its tags are tiny (~45 px) and the text cannot be read after rescaling. **The class is the weak part; finding tags is not.**
- Validation (8 drawings, 402 tags): precision 0.995, recall 1.000.

### 3.2 Decisions (Include / Exclude / Review)

| Measure | Current | New |
|---|---|---|
| Correctly assisted (target ≥ 60%) | 81.1% | **Not measurable yet**: no Include/Exclude labels on the GT drawings, no rules for the 2 classes |
| False Exclude (cap ≤ 5%) | 0.7% | Not measurable yet |
| Review rate | 14.7% | Not measurable yet |

---

## 4. Earlier Decisions the New Work Reverses

| Date | Earlier decision (in `history.md`) | What the new work does |
|---|---|---|
| 2026-10-26 | Pretrained models only, **no fine-tuning** (ADR-015) | Fine-tunes YOLO11s |
| 2026-11-10 | Fine-tuned detector **rejected** (fear of a synthetic → real gap; coarse labels) | Trained directly on real drawings, so the synthetic → real gap does not apply. The labels are still coarse (2 classes) |
| 2026-11-12 | Project **depends only on synthetic drawings** (owner emailed the doctor) | Back to the real GT drawings. **The doctor should be told again** |
| 2026-11-12 | Criteria adjusted to synthetic: type from shape, kind from tag prefix, **no KKS** | The class comes from the KKS code (`AA` or not). The original KKS criteria (git `ebc793d`) fit better than the synthetic ones |
| 2026-11-12 | Marks go **around the symbol** (deviation A7) | The model finds the **tag block**, which is exactly the original rule K03. Deviation A7 can be undone |
| 2026-11-13 | **Cloud hosting allowed** because the drawings are public | The drawings are confidential again. Hosting them on Railway / Supabase needs a new owner decision (architecture NFR-07 was local-only) |
| 2026-11-16 | (uncommitted entry) Plan: fine-tune with **Roboflow on synthetic drawings**, test on OPEN100 | Done differently: **Label Studio + Ultralytics on real GT drawings**. The entry should be marked Superseded |

It also delivers future improvement 1 in `Implementation_Report.md` §8: "Return to real drawings … with a local or approved model for confidentiality".

---

## 5. What Stays the Same

- **The website**: upload, background worker, review screen, change status, edit tag, "not equipment", change history, approval gate, export, retry, "delete my data", access code, 7-day clean-up.
- **The shape of the core**: prepare the image → read (model) → remove copies → rules → marking and export. Only the reading step changes its engine.
- **Marking and export** (annotated PDF + CSV), now with marks around the tag block.
- **Web tests, performance tests and Docker**; the model-specific tests change.
- **The Gemini work** stays as a documented, measured experiment in the report (the model ladder, line tracing, synthetic results).

---

## 6. Gaps: What the New Model Does Not Give Yet

1. **No tag text.** YOLO gives a box and a class, not `11MBL10 AA421`. The CSV "tag" column and the rules that need the tag (S25 missing tag, S26 code vs symbol) cannot work. Options: OCR on each box (RapidOCR was already tested on GT drawing G2 on 9 Nov: 14 of 14 tags read correctly), or leave the tag empty for the user to type.
2. **The two classes are not decisions.** "Control Valve" means **any** `AA` tag: manual, check, drain and vent valves too, not just control valves. "Instrument DCS" means **every other** tag: field instruments, but also pumps (`AP`), tanks (`BB`) and filters (`AT`). The criteria Include some of these and Exclude others (S09, S12–S17), and many need the valve's function, which the system does not see. A mapping from the 2 classes to Include / Exclude / Review must be decided.
3. **No Include/Exclude truth labels on the GT drawings**, so the 60% "correctly assisted" target and the false-Exclude cap cannot be measured. The architecture's plan was the department's marked copies (marked = Include); it is not clear if they are available for these 50 drawings.
4. **Untagged items are not found.** The model finds tag frames only; an item without a tag frame is invisible to it.
5. **PDF input.** The model was trained on the PNGs uploaded to Label Studio (`P&ID to Photos/GT photos`). The rescale rule works from the image size, so a PDF must be turned into an image the same way, or tags will come out at a different size.
6. **Small tags.** Drawing 45 shows the class fails below ~45 px tags. Known and accepted (Stage 7).
7. **GT only.** No ST sheet is labelled or tested.

---

## 7. Impact on the Code

| Part | Change needed |
|---|---|
| `core/read_drawing.py`, `core/model_adapter.py`, `prompts/` | Replaced by a YOLO detection step (e.g. `core/detect_tags.py`) that reuses the `pid_kks` rescale, tiling and merge logic and returns the same `Item` shapes |
| `core/prepare_image.py` | Use the 3,508 px rescale rule and 256 px overlap; check PDF render size against the training images |
| `core/remove_duplicates.py` | Probably not needed (NMS + merge do this) |
| `core/criteria_rules.py`, `config/tag_prefixes.csv` | New rules for the 2 classes (decision needed, §6.2) |
| `core/marking_export.py` | Marks around the tag box (K03); colour per class if wanted |
| `config/` | Model weights path and threshold instead of OpenRouter models |
| Dependencies / Docker | Add `ultralytics` and `torch` (CPU). The image gets much bigger; inference speed on Railway's CPU is unknown |
| Evaluation | Use the `pid_kks` test result; the old reading test is Gemini-only |
| Repository | `PID_GT_dataset/` has its own `.git`; the main repo sees it as an embedded repo. The 50 confidential drawings must not be committed or submitted; the weights file is 18 MB |
| Tests | Replace the model-error tests (timeout, bad key, …) with detector tests; keep the rest |

---

## 8. Impact on the Report and Documents

- `Implementation_Report.md`: sections 1 (summary), 2.2 (deviations), 2.4 (traceability), 3 (diagram and components), 4.2–4.4 (model choice, reading, criteria), 5.5–5.6 (AI evaluation), 6 (deployment), 7 (AI-assisted development: the Label Studio pre-annotation and label checking), 8 (limits).
- `Architecture_Deviations.md`: D1 (data), D2 (criteria), A1 (model), A2 (cloud), A5 (image sizes), A7 (marks), A8 (confidence) all change. A new row for fine-tuning.
- `docs/core_guide.md` and `docs/figures/architecture_as_built.svg`: new reading step.
- `README.md`: no API key needed; the model file.
- `history.md`: the new decision and the YOLO results.

---

## 9. Decisions Needed From the Owner Before Tomorrow

1. **Replace or keep both?** YOLO replaces Gemini in the final system, or both stay as two options. (Simplest: replace; report Gemini as the earlier tested approach.)
2. **Class → status mapping.** What status does each class get? For example: every found tag → Review, coloured by class; or "Control Valve" → Include and "Instrument DCS" → Review.
3. **OCR.** Add tag reading tomorrow, or leave it as future work (the Stage 7 decision)?
4. **Hosting.** Keep the Railway site with real drawings (behind the access code), or demo locally only?
5. **Evaluation for the report.** Report the YOLO detection test as the main AI result, with the Gemini synthetic result as the earlier experiment? And are decision labels (marked copies) available for the test drawings?
6. **The doctor.** Tell the doctor that the project returns to real GT drawings (the 12 Nov email said synthetic only).
7. **Where the YOLO code lives** in the submission (for example `training/` next to `src/`), without the drawings.
