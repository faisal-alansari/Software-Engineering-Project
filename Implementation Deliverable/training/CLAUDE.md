# CLAUDE.md — How we work in this project

This project trains a model to detect KKS tag frames on GT P&ID drawings (see `README.txt` and `HANDOFF_PID_KKS_GT.md` for the dataset details).

**The main goal is that Faisal learns and understands every step. A working model is the second goal.**

## 1. Never build everything at once

- Do NOT write the whole pipeline (or a whole training script) in one go.
- Work one small step at a time. Each step does one clear thing (e.g. "look at image sizes", "decide the split", "tile the images").
- After each step, stop and wait for Faisal before moving on.

## 2. Explain concepts, not syntax

- Explain **what** the step does and **why** we need it, as an idea.
- Faisal should know what each piece of code is for. Do NOT walk through it line by line or explain Python/library syntax unless Faisal asks.
- Use simple words and examples from this dataset (our drawings, our two classes, our tags).
- When a new ML term comes up (overfitting, IoU, mAP, augmentation, data leakage…), explain it briefly the first time.

## 3. The routine for every step

1. **What and why** — the concept behind the step, in plain words.
2. **Assumptions** — list the assumptions we are making, clearly and in a numbered list.
3. **How we check them** — say how each assumption will be tested (a count, a plot, a sample image, a metric).
4. **Faisal's input** — if there is a real choice (split ratio, tile size, model size, epochs…), give the options with a recommendation and let Faisal decide.
5. **Run** — write and run only the small piece of code needed for this step.
6. **Check** — show the result and say for each assumption: did it hold or not? If not, what does that mean and what should we do?
7. **Recap and pause** — one or two lines on what we learned, then wait for Faisal before the next step.

## 4. Stages of the project (each one gets its own steps)

1. **Understand the data** — images, sizes, labels, class counts, related pages.
2. **Prepare the data** — remap classes (4→0 Control Valve, 15→1 Instrument DCS), tiling of the large drawings.
3. **Split** — train / validation / test. Explain why each set exists. Related pages must stay in the same split (data leakage). Split by drawing: tiles are stored per drawing (`data/tiles/task_XX/`), so a drawing's tiles always move together.
4. **Train** — choose the model and settings, explain what happens during training (loss, epochs).
5. **Validate** — read the training curves, check for overfitting, tune settings using the validation set only.
6. **Test** — use the test set once, at the end, for the final honest result.
7. **Evaluate** — metrics (precision, recall, mAP), per-class results, and look at real mistakes on the drawings.

## 5. Rules

- Ask when something is unclear. Do not guess silently.
- If a result looks wrong or surprising, stop and discuss it with Faisal before continuing.
- Code lives in the `pid_kks/` package: settings in `config.py`, one module per concern, and one command per step in `__main__.py`. New steps get a new command, so each step can still be run and explained on its own. Run `uv run ruff format pid_kks && uv run ruff check pid_kks` before committing.
- Git: commit after each finished stage, or before a risky change, so we can go back.
- Never touch the test set before the final test step.

## 6. Project history (`history.md`)

- Keep a running log of the project in `history.md` in this folder.
- **Only append.** Never delete, rewrite or reorder older entries. If something earlier was wrong, add a new entry that corrects it.
- Add an entry after every step, decision, or important discussion. Do not wait until the end of the session.
- Each entry looks like this:

```
## YYYY-MM-DD — Stage N: <short step name>
- **What we did:** ...
- **Why:** ...
- **Assumptions:** ... → **Result:** held / did not hold (with the numbers or evidence)
- **Decisions (by Faisal):** ... (and the options that were rejected, with the reason)
- **Results / files created:** ...
- **What we learned:** ...
- **Next step:** ...
```

- Leave out any field that does not apply to the step.

## 7. Progress checklist — read this first in a new conversation

**How to resume:** read this checklist, then the latest entries at the bottom of `history.md`. Continue at the first unchecked item. Keep this checklist up to date: tick items and fill in "Current status" whenever a step is finished.

**Environment:** `uv` project in this folder (Python 3.14 venv, Pillow, numpy, ultralytics 8.4 + torch on the Mac GPU `mps`; ruff for code style). Git repo; restore point for Stages 1–2 is commit `f178c8c`. Commands: `uv run python -m pid_kks <command>` (`--help` lists them). Original data (`images/`, `labels/`, `annotations_full.json`) is never modified; box classes come from `annotations_v2.json` (Label Studio after 23 class fixes). Everything derived goes in `data/`, and pictures for checking go in `outputs/`. `images/`, `data/tiles/` and `outputs/` are git-ignored; rebuild with `table` + `prepare` (plus the picture commands).

### Stage 1 — Understand the data ✅
- [x] 1.1 Files and labels check (`inventory`)
- [x] 1.2 Image sizes and tag sizes (`sizes`)
- [x] 1.3 What the model would see if the whole sheet were shrunk (`tag-crops`)
- [x] 1.4 Drawing table, groups, copy check, label alignment (`table`, `pairs 1-27 ...`, `overview`) → `data/drawings.csv`

