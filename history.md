# Project history — P&ID KKS-tag detection (GT sheets)

Append-only log of every step and decision. Newest entries at the bottom.

## 2026-11-16 — Setup: working rules
- **What we did:** Created `CLAUDE.md`, which sets the learning-first, step-by-step way of working, and created this `history.md` log.
- **Decisions (by Faisal):** Build and train the model one step at a time. Explain the ideas, not the code syntax. For every step, list the assumptions and check them. Faisal makes every real choice. Every step and decision is appended here.
- **Next step:** Stage 1, understanding the data.

## 2026-11-16 — Stage 1: Step 1.1 — File and label check
- **What we did:** Ran `scripts/s1_1_inventory.py`, which counts the images and label files and reads every label line.
- **Why:** To confirm the dataset is complete and consistent before building anything on top of it.
- **Assumptions → Result:**
  1. Every one of the 50 images has exactly one label file → **held** (50/50, no orphans).
  2. Every label line has 5 values → **held** (0 bad lines).
  3. Only class ids 4 and 15 are used (1318 / 1257, total 2575) → **held** (exact match with the README).
  4. All coordinates are between 0 and 1 → **held** (0 out of range).
  5. No empty label files → **held**.
- **Results:** Boxes per drawing: min 2, median 36, max 216. The drawings are very unbalanced, so a few sheets hold a large share of the tags.
- **What we learned:** The label files can be trusted as they are. The uneven number of boxes per drawing will matter when we split.
- **Next step:** Step 1.2, image sizes and box sizes in pixels (to decide on tiling).

## 2026-11-16 — Stage 1: Step 1.2 — Image sizes and tag sizes
- **What we did:** Ran `scripts/s1_2_sizes.py`, which reads each drawing's pixel size, converts every box to pixels, and works out what tags shrink to if the whole drawing is resized to 640 or 1280 px.
- **Why:** YOLO resizes every input to a fixed size. If the tags become too small, the model can't see them. This tells us whether we need tiling and at what scale.
- **Assumptions → Result:**
  1. Widths run from about 3,500 to 19,000 px → **held** (3509 to 19062, median 7056).
  2. Tasks 32 and 37 are portrait → **held**.
  3. Shrinking the whole drawing to 1280 px makes most tags too small → **did not hold for the frame**. At 1280 px the median tag short side is about 24 px and 0% fall under 10 px. The smallest (tasks 40, 42, 45) end up around 10–12 px, which is borderline. At 640 px, 25% fall under 10 px, so 640 is clearly too small. Open question: at about 24 px the frame is visible, but the **text inside the tag** is not. Our two classes differ only by that text (AA… versus other codes).
  4. Tags are about the same pixel size on every drawing → **did not hold**. The median tag width per drawing ranges from 59 px (task 45) to 517 px (task 46). The big sheets (13k–19k px wide) have tags of about 500 px, and the small sheets (about 5k px) have tags of about 120–185 px. Tag size grows with drawing size, so the drawings were rasterized at different resolutions.
- **What we learned:** One fixed tile size in pixels would see very different tag sizes on different sheets. We may need to rescale the drawings so tags come out at a similar size before tiling. That decision belongs to Stage 2.
- **Next step:** Step 1.3, look at real tag crops at full size and shrunk, to see what the model would actually see.

## 2026-11-16 — Stage 1: Step 1.3 — What the model would actually see
- **Setup:** Created a `uv` project environment (Python 3.12 and Pillow), which added `pyproject.toml`, `uv.lock` and `.venv/`. Visual outputs go in `outputs/`.
- **What we did:** Ran `scripts/s1_3_tag_crops.py`. It takes one Control Valve and one Instrument DCS tag from a large sheet (task 3), a medium sheet (task 7) and the smallest-tag sheet (task 45). It shows each at full resolution and at the size it would be if the whole drawing were shrunk to 1280 px. Output: `outputs/s1_3_tag_crops.png`.
- **Why:** To see whether a model looking at a shrunk whole drawing could still find the tags and read the text that decides the class.
- **Assumptions → Result:**
  1. At full size the text is easy to read → **held**. Task 45 is tiny (58 px) but still readable.
  2. At 1280 px the frame is still visible → **mostly held**. It is clear on tasks 3 and 7 (25–48 px). On task 45 it is a 15×12 px smudge, barely a frame.
  3. At 1280 px the text is unreadable → **held for tasks 3 and 45, did not hold for task 7**. On task 7 (48 px), "AA211" and "BP001" can still roughly be read. Whether the text survives depends on the sheet.
- **Extra observations:**
  - Some instrument tags have a different shape: a rounded frame with a function letter on top (e.g. "P" over MBP32 / CP402 on task 3). Equipment tags like BP001 use the same plain rectangle as valve tags (AA211). This confirms the handoff note that, for many tags, the class can only come from the text.
  - Task 45 tags have an extra side-letter cell (e.g. "b" next to AA552).
- **What we learned:** Feeding whole drawings to YOLO is not good enough. The text is lost on large sheets, and the tags almost disappear on task 45. This supports tiling, ideally after rescaling so that tags come out at a similar pixel size. It also raises a question for Stage 2: should YOLO learn both classes, or detect a single "KKS tag" class and leave the AA / non-AA decision to OCR (as the handoff pipeline describes)?
- **Next step:** Step 1.4, class balance per drawing and the related-page groups (input for the split in Stage 3).

> **Note:** Faisal asked Claude to finish all the data-preparation steps (rest of Stage 1 and all of Stage 2) **without stopping between steps**, then report every problem and solution in one go. The decisions below were made by **Claude** and are **waiting for Faisal's review**.

## 2026-11-16 — Stage 1: Step 1.4 — Drawing table, groups and quality checks
- **What we did:** Ran `scripts/s1_4_drawing_table.py`, which writes `data/drawings.csv` (one row per drawing: size, DPI, boxes, valve %, tier, group, style family, template, tag size). It also runs quality checks.
- **Why:** The split in Stage 3 needs to know which drawings belong together and how the classes and tiers are spread.
- **Assumptions → Result:**
  1. Classes are balanced overall and within drawings → **only overall**. It is 51% / 49% overall, but per drawing the valve share runs from 0% to 100%. Sheets 1, 2, 30, 41 and 46 have under 20% valves; sheets 14, 26 and 28 have over 80%.
  2. DPI metadata can tell us the physical sheet size → **did not hold**. Task 3 says 96 dpi, which gives an impossible 5 m sheet, and the DPI values are mixed (96–407). **We do not use DPI.**
  3. The README groups are the only related drawings → **did not hold**. The visual check (`scripts/s1_4b_compare_pairs.py`, `scripts/s1_4c_overview.py`, `outputs/overview/`) found:
     - **Task 27 is a redraw of task 1** (same GT instrumentation P&ID, Siemens and CNE versions) → new hard group G11 = [1, 27].
     - **Task 48 is the Siemens original of task 25** (same seal-air-for-burner system) → new hard group G12 = [25, 48].
     - **Task 40 contains the content of 42 + 43** (the whole air intake on one sheet) → G09 extended to [40, 42, 43].
     - **Template family:** 4, 5, 6, 15, 16, 23, 24 and 38 are the same standard hydraulic-actuator module drawn for different systems (different KKS codes, near-identical layout). This is recorded as a *soft* group (`template` column), and the decision is left to Stage 3.
     - 3 vs 11 and 40 vs 44 were checked and are **not** copies.
  4. Labels sit on the tags, including the rotated sheets 32 and 37 → **held** (all 50 checked by eye). The YOLO labels match the Label Studio JSON exactly (same counts, centre difference 0).
  5. No duplicate or tiny boxes → **held** (no boxes < 20 px, no duplicates; one slight overlap on task 1).
