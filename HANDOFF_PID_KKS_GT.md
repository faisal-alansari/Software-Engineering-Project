# Handoff: P&ID KKS-tag detection (GT sheets) — status as of 2026-11-16

## 1. Project goal
Detect and colour-code KKS tag frames on gas-turbine (GT) P&ID drawings, then read the full KKS code of every detected tag.

- **Pipeline decided:** YOLO detects tag frames → crop each box → PaddleOCR reads the tag line by line → a KKS rule joins the lines and assigns the class/colour.
- **Classes:** Control Valve (blue) = equipment code starts with `AA`. Instrument DCS (pink) = every other KKS tag frame.
- **Why OCR is needed:** valve tags (AA) and equipment tags (AT/AP/AH/BB…) have identical frames, so the class really comes from the text. YOLO alone can't reliably tell them apart.
- **Owner:** Faisal (I&C / DCS engineer, Applied-AI master's project).

## 2. Annotation environment
- **Label Studio:** local, `http://127.0.0.1:8080`, project **2 "P&ID training"**.
- **Tasks:** 75 in total. Tasks **1–50 = GT sheets** (`M11-GT-*`). Tasks **51–75 = ST sheets** (`M10-CEST-*`); these are **not annotated** and kept for later.
- **Label config:** 35 RectangleLabels exist, but only **Control Valve** and **Instrument DCS** are used. The class list is hidden from the labeling page via CSS (`.pid-labels {display:none}`); hotkeys still work (9 = Control Valve, m = Instrument DCS). The image uses full width, with zoomControl and rotateControl enabled.
- **Project `model_version`** = `kks-tag-detector-v1`, so pre-annotations load in "Label All Tasks" mode.

## 3. What was done
1. **Pre-annotation:** tag frames were found automatically from the drawing's line structure. Text rows were classified by checking whether the code starts with "AA". All boxes were stored as Label Studio predictions (`kks-tag-detector-v1`).
2. **Rework of difficult sheets:**
   - Tasks 40, 42–45 (air-intake / evaporative-cooler style) were re-detected at higher resolution.
   - Boxes were fitted tightly to the outer frame line, including the PI/TI header rows and the bottom location row.
   - Open-top and broken frames (AA012, AA014, AH104/204/304) were added.
   - Title-block false positives were removed.
   - AP/AH/AT tags were corrected to Instrument DCS.
   - Single missing tags were fixed on tasks 13, 20 and 35.
3. **Review:** the user reviewed and corrected all 50 GT sheets in Label Studio.
4. **Submit:** all 50 GT tasks are submitted as annotations, using the user's reviewed drafts. Every one of tasks 1–50 has exactly one annotation; ST tasks have none.
5. **Duplicate check:** no duplicate images. Tasks 15/16 and 23/24 are page 1 and page 2 of the same drawings, not copies.

## 4. Dataset exported
- **File:** `PID_GT_dataset_YOLO_2026-11-16.zip` (~65 MB), in the user's browser **Downloads** folder.
- **Top-level folder:** `PID_GT_dataset/`.

| Item | Content |
|---|---|
| `images/` | 50 GT drawings (PNG). File names start with Label Studio's 8-char upload prefix, e.g. `067aefb2-M11-GT-…png` |
| `labels/` | 50 YOLO txt files, same stem as the image. Each line: `class xc yc w h` (normalised 0–1) |
| `classes.txt` | 35 names, alphabetical. **Only ids 4 and 15 are used** |
| `annotations_full.json` | Full Label Studio JSON export of the 50 annotations (backup) |
| `task_to_image.tsv` | Label Studio task id → image file name |
| `notes.json`, `README.txt` | Export metadata and dataset notes |

**Class ids in the export**

| id | name | boxes |
|---|---|---|
| 4 | Control Valve | 1318 |
| 15 | Instrument DCS | 1257 |
| | **Total** | **2575 boxes / 50 images** |

**Remap for training:** 4 → 0 (Control Valve), 15 → 1 (Instrument DCS).

### Dataset facts that matter for training
- **Image sizes vary widely:** from about 3,500 px to 19,000 px wide. Most are around 4,960 × 3,510. Tasks 40 (14,034 px), 42 (13,933 px), 30, 46 and 47 are very large. **Tiling is required.**
- **Tag size varies by sheet:** about 65 px wide (task 45) up to about 145 px (tasks 40/42) in native pixels.
- **Rotated sheets:** tasks 32 and 37 are portrait sheets drawn rotated 90°, so their text runs vertically.
- **Drawing-style families:**
  - Siemens 2005 style (task 1, flat-top font)
  - Siemens/Fichtner CNE-001 sheets (most tasks)
  - Bold-font sheets (task 13)
  - Doosan air-intake style (tasks 40–45: 3-row frames + side cell + UMB row)
  - DPPPG sheets (tasks 47–50)
- **Not boxed on purpose:** pipe tags (BRxxx, text over a line without a closed frame).
- **Sparse sheets:** tasks 22, 26 and 41 have only 2–4 tags.
- **Keep related pages in the same split:**
  - 4–6: hydraulic oil for fuel oil, p1–3
  - 7–12: fuel oil system, p1–6
  - 15–16
  - 18–19
  - 20–22
  - 23–24
  - 33–34
  - 35–36
  - 42–43: air intake, p1–2
  - 49–50: wet compression BL1/BL2

### Complexity tiers (must be balanced across train / val / test)
Sheets differ a lot in complexity: tag density, sheet size, how tightly tags are packed, and stacked or touching frames. **Every split must contain sheets from each tier**, so the model trains on dense sheets and is also validated and tested on them, not only on easy ones. The tiers below are by number of annotated tags per sheet:

| Tier | Rule | Tasks (boxes) |
|---|---|---|
| **High** | ≥ 80 tags | 8 (89), 9 (91), 20 (96), 32 (131), 35 (123), 36 (92), 40 (216), 42 (154), 43 (82), 45 (96) |
| **Medium** | 30–79 tags | 1 (60), 3 (68), 4 (34), 6 (34), 7 (53), 10 (60), 11 (34), 12 (48), 13 (36), 18 (65), 21 (71), 23 (34), 24 (34), 27 (73), 30 (65), 33 (33), 34 (44), 37 (65), 39 (46), 44 (58), 46 (54), 49 (36), 50 (30) |
| **Low** | < 30 tags | 2 (26), 5 (24), 14 (9), 15 (18), 16 (29), 17 (14), 19 (18), 22 (3), 25 (20), 26 (4), 28 (17), 29 (19), 31 (16), 38 (14), 41 (2), 47 (20), 48 (17) |

### Suggested split
This split follows three constraints at once: complexity tiers, drawing-style families, and keeping related pages together. Use it as the starting point; small changes are fine if all three constraints still hold.

| Split | Tasks | Tiers (high / medium / low) | Boxes |
|---|---|---|---|
| **Train (35)** | 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 25, 26, 27, 28, 29, 32, 33, 34, 37, 38, 40, 41, 44, 45, 46, 48, 49, 50 | 5 / 17 / 13 | ≈ 1,704 |
| **Val (8)** | 14, 23, 24, 30, 31, 35, 36, 47 | 2 / 3 / 3 | ≈ 393 |
| **Test (7)** | 2, 20, 21, 22, 39, 42, 43 | 3 / 2 / 2 | ≈ 478 |

**Why the groups and singles are placed this way:**
- **Related pages stay together:** the 42–43 air-intake pair and the 20–22 NOx-water pages are in test, the 35–36 lube-oil pair and 23–24 are in val, and every other page group is in train.
- **Unique styles that appear only once stay in train**, so the model sees every font at least once: task 1 (flat-top font), task 13 (bold font), and tasks 32 and 37 (rotated sheets).
- **Every style family appears in train.** The air-intake / Doosan style appears in train (40, 44, 45) and in test (42, 43).
- **Report results per tier as well as overall**, for example mAP on high-density test sheets vs low-density ones. That shows how the model copes with complexity.
- **If you use cross-validation instead of a fixed split**, stratify the folds by tier and group them by related pages.

## 5. Next steps (for Claude Code)
1. **Unzip and check:** 50 images and 50 label files, 2,575 boxes, all class ids in {4, 15}.
2. **Prepare the dataset:**
   - Remap classes to 0 and 1.
   - Split **by drawing** using the suggested split in section 4. It is balanced by complexity tier, mixes style families, and keeps related pages together. Split before tiling.
   - Tile into about 1024 px tiles with overlap, and handle boxes cut by tile edges.
   - Write `data.yaml`.
3. **Train YOLO:** fine-tune from pretrained weights (Ultralytics, small or medium model). Use no flips or rotations (except a possible rotation-aware handling of tasks 32/37) and light scale and brightness augmentation. Evaluate on the test sheets: mAP50, mAP50-95 and the per-class confusion matrix.
4. **Optional experiment:** compare 2-class YOLO against single-class "KKS tag" YOLO + OCR rule.
5. **OCR stage (PaddleOCR):**
   - Run the detector on full sheets (tiled inference, then merge).
   - Crop each box and read it line by line.
   - Give each line a role by pattern:
     - system `^\d{0,2}[A-Z]{3}\d{2}$` (e.g. `11MBL10`, `MBA12`)
     - equipment `^[A-Z]{2}\d{3}[A-Z]?$` (e.g. `AA421`, `CP001`)
     - function row (PI, TICS+, …), location (UMB, URC01), side letter (a/b/c)
   - Full KKS = system + equipment.
   - Class rule: `AA*` → Control Valve, otherwise Instrument (optionally finer classes: AP pump, AT filter, BB tank, C* instruments).
   - Fix OCR confusions in digit positions (O→0, I→1, S→5, B→8).
6. **Output:** CSV with drawing, box xywh, function, system, equipment, full KKS, class and OCR confidence, plus colour overlay images. Flag low-confidence or incomplete rows for review.
7. **Later:** annotate the ST sheets (tasks 51–75) the same way, and retrain for better style coverage.