### Stage 2 — Prepare the data ✅ (done without pauses, at Faisal's request; decisions waiting for Faisal's review)
- [x] 2.1 + 2.1b Training labels: remap 4→0, 15→1, and split the two merged boxes on task 8 (`labels`) → `data/labels_2class/`
- [x] 2.2 Rescale rule: short side → 3508 px, never upscale (`scale-rules`)
- [x] 2.3 Tiling: 1024 px tiles, overlap ≥ 256, keep a cut tag if ≥ 60% is visible, otherwise whiten it (`tile`; `prepare` = `labels` + `tile`) → `data/tiles/`, `data/tiles_index.csv`
- [x] 2.4 Visual check of tiles (`tile-samples`)
- [x] Git initialised; step scripts merged into the `pid_kks/` package (output checked byte-identical)
- [ ] (not done, project closed) Faisal reviews the Stage 2 decisions (rescale rule, tile size and overlap, 60% rule, keeping negatives)
- [ ] (not done, project closed) Faisal fixes the two merged boxes of task 8 in Label Studio (optional, keeps the source clean)

### Stage 3 — Split ✅
- [x] 3.1 Explain train / val / test and data leakage
- [x] 3.2 Split decided: **C1** (see below and history.md). Background: Inputs: `data/drawings.csv` (columns `group` = hard groups that must stay together, `template` = soft group, `tier`, `family`) and the suggested split in `HANDOFF_PID_KKS_GT.md` §4. **That split has a leak:** 40 is in train, but 42/43 are in test (they share content). It also splits the hydraulic template family (23/24 val, the rest train).
- [x] 3.3 Split lists + `data.yaml` (`split`) → `data/train.txt`, `val.txt`, `test.txt`, `data/data.yaml`. No leaks; YOLO reads it (train 1363 tiles / val 294 / test 243).

### Stage 4 — Train ✅
- [x] 4.1 Settings decided (`config.TRAIN_SETTINGS`: YOLO11s, imgsz 1024, batch 8, 100 epochs / patience 20, no flips, scale 0.2, all empty tiles kept) + 1-epoch test run OK (`train smoke --epochs 1`, 2.1 min/epoch)
- [x] 4.2 Baseline (`train baseline --batch 16`, RunPod A100, amp off): stopped at epoch 50, best epoch 30, val mAP50 0.980 / mAP50-95 0.972 → `runs/baseline/weights/best.pt`
- [ ] (not done, project closed) 2-class vs single-class "KKS tag" + OCR comparison

### Stage 5 — Validate ✅ · Stage 6 — Test (once) ✅ · Stage 7 — Evaluate ✅
- [x] 5.1 Mistakes on val (`mistakes`): 0 missed, 25 mix-ups (≈23 look like label errors on drawings 33/35/36), 7 false alarms at conf 0.25 (3 are double boxes → class-agnostic NMS)
- [x] 5.1c Double-box fix on (`PREDICT_SETTINGS`, agnostic NMS); `disagreements` → 18 label errors on train+val (list in history.md)
- [x] 23 label fixes in Label Studio (18 train/val via `disagreements`, 5 test via `label-crops`, no model) → `annotations_v2.json` (= Label Studio) → `prepare` + `split` rebuilt (only 23 class changes)
- [x] Retrained on fixed labels → `runs/fixed/weights/best.pt` (epoch 35/55): val 878/878 correct, 0 missed, 0 false alarms at conf 0.5
- [x] 5.2 Threshold **0.25** (`threshold`; safe zone 0.356..0.853) → `config.FINAL_CONF`, model `config.FINAL_WEIGHTS = fixed`
- [x] 5.3 Whole-drawing prediction (`drawings --split val`, `pid_kks/predict.py`): 8 val drawings 402/402 correct, 0 missed, 2 false alarms, mAP50 1.000, mAP50-95 0.991
- [x] 5.4 Tuning skipped (no weakness on val)
- [x] Stage 7 final evaluation: result accepted by Faisal; limits and future work in history.md; `PORTFOLIO_SUMMARY.md` written
- [x] Stage 6 final test, ONCE (done 2026-11-18 at `070ae10`): P 0.862, R 0.892, mAP50 0.881, mAP50-95 0.723; 5/7 drawings perfect, 39 = labels too small (box convention), 45 = class mix-ups on 45-px tags. Was: `uv run python -m pid_kks drawings --split test --final` (settings frozen) → Stage 7: metrics per class / tier (printed by the same command), look at the pictures in `outputs/s5_3_test/`

### Current status
- **Project closed (2026-11-18).** Final model `runs/fixed/weights/best.pt`, threshold 0.25. Official test: P 0.862, R 0.892, mAP50 0.881, mAP50-95 0.723. Limits and future work: last entry of history.md. Portfolio text: `PORTFOLIO_SUMMARY.md`.
- **RunPod:** pods `8tiwu6ehsw10yr` and `8isql2k7ppr6dl` (A100 SXM), both **stopped** ($0/hr); balance $8.03. Starting an old pod may need a migration if its GPU is taken. To use again: start it (or deploy a new one), upload `cloud_bundle.tar.gz` over SSH (`ssh root@<ip> -p <port> -i ~/.ssh/id_ed25519`, shown on the pod's Connect tab), `bash cloud_setup.sh`. **Always stop the pod when done.**
- **If the project is reopened:** start from the future-work list (OCR for the class, higher resolution for small tags, one box rule, fresh test drawings). The old test set is used; never tune on it.
- **Open questions:** none (project closed).
