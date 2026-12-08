# Training: the KKS Tag Detector (YOLO11s)

How the model used by the system was made. It finds the KKS tag frames on the company's GT P&ID drawings and gives each one of two classes: **Control Valve** (KKS equipment code `AA…`) or **Instrument DCS** (every other tag frame).

The working rules for this folder (learning first, one step at a time) are in the main `CLAUDE.md`, section "Training part". Every step and decision is in the main `history.md` (entries marked **YOLO**, 16–18 November 2026).

## Result

Final model `runs/fixed/weights/best.pt` (YOLO11s, retrained after 23 label fixes), threshold 0.25, class-agnostic NMS, whole-drawing tiling and merging.

| | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| Validation, 8 drawings, 402 tags | 0.995 | 1.000 | 1.000 | 0.991 |
| **Test, 7 drawings, 406 tags (run once, 18 Nov 2026)** | **0.862** | **0.892** | **0.881** | **0.723** |

Every test tag was found. The losses come from drawing 39 (its labels cover only 2 of the 3 frame rows) and drawing 45 (tags about 45 px tall, where about a third got the wrong class). Details: `history.md`, YOLO Stage 6 and 7; summary in `PORTFOLIO_SUMMARY.md`.

## Files

| Path | What it is | In git? |
|---|---|---|
| `pid_kks/` | The code: one module per concern, one command per step | yes |
| `labels/`, `annotations_full.json`, `annotations_v2.json`, `classes.txt`, `task_to_image.tsv`, `notes.json` | Label Studio export (original), and the labels after the 23 class fixes (`annotations_v2.json`) | yes |
| `data/` | Derived: 2-class labels, drawing table, split lists, `data.yaml` | yes (tiles: no) |
| `images/` | The 50 company drawings (PNG) | **no** (confidential) |
| `data/tiles/`, `outputs/` | Rebuilt by `table` + `prepare`, and the picture commands | no |
| `models/`, `runs/` | Pretrained weights, training runs (the final model is `runs/fixed/weights/best.pt`) | no |
| `README.txt`, `HANDOFF_PID_KKS_GT.md` | Dataset notes and the hand-off written after labelling | yes |
| `cloud_setup.sh`, `cloud_bundle.tar.gz` | Setup for training on a RunPod GPU | script yes, bundle no |

## Commands

Run from this folder; the environment is the main project's (`uv sync` in the project folder).

```bash
uv run python -m pid_kks --help
```

Examples: `inventory`, `sizes`, `table`, `prepare` (labels + tiles), `split`, `train NAME [--epochs N] [--batch B]`, `mistakes --weights RUN`, `threshold`, `drawings --split val`. The test command `drawings --split test --final` refuses to run without `--final`; it was run once and must not be used for tuning.

## Cloud GPU (RunPod)

Training ran on a RunPod A100 (about 13 minutes and under $1 per run; total about $1.97). Pods `8tiwu6ehsw10yr` and `8isql2k7ppr6dl` are stopped. To train again: start a pod, upload `cloud_bundle.tar.gz` over SSH, run `bash cloud_setup.sh`. The existing bundle still carries the old standalone `pyproject.toml`; a new bundle must include the main project's `pyproject.toml` and `uv.lock`. Mixed precision is off (`amp=False`): it gave NaN losses on the A100. **Always stop the pod when done.**

## Known limits and future work

- The class is unreliable on very small tags (about 45 px).
- Drawing 39's labels follow a different box rule; one box rule should be checked across all labels.
- 2 pump tags on validation drawing 33 (`MBA51 AP001`, `AP002`) are still labelled as valves (found by the OCR test on 19 Nov 2026).
- GT drawings from one plant only; the ST drawings are out of scope.