- **Problem: an automatic copy finder did not work.** Comparing tag "fingerprints" (small pictures of each tag) could not tell "the same tag" from "a different tag with one different digit". Two different tags on the same sheet are up to 99% alike at pixel level. The approach was dropped (script deleted) and replaced by a visual check of all 50 sheets.
- **Effect on the handoff split:** it puts 40 in train and 42/43 in test, which is **data leakage**. It also splits the hydraulic template family between train and val. The split must be revised in Stage 3.
- **Next step:** Stage 2.

## 2026-11-16 — Stage 2: Step 2.1 — Remap classes
- **What we did:** Ran `scripts/s2_1_remap_classes.py`, which maps 4 → 0 (Control Valve) and 15 → 1 (Instrument DCS) and writes the new labels to `data/labels_2class/` with names in `data/classes_2class.txt`. The original `labels/` folder is never changed.
- **Result:** 1318 → class 0 and 1257 → class 1, 50 files. Matches.
- **Note:** a single-class "KKS tag" experiment needs no extra data, because YOLO can merge the classes at training time (`single_cls`).

## 2026-11-16 — Stage 2: Step 2.1b — Fix two merged boxes (task 8)
- **Problem found (in Step 2.3):** two boxes on task 8 were twice the normal height (268 px against a sheet median of 136). Each one covered **two stacked valve tags** (AA329 + AA327 and AA330 + AA328). This is an annotation error.
- **Solution:** `scripts/s2_1b_fix_merged_boxes.py` splits each box at the gap between the two frames. **First attempt was wrong:** looking for "white rows" also matched the empty bottom row inside a tag, giving 81 px halves. **Second attempt:** the frame's left side line is continuous inside a tag and missing between frames. That gave halves of 128–132 px, checked by eye (`outputs/s2_1b_task8_fixed.png`). Task 8 now has 91 boxes and the total is **2577**.
- **Only the derived labels were changed.** **To do (Faisal):** fix the same two boxes in Label Studio so the source matches.
- **Also checked:** the other tall boxes (task 39 "ATM" tags, task 44 "TI" tag) are real 4-row tags, so they are correct. The task 44 box reaches a bit below the frame (loose but acceptable).

## 2026-11-16 — Stage 2: Step 2.2 — Rescale rule
- **What we did:** `scripts/s2_2_scale_rule.py` compares rules that bring tags to a more similar pixel size.
- **Requirement:** the rule may only use information available for new, unlabelled drawings (the image size). We can't use tag sizes from the labels, and DPI is unreliable.
- **Result:** "short side → 3508 px (A3 at 300 dpi), never upscale" brings the median tag height per sheet from 45–394 px (8.8× spread) to 41–176 px (4.3× spread). The big sheets also get much smaller (fewer tiles, faster training).
- **Decision (Claude, for review):** use this rule.
- **Known weak point:** **task 40** is a 14034×9921 sheet with small tags, so its tags shrink to about 41 px. Its text is very hard to read at that size. The same will happen on any big sheet drawn with small tags.

## 2026-11-16 — Stage 2: Step 2.3 — Tiling
- **What we did:** `scripts/s2_3_tile.py` rescales each drawing, converts it to grayscale (the input was a mix of L and RGB), and cuts it into 1024×1024 tiles with at least 256 px overlap. Output: `data/tiles/task_XX/{images,labels}` (stored **per drawing**, so the split moves whole drawings) and `data/tiles_index.csv`.
- **Rules (decided by Claude, for review):**
  - The overlap (256) must be bigger than the biggest tag. After the task 8 fix the biggest is 207 px.
  - A tag cut by a tile edge is kept, with its box clipped, if at least 60% of it is inside the tile. Otherwise the fragment is painted white, so the model never sees an unlabelled piece of a tag. A guard puts back any kept tag that a whitened fragment would have touched.
  - Blank tiles (under 0.2% ink) are skipped. Tiles with drawing content but no tags are **kept as negatives** (for example title blocks, which caused false positives before).
- **Assumptions → Result:**
  1. Every tag is completely inside at least one tile → **held** (all tags on all 50 sheets).
  2. Overlap is bigger than the biggest tag → **first did not hold** (task 8: 268 px > 256), which **led to finding the merged boxes**. After the fix it **held**.
- **Result:** 1900 tiles (1131 with tags, 769 negatives, 55 blank ones skipped), 5756 box instances (each tag appears in about 2.2 tiles because of the overlap), 1081 clipped boxes, 1949 whitened fragments. Size: 78 MB.
- **Open for Stage 4:** how many of the 769 negative tiles to use in training.

## 2026-11-16 — Stage 2: Step 2.4 — Visual check of tiles
- **What we did:** `scripts/s2_4_check_tiles.py` draws labels on sample tiles: clipped and whitened examples, tasks 40, 45 and 32, and a negative. Output: `outputs/s2_4_tile_samples.png`.
- **Result:** boxes sit on the tags, clipped boxes at the edges are correct, and the rotated sheet looks right. On task 40 and task 45 the tags are tiny (about 30–60 px) and densely packed.
- **What we learned:** the data is ready to split. The split must respect the hard groups (now 12) and should consider the template family.
- **Next step:** Stage 3, the split. Faisal decides how to fix the handoff split's leakage (G09 = 40/42/43) and whether to keep the hydraulic template family together.

## 2026-11-16 — Discussion: Faisal's idea of adaptive cutting + combining
- **Idea (Faisal):** Feed clear drawings to YOLO as they are. Cut only the drawings that are too big or unclear into pieces, run YOLO on each piece, then combine the results into one annotated drawing.
- **Answer:** This is doable with modest effort, and it is the planned inference method ("tiled inference + merge", Stage 6; the SAHI library does the same). The combine step: shift each tile's boxes back to drawing coordinates, then remove the duplicates that come from tile overlaps (NMS, Non-Maximum Suppression). The "is it clear enough?" test should be **tag size in pixels after YOLO's resize**, not drawing size. Tags need roughly 40 px or more for the text to survive. Under that test almost all of our drawings (about 5000 px wide) need cutting. Only small images (long side about 1024–1500 px) could go in whole.
- **Decision:** none yet. To be built in Stage 6, using the same rescale and tile rules as training.

