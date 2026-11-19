# Evaluation Evidence

How good the system is, measured on the company's GT drawings. `tests/` checks that the code works (pass/fail); this folder holds the measured results. **Numbers only**: no drawing images are stored here, because the drawings are confidential.

## Results

| File | What it shows |
|---|---|
| `results/yolo_rescore.txt` | Final YOLO model on the 8 validation and 7 test drawings (whole drawings, threshold 0.25): per drawing, per tier, per class, mAP. Recomputed from the saved predictions by `rescore_yolo.py`; identical to the official test run of 18 Nov 2026 |
| `results/yolo_drawings_val.json`, `results/yolo_drawings_test.json` | The saved predictions and labels (boxes in drawing pixels) behind those numbers |
| `results/yolo_training_epochs.csv`, `results/yolo_training_curves.png` | Training run `fixed` (YOLO11s, RunPod A100): losses and validation scores per epoch; early stopping at epoch 55, best epoch 35 |
| `results/yolo_training_args.yaml` | Every training setting of that run |
| `results/yolo_confusion_matrix_val_tiles.png`, `results/yolo_pr_curve_val_tiles.png` | Ultralytics' own validation plots (per tile) |
| `results/ocr_check_val.txt` | KKS reading on the 8 validation drawings: 399 of 404 tags read as a full code, and the 4 tags where code and class disagree |
| `results/tests_run.txt` | The full automated test run (54 tests) |
| `results/performance_run.txt` | 6 users on A1 drawings while a drawing is processing; whole core on an A1 page |
| `results/largest_drawings_run.txt` | Time and peak memory on the two largest company drawings |

## Main numbers

| Measure | Validation (8 drawings, 402 tags) | **Test (7 drawings, 406 tags, used once)** |
|---|---|---|
| Precision (right class needed) | 0.995 | **0.862** |
| Recall (right class needed) | 1.000 | **0.892** |
| mAP50 / mAP50-95 | 1.000 / 0.991 | **0.881 / 0.723** |
| Tags found, any class | 100% | 96.8% |
| Found boxes that are tags | 99.5% | 93.6% |
| Correct class of found tags | 100% | 92.1% |

KKS reading (validation): 98.8% of tags read as a full code; about 5 s per drawing for detection and reading together.

## Repeat the measurements

```bash
uv run python -m evaluation.rescore_yolo              # YOLO numbers from the saved predictions (no model needed)
uv run python -m evaluation.ocr_check                  # KKS reading (needs the drawings and the model file)
uv run pytest -s tests/performance                     # speed
```

The test set is never run again for tuning. The original whole-drawing evaluation command is `drawings --split val|test` in `training/` (see `training/README.md`).
