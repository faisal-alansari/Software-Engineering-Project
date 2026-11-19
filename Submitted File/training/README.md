# Training the KKS Tag Detector

The final detector is **YOLO11s**, run `fixed`, confidence 0.25, class-agnostic NMS. It detects KKS tag frames: Control Valve (`AA…`) and Instrument DCS (all other frames). The runtime and training prepare images identically; the core is explained in [the core guide](../docs/core_guide.md).

## Data and decisions

Fifty company GT drawings were labelled in Label Studio. The original export has **2,575 boxes**. Splitting two boxes that each enclosed two tags produces **2,577 derived boxes**. Later, 23 class errors were corrected: 18 in training/validation and 5 in independently checked test labels. These are class changes, not new boxes. The original and corrected annotation exports retain their complete result arrays; personal annotator/draft metadata has been removed for submission.

Raw class IDs 4 and 15 map to final IDs 0 and 1. A box covers the whole closed KKS frame; unframed pipe tags are excluded. Related pages, redraws and repeated hydraulic templates stay together. The final split in [pid_kks/config.py](pid_kks/config.py) is 35 training, 8 validation and 7 test drawings. It supersedes the early split suggestion that would have separated drawing 40 from related drawings 42/43.

The first training used imperfect labels. Model disagreements helped identify training/validation label errors; test labels were checked without model predictions. Retraining used batch 16, 1,024 px inputs, mixed precision off after NaN losses, and early stopping at epoch 55 (best epoch 35). The validation **tile** threshold analysis found a gap between true-tag and false-alarm confidence; 0.25 was selected for recall. Whole-drawing scoring merges overlapping tiles before applying that threshold. Training on RunPod A100 was a historical, owner-approved exception (about $1.97 total); running the application requires no cloud service.

| Whole-drawing result | Precision | Recall | mAP50 | mAP50–95 |
|---|---|---|---|---|
| Validation, 8 drawings, 402 labels | 0.995 | 1.000 | 1.000 | 0.991 |
| Test, 7 drawings, 406 labels, used once on 18 Nov 2026 | 0.862 | 0.892 | 0.881 | 0.723 |

At IoU ≥ 0.5, class-independent test recall is 96.8%. Post-test visual inspection reported every tag present, but drawing 39's partial-frame labels produced 13 scored misses; drawing 45 had 31 class mix-ups on small tags. Keep these observations separate from the official metrics. Two validation pump tags remain labelled as valves. See [evaluation evidence](../evaluation/README.md) and report Section 5.6.

## Included files

| Path | Purpose |
|---|---|
| `pid_kks/` | Data checks, label remap, preparation, split, training and evaluation source |
| `labels/`, `classes.txt`, `notes.json`, `task_to_image.tsv` | Original numeric YOLO export, class mapping and filename lookup |
| `annotations_full.json`, `annotations_v2.json` | Original/corrected annotation results; non-label personal metadata removed |
| `data/labels_2class/`, `data/classes_2class.txt` | Derived labels and final two class names |
| `data/drawings.csv`, `data/tiles_index.csv`, `data/train.txt`, `data/val.txt`, `data/test.txt` | Data description, tiling provenance and frozen split lists |

Company filenames/document IDs remain as keys connecting this numerical evidence. The images, tile images, generated inspection pictures, model weights and training run folders are deliberately absent. The generated `data/data.yaml` is also absent: it must be rebuilt for the machine running an authorised reproduction. Paths in archived `../evaluation/results/yolo_training_args.yaml` describe the historical GPU machine; they are not live configuration.

## Commands

Install the environment with `uv sync` from the package root. The CLI is available without confidential inputs:

```bash
cd training
uv run python -m pid_kks --help
```

An authorised reproduction needs the 50 private images in `training/images/` with the filenames from `task_to_image.tsv`. From `training/`, rebuild the local inputs before optional training:

```bash
uv run python -m pid_kks table
uv run python -m pid_kks prepare
uv run python -m pid_kks split
uv run python -m pid_kks train reproduction --batch 16
```

The first three commands generate tables, labels, tiles and a machine-specific dataset YAML. Training downloads pretrained YOLO11s weights if absent and uses CUDA on an NVIDIA machine or MPS on the Mac. It creates a new run; it does not replace the measured final model. No retraining was done during submission cleanup.

With the private final weights separately installed, `uv run python -m pid_kks drawings --split val` evaluates validation. The test command is guarded by `--final`; the held-out set was already used on 18 November and must not be used for tuning. To verify the submitted numbers without inference, run `uv run python -m evaluation.rescore_yolo` from the package root.