## 2026-11-16 — Decision: hydraulic template family split 4 / 2 / 2
- **Decision (Faisal):** Spread the 8 hydraulic-template sheets as 4 train / 2 val / 2 test, rather than keeping them all together.
- **Constraint check (Claude):** The hard groups inside the family must stay whole: G01 = [4, 5, 6], G03 = [15, 16], G06 = [23, 24], plus 38 alone. A 4/2/2 split fits exactly: **train = 4, 5, 6, 38 · val = 15, 16 · test = 23, 24** (or val/test swapped). To be confirmed in Step 3.2.
- **Caveat:** the layouts are near-identical, so val/test scores on these 4 sheets will be somewhat optimistic. It is still realistic, because future drawings will contain the same standard module. Report them separately in the evaluation.
- **Readiness check before training:** the data is verified ready (every tag fully inside at least one tile, labels aligned, no duplicate or tiny boxes, classes remapped). Machine: Apple M4 Max, 38 GB RAM, 559 GB free; training can use the Mac GPU (Ultralytics device `mps`). Known risks (not blockers): task 40's tiny tags; it is unknown whether YOLO can separate the classes by text alone; two task 8 boxes are fixed only in `data/`; the negative-tile ratio is still undecided; Ultralytics is not installed yet.

## 2026-11-16 — Git + code reorganisation
- **What we did (Faisal's request):**
  1. Initialised git and made commit `f178c8c` ("Stages 1-2"), the restore point. `images/` (63 MB raw, never modified), `data/tiles/` and `outputs/` are git-ignored because they can be rebuilt.
  2. Merged the 11 step scripts (`scripts/s1_*.py`, `scripts/s2_*.py`) into one package, `pid_kks/`:
     - `config.py`: all paths and decided settings (groups, rescale, tile rules) in one place
     - `dataset.py`: reading drawings and label files
     - `analysis.py`: Stage 1 checks and the rescale-rule comparison
     - `labels.py`: class remap and merged-box fix, always rebuilt from the raw labels, so it can safely be run twice
     - `tiling.py`: rescale and tiles
     - `visualize.py`: all check pictures
     - `__main__.py`: one command per step, `uv run python -m pid_kks <command>` (`--help` lists them)
  3. Added `ruff` (code formatter and linter) as a dev tool; the code passes it.
- **How we checked nothing changed:** before the change we saved checksums of every derived file (1900 tiles + labels, 1900 tile labels, 50 training labels, 3 tables = 3853 files). We deleted all derived data, rebuilt it with the new code (`table` + `prepare`), and compared: **all 3853 files are byte-for-byte identical**. Every other command was run once and printed the same numbers as before.
- **Fixed on the way:** the old step 2.1b only worked if run right after 2.1 (it guessed whether the fix was already applied by counting boxes). Now `labels` always rebuilds from the raw labels and then applies the fix.
- **Next step:** Stage 3.1.

## 2026-11-16 — Commit + Stage 3: Step 3.1 — Train / val / test, and split options
- **Commit:** `163a925` (package reorganisation) is the second restore point.
- **Concept explained:** train = what the model learns from; validation = what we use to tune settings and to choose when to stop (the model never learns from it, but our choices are fitted to it); test = touched once at the end, the honest score on unseen drawings. Data leakage = the same or copied content in two sets, which makes the scores look better than they are. Here we split by **drawing**, never by tile, and hard groups stay together.
- **Assumptions:** (1) about 70 / 15 / 15 by boxes is a good balance for 50 drawings; (2) each set should contain high, medium and low tiers; (3) the class mix (valve %) should be similar in all sets; (4) no hard group may cross sets.
- **Check of the handoff split (A):** leaks G09 (40 in train, 42/43 in test) → assumption 4 fails.
- **Proposed fix (B, Claude):** move 42 and 43 to train (with 40), move 45 to test (keeps a Doosan-style, high-tier sheet in test), and apply Faisal's hydraulic 4/2/2 (15, 16 → val; 23, 24 → test).
  - Result: train 34 sheets / 1799 boxes (70%) / valve 55%; val 8 / 372 (14%) / 40%; test 8 / 406 (16%) / 49%. No leaks. Tiers H/M/L: train 6/18/10, val 2/1/5, test 2/4/2.
  - Weak points: val has no Doosan-style sheet, and val is a bit instrument-heavy (40% valves).
- **Next step:** Faisal decides the split (Step 3.2).

## 2026-11-16 — Stage 3: Step 3.2 — Rethinking the hydraulic 4/2/2 split
- **Faisal's concern:** the 4/2/2 split puts 2 near-copies of training sheets in test, which is a kind of cheating.
- **Claude's opinion: agree.** The 8 sheets are not exact copies (the KKS codes differ), but the layout, frame positions and surroundings are almost identical. A detector learns exactly those visual patterns, so a test score on 23/24 would partly measure memory instead of generalisation. The argument "future drawings will contain this module too" is valid, but it is better shown by a *separate* check than by mixing it into the honest test. The test set must stay clean. → **The whole template family goes to train.**
- **New option C1:** hydraulic 4, 5, 6, 15, 16, 23, 24, 38 all in train; 3 → test; 33 + 34 (G07) → val.
  - train 35 sheets / 1769 boxes (69%) / valve 53% / tiers H/M/L 6/17/12
  - val 8 sheets: 14, 30, 31, 33, 34, 35, 36, 47 / 402 boxes (16%) / valve 47% / tiers 2/3/3
  - test 7 sheets: 2, 3, 20, 21, 22, 39, 45 / 406 boxes (16%) / valve 52% / tiers 2/3/2
  - No group leaks; valve % close in all sets; every set has all tiers. Better balanced than B (val in B was 40% valves with tiers 2/1/5).
  - Rejected C2 (17 + 29 → val instead of 33 + 34): val would again be low-tier heavy (2/1/5) and instrument-heavy (43%).
- **Supersedes:** the earlier 4/2/2 decision.
- **Next step:** Faisal confirms C1, then Step 3.3 (build the split folders + `data.yaml`).

## 2026-11-16 — Decision: split C1 confirmed
- **Decision (Faisal):** use split C1.
  - **train:** 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 23, 24, 25, 26, 27, 28, 29, 32, 37, 38, 40, 41, 42, 43, 44, 46, 48, 49, 50
  - **val:** 14, 30, 31, 33, 34, 35, 36, 47
  - **test:** 2, 3, 20, 21, 22, 39, 45
- Faisal is starting a new chat; the next one resumes at Step 3.3.
- **Next step:** Step 3.3, build the split folders and `data.yaml`, and check that no group or template crosses sets and that tiers and valve % match the numbers above.

## 2026-11-16 — Stage 3: Step 3.3 — Split lists, data.yaml and leak check
- **What we did:** added a `split` command (`uv run python -m pid_kks split`, code in `pid_kks/split.py`, split lists in `config.SPLIT`). It writes `data/train.txt`, `val.txt`, `test.txt` (one tile image path per line) and `data/data.yaml` (where the lists are + the 2 class names), and checks the split.
- **Why:** YOLO needs to know which tiles belong to which set. The split decided in 3.2 only existed in history.md.
- **Decisions (by Faisal):** option A, list files instead of copying tiles into train/val/test folders (no duplicate data, and a split change only rewrites 3 small files). Rejected B (copied folders): a second copy of 1900 tiles that can go out of date. All 1900 kept tiles are used for now, including the 769 empty (negative) tiles; how many negatives to train on is decided in Stage 4.1.
- **Assumptions:**
  1. Every drawing is in exactly one set → **held** (50 drawings, no duplicates, none missing).
  2. No hard group or template family crosses sets → **held** (checked against both the `group`/`template` columns of drawings.csv and `config.GROUPS`). The check was also tested on a deliberately broken split (42 → test, 23 → val, 1 in two sets): it reported every problem.
  3. Numbers match Step 3.2 → **held, with one small correction.** At first train showed 1767 boxes instead of 1769: drawings.csv holds the *raw* counts, while the training labels include the task 8 fix (2 merged boxes → 4). The script now counts from the training labels → 1769. The train valve share is **52.1%**, not 53% as written in 3.2 (rounding slip in 3.2; no effect on the decision).
  4. Every tile has its label, and YOLO can read the dataset → **held.** Ultralytics 8.4.215 installed; it loaded `data.yaml` and found exactly our numbers for train and val (0 corrupt). The test set was not loaded by YOLO.
- **Results:**

  | split | drawings | tiles | with tags | empty | boxes (sheets) | box instances in tiles | valve % | tiers H/M/L |
  |---|---|---|---|---|---|---|---|---|
  | train | 35 | 1363 | 810 | 553 | 1769 | 3967 | 52% | 6/17/12 |
  | val | 8 | 294 | 187 | 107 | 402 | 878 | 47% | 2/3/3 |
  | test | 7 | 243 | 134 | 109 | 406 | 911 | 52% | 2/3/2 |

  "Box instances in tiles" is larger than the sheet boxes because tiles overlap, so a tag near a tile edge appears in 2–4 tiles.
- **What we learned:** a split can be built without copying any images. A leak check must be tested on a broken split to prove it really catches leaks. Always count from the labels the model will train on, not from an earlier table.
- **Next step:** Stage 4.1, choose the model size and training settings.

## 2026-11-18 — Stage 4: Step 4.1 — Model and training settings, 1-epoch test run
- **Concepts explained:** epoch (one pass over all 1363 training tiles), loss (how wrong the model still is on training tiles), pretrained weights / transfer learning (start from a model trained on COCO photos, which already knows edges and shapes), early stopping and overfitting (stop when val stops improving, so the model doesn't memorise the training tiles), augmentation (small random changes so the model sees more variety).
- **Decisions (by Faisal):**
  - Model **YOLO11s** (pretrained). Rejected: 11n (likely misses small/crowded tags), 11m (slower, more overfitting risk on little data; try later if s is too weak), YOLO26s (newest but less proven; possible later comparison).
  - Augmentation: no flips, no rotation, scale 0.2 (default 0.5 would shrink 41 px tags to ~20 px), brightness 0.3, colour 0 (greyscale tiles), mosaic on (off for the last 10 epochs).
  - Keep **all 553 empty training tiles** (41%): they are full of lines and other symbols that look like tags, and teach the model what to ignore. Rejected for now: reduce to ~15%.
  - Fixed: imgsz 1024 (= tile size; the default 640 would shrink every tag), device mps, batch 8, 100 epochs with patience 20, 2 classes.
- **What we did:** settings in `config.TRAIN_SETTINGS`; new module `pid_kks/train.py`; command `train NAME [--epochs N]` (results in `runs/NAME/`, pretrained weights in `models/`; both git-ignored). Ran `train smoke --epochs 1`.
- **Assumptions:**
  1. Tags are big enough at 1024 → **held** (tag short side in tiles: median 118 px, 5th percentile 41 px, 0.2% below 32 px).
  2. The Mac GPU can train → **held** (MPS, Apple M4 Max).
  3. Batch 8 at 1024 fits in memory → **held** (10.6 GB of 38 GB).
  4. Augmentation gives realistic tiles → **held** (`runs/smoke/train_batch0.jpg`: text not mirrored, boxes on the tags, some tiles slightly zoomed out (grey border) or darkened (task 43 tile is white in the original, grey after the brightness change)). **Not yet seen:** mosaic, because with only 1 epoch it was already switched off (last 10 epochs). Check it in 4.2.
  5. Epoch time acceptable → **held** (2.1 min per epoch incl. val → at most ~3.5 h for 100 epochs; early stopping will likely end sooner).
  6. Pretrained weights help → not testable here; 493/499 weight blocks were transferred (the 6 that were not are the class outputs, which must be new for our 2 classes).
- **Results:** after 1 epoch on val: precision 0.40, recall 0.84, mAP50 0.45, mAP50-95 0.30. This is only a "the pipeline works" check, not a real result.
- **Correction:** the project venv runs **Python 3.14.4**, not 3.12 as written in the CLAUDE.md environment line (pyproject only requires ≥ 3.12). Everything works on 3.14; CLAUDE.md updated.
- **Next step:** Step 4.2, the real training run (`train baseline`), then read the loss curves.

## 2026-11-18 — Stage 4: Step 4.2 explained + cloud GPU preparation
- **Step 4.2 explained:** the baseline run (up to 100 epochs, early stopping, best.pt chosen on val). How to read the curves: the 3 losses (box, cls, dfl) on train and val; overfitting = train loss falls while val loss rises. New terms: precision (share of drawn boxes that are real tags), recall (share of real tags found), IoU (overlap of two boxes), mAP50 / mAP50-95.
- **Cloud GPU discussion:** on the Mac a full run takes ~1.5–3.5 h. A cloud GPU mainly saves waiting time (the model is not better), and pays off most in Stage 5 when we train many runs. The drawings are real client drawings (DEWA, Jebel Ali), so uploading needs permission.
- **Decisions (by Faisal):** Faisal is allowed to upload the drawings. Use the fastest GPU of the options discussed: **RunPod A100 80 GB**. Rejected: RTX 4090 (cheaper, a bit slower), Vast.ai (private hosts, not suitable for client drawings), Colab Pro (sessions can disconnect). The baseline will run on the A100 instead of the Mac.
- **What we did (preparation only, nothing rented yet):**
  - `train` now picks the GPU itself: NVIDIA (`device 0`) if present, otherwise the Mac (`mps`); new option `--batch` (bigger GPU → bigger batch).
  - `cloud_setup.sh`: installs the project on the cloud machine, rebuilds `data.yaml` for its folder (the file holds an absolute path), checks the GPU and runs a 1-epoch test.
  - `cloud_bundle.tar.gz` (67 MB, git-ignored): all git files + the 1900 tiles; the raw drawings are not included (not needed for training). Tested by unpacking it in a new folder: `split` rebuilt the lists and `data.yaml` with the same numbers, no problems.
- **Next step:** Faisal creates the RunPod account and an A100 pod; upload the bundle, run `cloud_setup.sh`, then the baseline.

## 2026-11-18 — Stage 4: Step 4.2 — RunPod A100 set up + GPU test, NaN problem found and fixed
- **What we did:** RunPod account (Faisal, Google sign-in, $10 credit). SSH key created on the Mac (`~/.ssh/id_ed25519`) and added in RunPod → Credentials → SSH Public Keys. Deployed 1× **A100 SXM 80 GB** (PyTorch template, 50 GB disk, $2.20/hr; Faisal confirmed). Uploaded the bundle over SSH (all 1900 tiles + labels arrived), ran `cloud_setup.sh` (torch 2.15 + CUDA 13.2, Python 3.12 on the pod).
- **Surprise:** the 1-epoch GPU test (batch 16) gave **val losses = NaN and all scores 0** (the Mac test gave mAP50 0.45). Train cls_loss also climbed during the epoch (10 → 14).
- **Diagnosis:** on NVIDIA GPUs Ultralytics uses **AMP (mixed precision)**: part of the maths in 16-bit numbers for speed. The Mac never uses it. Test with only that one change (`amp=False`): no NaN, val losses normal, mAP50 0.12 after 1 epoch. → AMP caused the NaN.
- **Fix:** `"amp": False` in `config.TRAIN_SETTINGS` (copied to the pod). Cost: ~10% slower (18.9 s vs 16.7 s per epoch).
- **Why 0.12 and not 0.45 after one epoch:** batch 16 makes 86 weight updates per epoch, batch 8 makes 171. After a single epoch the model has simply learned less; this says nothing about the final result.
- **Speed:** ~19 s per epoch on the A100 vs ~126 s on the Mac (~6.5× faster) → 100 epochs ≈ 32 min at most.
- **Next step:** Faisal decides to start the baseline run on the pod.

## 2026-11-18 — Stage 4: Step 4.2 — Baseline run (YOLO11s, A100)
- **What we did:** `train baseline --batch 16` on the RunPod A100 (amp off). Results downloaded to `runs/baseline/` (git-ignored; `weights/best.pt` = epoch 30). Pod stopped afterwards ($0/hr). Total RunPod cost so far: **$1.39** (balance $8.61). Note: the pod sat idle ~20 min after training because my progress monitor had a bug and never reported; next time check the pod directly.
- **Run:** early stopping ended it after **50 epochs in 11 min** (~13 s/epoch); best val score at **epoch 30**.
- **Val results (best.pt, 294 tiles / 878 tag instances):**

  | class | precision | recall | mAP50 | mAP50-95 |
  |---|---|---|---|---|
  | all | 0.971 | 0.971 | 0.980 | 0.972 |
  | Control Valve | 0.953 | 0.990 | 0.979 | 0.972 |
  | Instrument DCS | 0.989 | 0.951 | 0.981 | 0.973 |

- **Assumptions:**
  1. Run finishes without crash → **held**.
  2. Train losses fall → **held** (box 0.63 → 0.23, cls 2.3 → 0.24).
  3. No strong overfitting → **held**: val losses fall fast and then stay flat; they do not rise. Train loss keeps falling slowly after epoch 30 while val stays flat = the model has learned what it can from this data.
  4. Early stopping before 100 → **held** (stopped at 50).
  5. Both classes learned → **held** (both ~0.97 mAP50-95). Confusion matrix: 21 of 460 instruments were called "valve" and 4 of 418 valves were called "instrument" (~3% class mix-up). Instruments are missed a bit more (recall 0.95), valves get a few more false alarms (precision 0.95).
  6. Mosaic pictures look right → **held** (`train_batch0.jpg`: 4 tiles per picture, text not mirrored, boxes on the tags; tags cut at the mosaic seams get small partial boxes, which is normal).
  7. Clearly better than after 1 epoch → **held** (mAP50 0.98 vs 0.45).
- **Why these scores need care (not yet a final result):**
  - Very high scores are plausible: tag frames are printed, very regular shapes, and tiles keep full resolution.
  - But val was used to choose the best epoch, so it is slightly optimistic.
  - Val is scored per **tile**, not per whole drawing. The honest result needs tiled inference + merging on whole drawings (Stage 6).
  - The confusion matrix counts 656 "background" boxes (false alarms) at its low confidence cut-off; precision 0.97 is at the best cut-off. How many false alarms remain at the confidence we would really use must be checked by looking at val predictions (Stage 5).
- **Small fix:** the end message of `train` said "100 epoch(s) took" even when early stopping ended the run sooner; it now says "training finished in X min (max N epochs)".
- **Next step:** Stage 5, look at the real mistakes on val pictures, choose the confidence threshold, decide if any tuning is worth trying.

## 2026-11-18 — Stage 5: Step 5.1 — Mistakes on the val set
- **Concepts explained:** confidence threshold (low = fewer misses, more false alarms; high = the reverse), false positive / false negative, F1. Stage 5 plan: 5.1 mistakes, 5.2 threshold, 5.3 whole-drawing prediction scored on the val drawings, 5.4 tuning only if needed.
- **Decisions (by Faisal):** a **missed tag is worse** than a false alarm (lean to a lower threshold). Run Stage 5 on the Mac (prediction is fast and free).
- **What we did:** new module `pid_kks/evaluate.py` + command `mistakes [--conf C]`. It predicts every val tile once (saved in `runs/baseline/val_predictions.json`), matches predictions to labels (IoU ≥ 0.5), counts correct / mix-up / false alarm / missed at several thresholds, and draws one picture per mistake (`outputs/s5_1_fn.png`, `s5_1_fp.png`, `s5_1_mixup.png`; drawing code in `visualize.mistake_sheet`). Runs in ~8 s on the Mac.
- **Results (294 val tiles, 878 tag instances; tiles overlap, so one tag can count 2–4 times):**

  | conf | correct | mix-ups | false alarms | missed |
  |---|---|---|---|---|
  | 0.05 | 853 | 25 | 25 | 0 |
  | 0.10 | 853 | 25 | 15 | 0 |
  | 0.25 | 853 | 25 | 7 | 0 |
  | 0.50 | 853 | 25 | 2 | 0 |
  | 0.75 | 851 | 25 | 1 | 2 |

- **Assumptions:**
  1. Most of the 656 "false alarms" of the confusion matrix are low-confidence → **held**: only 25 at conf 0.05 and 7 at 0.25 (the matrix counts boxes down to a very low confidence).
  2. Mistakes fall into a few clear types → **held**, see below.
  3. Some "mistakes" are label errors → **held, strongly** (see mix-ups).
- **Missed tags:** **none** at any threshold up to 0.5.
- **Mix-ups (25 instances ≈ 10 different tags, all on drawings 33, 35, 36):** reading the codes with the README rule (equipment code `AA…` → Control Valve, anything else → Instrument DCS):
  - Drawings 35/36: tags like `MBV21 AA301`, `MBV31 AA306`, `MBV31 AA302`, `MBV25 AA252`, `MBV21 AA207`, `MBV24 AA281`, `MBV35 AA251` are **labelled Instrument DCS, the model says Control Valve** → by the rule the **label is wrong**, the model is right (≈ 8 tags).
  - Drawing 33: `MBA51 BB001` (a tank) is **labelled Control Valve, the model says Instrument** → by the rule the **label is wrong** (1 tag).
  - Drawing 35: `MBV23 AC` is labelled Instrument, the model says Valve → **real model mistake** (1 tag, 2 instances).
  - So of 25 mix-ups, about 23 are probably label errors and 2 are real model errors.
- **False alarms at 0.25 (7):**
  - 3 are **double boxes** on tags cut by the tile edge: the tag is found correctly (e.g. valve 0.92) and a weak second box of the *other* class (0.29–0.55) sits on the same spot. Cause: YOLO removes overlapping boxes per class only. Possible fix: class-agnostic NMS (keep only the strongest box, whatever its class).
  - 4 are real false alarms on non-tags: a nitrogen tank symbol "N₂" on drawing 33 (conf 0.89, plus its cut half in the next tile), a generator circle "G" on 36 (0.31), a cut symbol at a tile edge on 14 (0.29).
- **What we learned:** the model already reads the difference between AA and other codes quite well; YOLO alone was expected to struggle with this (handoff §1), but on val it gets it right except for 1 tag. The val score was pulled down by label errors, not by the model. Label errors of the same kind may also exist in train and test.
- **Next step:** Faisal checks the flagged labels, and decides how to handle possible label errors in train and test.

## 2026-11-18 — Stage 5: Step 5.1b — Label check in Label Studio (read only)
- **What we did (Faisal's request):** read the annotations of tasks 1–50 through Label Studio's API in Chrome (read only, nothing changed). Compared each annotation box with the automatic pre-annotation (`kks-tag-detector-v1`).
- **Results:**
  - Label Studio matches our export exactly (e.g. task 33: 33 boxes = 22 valve / 11 instrument; 35: 123 = 63 / 60; 36: 92 = 39 / 53).
  - **1902 of 2575 boxes (74%) are the automatic pre-annotation, unchanged** (`origin: prediction`). 673 boxes are manual: task 1 (60, redrawn), tasks 40, 42, 43, 44, 45 (606, re-detected), plus single fixes on 13 (3), 20 (2), 35 (2).
  - **On no task was any box's class changed** compared with the pre-annotation. The class of every box comes from the automatic rule (read the text, "starts with AA" → valve).
  - Tasks 33, 34, 36 are 100% automatic; task 35 has 2 manual boxes.
- **What this means:** the mix-ups found in 5.1 (AA tags labelled Instrument on 35/36, BB001 labelled Valve on 33) are errors of the automatic text rule that the review did not catch. Not a deliberate labelling choice. The same kind of error can be anywhere in the 42 automatically labelled drawings, in train, val and **test** (test drawings 2, 3, 20, 21, 22, 39 are automatic; 45 is manual).
- **Next step:** Faisal decides how to clean the labels (option A/B/C from 5.1).

## 2026-11-18 — Stage 5: Step 5.1c — Double-box fix + disagreement list (train + val)
- **Decisions (by Faisal):** option **A**: model-assisted label check on train + val, Faisal fixes in Label Studio, then retrain; test drawings (2, 3, 20, 21, 22, 39) checked by Faisal **without** the model's list, so the test stays independent. Turn on the double-box fix.
- **Double-box fix:** `config.PREDICT_SETTINGS` with `agnostic_nms=True` (on one spot keep only the strongest box, whatever its class). Val at conf 0.25: false alarms 7 → 4, nothing lost (still 853 correct, 0 missed).
- **What we did:** command `disagreements` (`evaluate.disagreements`): predicts all train + val tiles, moves every box back to whole-drawing coordinates (%), matches it to the Label Studio box, and merges the duplicates from overlapping tiles. Output: `outputs/s5_1c_disagreements.csv` (task, LS box id, label, model, conf, x%, y%) + pictures `s5_1c_class.png`, `s5_1c_missed.png`, `s5_1c_extra.png`. Runs in ~25 s.
- **Results:**
  - **Class differs: 20 tags** (train 10, val 10). Reading the codes: **18 are label errors** (AA tags labelled Instrument: 7 k7_47, 13 k13_1/11/12/20/21, 42 eFiwaqraPu, 50 k50_15, 35 k35_10/38/46/52/54, 36 k36_13/61/68; non-AA tags labelled Valve: 8 k8_80 BP001, 33 k33_2 BB001), **2 are model errors** (35 k35_41 "MBV23 AC"; 40 DDyN4OsAlA, tiny tag, probably AT003, to be confirmed).
  - **Label not found by the model: 0.**
  - **Model box without label: 14**, almost all real false alarms (tank/vessel symbols on 7 and 33, "NC" marks on 18 and 40, title block on 32, cut fragments on 4, 42, 43). One to look at: task 40 at x=68.8%, y=45.0% (tiny framed tag, maybe a BR pipe tag).
- **Caution:** on train the model has learned these labels, so some train errors may not be flagged.
- **Next step:** Faisal fixes the 18 labels in Label Studio (or lets Claude apply them through the API) and checks the test drawings himself; then rebuild labels and retrain.

## 2026-11-18 — Stage 5: Step 5.1d — 18 label fixes applied in Label Studio
- **What we did (Faisal's request):** Claude changed the class of the 18 boxes from Step 5.1c through the Label Studio API (in Chrome, Faisal's session). First a dry run checked that every box existed and had the expected old class (all OK). Then one PATCH per annotation, only the `rectanglelabels` of those boxes changed; all other boxes untouched.
  - → Control Valve (16): 7 k7_47; 13 k13_1, k13_11, k13_12, k13_20, k13_21; 35 k35_10, k35_38, k35_46, k35_52, k35_54; 36 k36_13, k36_61, k36_68; 42 eFiwaqraPu; 50 k50_15
  - → Instrument DCS (2): 8 k8_80 (BP001); 33 k33_2 (BB001)
  - Not changed (model was wrong): 35 k35_41 (MBV23 AC), 40 DDyN4OsAlA (AT003).
- **Check:** read back all 50 tasks: still 2575 boxes; exactly 17 boxes now differ from the original pre-annotation (= the 17 fixed boxes that have a pre-annotation), and task 42's hand-drawn box eFiwaqraPu is now Control Valve (task 42: 84 valve / 70 instrument, was 83 / 71).
- **Backup of the old state:** `annotations_full.json` (the original export, unchanged).
- **Still open:** Faisal's own check of the test drawings 2, 3, 20, 21, 22, 39. Our training data (`labels/`, `data/labels_2class`) does not have the fixes yet.

## 2026-11-18 — Stage 5: Step 5.1e — Test label check (no model), labels v2, data rebuilt
- **Faisal's request:** "check whatever is needed and tell me when we are ready for the next step".
- **Test label check, independent of the model:** new command `label-crops TASK ...` (`visualize.label_crops`) cuts every labelled tag of a drawing from the original image and groups the crops by label (`outputs/label_crops/`). Claude read every tag of the 6 automatic test drawings (2, 3, 20, 21, 22, 39) against the AA rule. **No model output was used**, so the test set stays independent.
  - Clean: 2, 3, 20, 22.
  - **5 errors**, all AA tags labelled Instrument: task 21 k21_31 (MBU46 AA151), k21_55 (MBU41 AA314), k21_61 (MBU41 AA324), k21_67 (MBU41 AA151); task 39 k39_22 (11SAM30 AA007). Confirmed on a second crop of exactly those boxes.
  - Applied in Label Studio (same method as 5.1d: dry run, PATCH, read back). Label Studio now has **23 fixes** in total (18 train/val + 5 test).
- **Labels v2:** `annotations_v2.json` = original export + the 23 fixes. Checked against Label Studio with a fingerprint of all 50 tasks (class of every box in order + sum of coordinates): **identical**. `annotations_full.json` stays as the original.
- **Code:** `labels` now takes the class of each box from `config.LABEL_STUDIO_FIXED` (annotations_v2.json); coordinates stay those of the raw YOLO export. It checks that the raw label and the Label Studio box are the same box (same count, same order, same centre), otherwise it stops. (Checked first: the order is the same on all 50 drawings.)
- **Rebuilt** `prepare` + `split`. Before/after check: exactly **23 label lines changed, class only**; all 1900 tile images and `tiles_index.csv` byte-identical. Training classes now 1339 valve / 1238 instrument. Valve share: train 53%, val 49%, test 53%.
- **Baseline re-scored on val with the corrected labels** (conf 0.25, agnostic NMS): 876 correct / 2 mix-ups (MBV23 AC, one tag in two tiles) / 4 false alarms / **0 missed** → precision 0.993, recall 0.998. (The baseline was trained on the old labels; retraining on the fixed labels is next.)
- The old cached predictions (they held the old labels) were deleted; `cloud_bundle.tar.gz` rebuilt with the fixed labels and `annotations_v2.json`.
- **What we learned:** a model can be a good second reviewer of its own training labels, but for the test set the check must be done without it. 23 of 2575 boxes (0.9%) had the wrong class; all came from the automatic pre-annotation.
- **Next step:** retrain on the fixed labels (RunPod), then Step 5.2.

## 2026-11-18 — Stage 5: Step 5.1f — Retrained on the fixed labels (run `fixed`)
- **What we did (Faisal approved):** started the RunPod pod again. Its old A100 machine was taken, so RunPod migrated it to a new pod `8isql2k7ppr6dl` (same A100 SXM, $2.20/hr). Uploaded the rebuilt bundle, ran `split` + `train fixed --batch 16` (same settings as the baseline: YOLO11s, imgsz 1024, amp off, agnostic NMS only at prediction). Downloaded `runs/fixed/`, **stopped the pod** ($0/hr; both pods stopped). Cost ≈ **$0.46** (balance $8.03).
- **Run:** early stopping after 55 epochs (13.3 min incl. install), best epoch 35. Ultralytics val: P 1.000, R 1.000, mAP50 0.995, mAP50-95 0.987 (baseline: 0.971 / 0.971 / 0.980 / 0.972, but on the old labels).
- **Comparison on val with the fixed labels** (`mistakes --weights RUN`, agnostic NMS, 878 tag instances):

  | conf | baseline: correct / mix-up / false alarm / missed | fixed: correct / mix-up / false alarm / missed |
  |---|---|---|
  | 0.05 | 876 / 2 / 22 / 0 | 878 / 0 / 16 / 0 |
  | 0.10 | 876 / 2 / 12 / 0 | 878 / 0 / 3 / 0 |
  | 0.25 | 876 / 2 / 4 / 0 | 878 / 0 / 2 / 0 |
  | 0.50 | 876 / 2 / 1 / 0 | **878 / 0 / 0 / 0** |
  | 0.75 | 874 / 2 / 1 / 2 | 878 / 0 / 0 / 0 |

- **What we learned:** cleaning 0.9% of the labels removed the last mix-ups (also the `MBV23 AC` tag the baseline got wrong) and most false alarms (the N₂ tank is gone). From conf 0.5 to 0.75 the model is perfect on the val tiles.
- **Caution:** val is only 8 drawings, it was used for early stopping, and it is scored per tile. The honest numbers still need whole drawings (5.3) and the test set (Stage 6).
- **Code:** `mistakes` got `--weights RUN` (pictures now named `s5_1_<run>_<kind>.png`).
- **Next step:** Step 5.2, choose the confidence threshold (missed tag is worse).

## 2026-11-18 — Stage 5: Step 5.2 — Confidence threshold analysis (model `fixed`, val)
- **Concepts explained:** threshold (too high → missed tags, too low → false alarms), the "gap" / safe zone between the lowest confidence of a real tag and the highest confidence of a false alarm, precision-recall curve, F1. The threshold is chosen on val and then frozen for the test.
- **What we did:** command `threshold [--weights RUN]` (`evaluate.threshold`): uses the saved val predictions, prints the lowest confidences of real tags per class, the highest confidences of false alarms, the safe zone and a threshold table; picture `outputs/s5_2_confidences.png` (`visualize.confidence_plot`).
- **Results:** all 878 real tag instances found with the right class; lowest confidences: Control Valve 0.910, Instrument DCS 0.853. 66 false alarms, almost all < 0.10; highest 0.356, 0.254, 0.186. **Safe zone 0.356 .. 0.853.** F1 = 1.000 for thresholds 0.40–0.80; at 0.25: 0 missed, 2 false alarms; at 0.90: 2 missed.
- **Assumptions:** (1) clear gap between real tags and false alarms → **held** (wide, ~0.5). (2) both classes equally confident → **mostly held** (instruments a bit lower, 0.853 vs 0.910). (3) the gap will be smaller on new drawings → not testable on val; choose a round value with margin.
- **Options given to Faisal:** A 0.25 (recall first, recommended), B 0.40 (lowest F1-peak value, 0 false alarms on val), C 0.50 (middle of the safe zone).
- **Next step:** Faisal chooses the threshold, then Step 5.3 (whole-drawing prediction on the val drawings).

## 2026-11-18 — Stage 5: Steps 5.2 decision, 5.3 whole-drawing prediction, 5.4 skipped → ready for the test
- **Faisal's request:** take the recommended options and prepare everything up to the final test, then stop.
- **Decisions (recommended options, confirmed by Faisal):** threshold **0.25** (recall first; rejected 0.40 and 0.50, less margin for missed tags); final model **`fixed`**; agnostic NMS on. Frozen in `config.FINAL_CONF`, `config.FINAL_WEIGHTS`.
- **Refactor:** `tiling.rescaled_drawing(task)` is now shared by training and prediction, so prediction cuts exactly the same pixels. Checked by re-tiling everything: all 1900 tile images, all tile labels and `tiles_index.csv` byte-identical.
- **Step 5.3, whole-drawing prediction** (`pid_kks/predict.py`, command `drawings --split val`):
  - Cut the rescaled drawing into the training tiles (all tiles, also blank ones), predict each tile (conf 0.01 so mAP can be computed), move the boxes to the original drawing.
  - Merge duplicates from overlapping tiles: boxes that do not touch an inner tile edge go first (a tag is always fully inside at least one tile), then by confidence; a box is dropped if more than 50% of the smaller box lies inside an already kept box (`config.MERGE_OVERLAP`).
  - Score per drawing at the threshold (correct / mix-up / false alarm / missed), per tier, and COCO-style AP50 / AP50-95 per class (101 recall points). One picture per drawing in `outputs/s5_3_<split>/` (green correct, orange mix-up, red false alarm, magenta missed).
- **Result on the 8 val drawings (model `fixed`, threshold 0.25):** 402 tags → **402 correct, 0 mix-ups, 0 missed, 2 false alarms**; precision 0.995, recall 1.000; mAP50 1.000, mAP50-95 0.991 (valve 0.989, instrument 0.993). Per tier: high 215/215 (1 false alarm), medium 142/142 (1), low 45/45.
  - The 2 false alarms (both at tile edges): drawing 30, a rectangular equipment symbol (conf 0.36); drawing 36, a thin sliver of a cut tag next to `MBV31 AA151` that the merge rule did not absorb (overlap just under 50%). Not tuned further, to avoid fitting the merge rule to val.
- **Assumption "whole-drawing results ≈ per-tile results"** → **held** (per tile: 0 missed, 2 false alarms; whole drawings: the same).
- **Step 5.4 (tuning): skipped.** Val shows no weakness (0 missed, 0 mix-ups), so there is nothing to tune; extra runs would only fit val more.
- **Test guard:** `drawings --split test` refuses to run without `--final`, so the test set cannot be used by accident.
- **Ready for Stage 6:** one command, `uv run python -m pid_kks drawings --split test --final` (≈ 15 s on the Mac). It uses exactly the settings above, which are now frozen.

## 2026-11-18 — Stage 6: Final test (run once) + first look at the mistakes
- **What we did (Faisal: "run the final test on the Mac"):** `uv run python -m pid_kks drawings --split test --final` at commit `070ae10`, settings frozen (model `fixed`, threshold 0.25, agnostic NMS, whole-drawing tiling + merge, IoU 0.5). Ran once, 8 s on the Mac. Predictions saved in `runs/fixed/drawings_test.json`, pictures in `outputs/s5_3_test/`.
- **Official test result (7 drawings, 406 tags):**

  | task | tags | correct | mix-ups | false alarms | missed |
  |---|---|---|---|---|---|
  | 2 | 26 | 26 | 0 | 1 | 0 |
  | 3 | 68 | 68 | 0 | 0 | 0 |
  | 20 | 96 | 96 | 0 | 1 | 0 |
  | 21 | 71 | 71 | 0 | 1 | 0 |
  | 22 | 3 | 3 | 0 | 0 | 0 |
  | 39 | 46 | 33 | 0 | 14 | 13 |
  | 45 | 96 | 65 | 31 | 10 | 0 |
  | **all** | **406** | **362** | **31** | **27** | **13** |

  **Precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723** (valve AP50 0.906 / AP50-95 0.775; instrument 0.857 / 0.671). Per tier: high 161/192 correct (31 mix-ups, all on 45), medium 172/185 (13 missed, all on 39), low 29/29.
- **Surprise → stopped and analysed (diagnostics on the saved predictions; the official numbers above do not change):**
  - **5 of 7 drawings (2, 3, 20, 21, 22): 264/264 tags correct, 0 missed, 3 false alarms.** Same quality as val.
  - **Drawing 39 — box-size disagreement, not a detection failure.** All 46 tags are found with the right class (with a looser overlap rule, IoU 0.3: 46 correct, 0 missed, 1 false alarm). The labels cover only the top two rows of the frame (system + equipment code, median height 67 px); the model draws the whole frame including the location row "11UMB/11USA" (116 px). The README says a box covers the whole frame including the location row, so the **labels on 39 are too small**. The 33 "correct" ones only just pass IoU 0.5 (median 0.53). The 13 missed + 13 of the false alarms are the same tags counted twice.
  - **Drawing 45 — real model weakness: classes on very small tags.** All 96 tags are found (class-agnostic: 96/96, 0 missed), but **31 of 96 get the wrong class** (18 valve→instrument, 13 instrument→valve), e.g. `BP052` called valve, `AA352` called instrument. Its tags are **45 px** tall; the other Doosan sheets (40, 42, 43, 44, all in train) have 104–118 px. After rescaling, the text is too small to read reliably, so the class becomes a guess. The 10 false alarms are mostly framed `BRxxx` pipe tags (by convention not boxed) and small symbols.
  - **Why val did not show this:** val had no Doosan-style sheet (noted as a weak point of the split in Step 3.1) and no sheet with 39's label style.
- **What we learned:** finding tags generalises very well (on all 7 test drawings, every tag was found somewhere). The class is the weak part on drawings with tiny text, which supports the original plan (handoff §1): YOLO finds the frame, OCR reads the code and decides the class. And: a test set can reveal label problems that train/val did not show.
- **Rule kept:** the test set was used once; nothing is tuned on it. Any improvement must be measured on new drawings (e.g. the 25 unannotated ST sheets, tasks 51–75).
- **Next step:** Stage 7 with Faisal: decide how to report (official numbers + explained diagnostics) and what to do next (label convention on 39; OCR for the class; fresh test drawings).

## 2026-11-18 — Stage 7: Final evaluation and project close
- **Decision (by Faisal):** accept the result. A "perfect" score is not the goal; further gains would mostly fit these 50 drawings. Rejected for now: OCR for the class, higher resolution for small tags, relabelling drawing 39 (kept as future work).
- **Final model:** `runs/fixed/weights/best.pt` (YOLO11s, retrained on the 23 label fixes), threshold 0.25, agnostic NMS, whole-drawing tiling + merge (`drawings` command).
- **Official result (test, used once):** precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723 (406 tags, 7 drawings). These numbers are reported as they are; the diagnostics explain them but do not replace them.
- **Validation (whole drawings):** precision 0.995, recall 1.000, mAP50 1.000, mAP50-95 0.991.
- **Known limits:**
  1. Detection is reliable: on all 7 test drawings every tag frame was found.
  2. The class is unreliable on very small tags (~45 px, drawing 45: 31 of 96 wrong).
  3. Drawing 39's labels cover only 2 of the 3 frame rows, while the README convention (and the model) use the whole frame, so its score is pulled down by the box-size difference.
  4. Tested on 7 drawings from one plant; other drawing styles (e.g. the ST sheets) are untested.
  5. Use with a person checking the output.
- **Future work:** OCR on each found tag to decide the class from the KKS code (the original plan in the handoff notes); keep small-tag drawings at higher resolution; one clear box rule checked across all labels; a fresh test set (e.g. ST sheets 51–75 once labelled).
- **Cost:** RunPod total ≈ $1.97 of $10 (balance $8.03); both pods stopped.
- **Files:** `PORTFOLIO_SUMMARY.md` (portfolio text in Faisal's style).
- **What we learned overall:** the data (grouping, split, labels) mattered more than any training setting; a model can help find its own label errors, but the test labels must be checked without it; a test set used once shows weaknesses that validation cannot.
