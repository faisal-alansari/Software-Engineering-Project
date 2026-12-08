# P&ID KKS Tag Review — Implementation

A local web application for the company's gas-turbine (GT) P&IDs: fine-tuned YOLO11s finds KKS tag frames, RapidOCR (PP-OCRv5 mobile) reads their codes, and an engineer reviews and exports an annotated PDF and CSV. Every detection starts **Include**; the user can choose **Exclude**, correct a code or hide a false box. There are no equipment-selection rules. ST drawings are out of scope.

Blue means Control Valve (`AA…`); pink means Instrument DCS (all other tag classes, including equipment such as pumps). The detector supplies the class; OCR does not change it. See the [implementation report](Implementation_Report.md) and [core guide below](#core-guide).

## Contents

- [Install and configure](#install-and-configure)
- [Run](#run)
- [Verify without confidential files](#verify-without-confidential-files)
- [Troubleshooting](#troubleshooting)
- [Core guide](#core-guide)
- [Training guide](#training-guide)
- [Evaluation guide](#evaluation-guide)
- [Package map](#package-map)

## Install and configure

Requires [uv](https://docs.astral.sh/uv/), Python 3.12 or newer, and local PostgreSQL for the supervised demo. From the extracted package root:

```bash
uv sync
cp .env.example .env
```

Keep `.env` private. The supplied example selects `postgresql://localhost/pid_scope`.

### Database

On the Mac running the application, install PostgreSQL 18 if needed, start it and create the database once:

```bash
brew install postgresql@18
export PATH="$(brew --prefix postgresql@18)/bin:$PATH"
brew services start postgresql@18
createdb pid_scope
```

If `pid_scope` already exists, skip `createdb`. The app creates its tables on startup. These commands run on the machine where the app will be used; the submission contains no database.

For a quick single-user check without PostgreSQL, leave `DATABASE_URL=` empty in `.env` and use the direct Uvicorn command below. This explicitly selects a local SQLite file in `data/web/`; `run_local.sh` requires local PostgreSQL.

### The model file

**No company drawings or model weights are included.** To process drawings, an authorised person must separately provide the fine-tuned model at `training/runs/fixed/weights/best.pt`, or set `[detector] weights` in [config/settings.toml](config/settings.toml) to its private location. An absolute path outside the submission is supported. Without it the website starts, tests run, and uploads fail with a clear missing-model message.

RapidOCR may download its pretrained models on first use. Prepare them before an offline demonstration. The detector forces Ultralytics offline mode before import, disabling its connectivity check and telemetry. Detection and OCR inference run locally; no cloud inference API or API key is used. Initial dependency/model downloads require internet access.

## Run

```bash
uv run uvicorn pid_scope.web.app:create_app --factory
```

Open [localhost:8000](http://localhost:8000). Upload an authorised GT PDF, PNG or JPG, wait for **In review**, correct or exclude tags, check for missed tags, approve and export. Historical processing times were about 5–6 seconds per drawing on my Mac; dense drawings take longer. The package cannot repeat private-model inference without the excluded inputs.

After database setup, `bash run_local.sh` checks the local PostgreSQL connection and starts the site on this Mac only. It does not install or start PostgreSQL or create the database.

For classmates on the same trusted Wi-Fi, set `ACCESS_CODE` and `SESSION_SECRET` in `.env`, then run:

```bash
bash run_local.sh --lan
```

LAN mode refuses to start without both settings. Create a session secret with `uv run python -c "import secrets; print(secrets.token_hex(32))"`. Classmates open `http://<this Mac's IP>:8000`. Inference and storage stay on the Mac; authorised browsers receive drawing previews and exported files over the local network. Plain HTTP is intended for a supervised trusted network, as documented in report Section 2.2.4.

## Verify without confidential files

```bash
uv run pytest
uv run ruff check
uv run python -m evaluation.rescore_yolo
```

The submission suite has 55 cases: 53 pass without private inputs and 2 explicitly skip. Tests use isolated SQLite databases; the end-to-end workflow substitutes both inference engines but runs real rendering, tiling, OCR cropping/parsing, review and export. The optional detector comparison requires the model, all validation images and MPS. See [report Section 5 and Appendix A](Implementation_Report.md#5-testing-and-evaluation) for the results and original evidence.

| Folder | Coverage |
|---|---|
| `tests/core/` | Training/core preparation and settings, optional saved-run parity, KKS parsing, PDF marks, rotation and CSV |
| `tests/web/` | Upload rejection, processing/failure/retry, review and approval, export, access and session isolation, end-to-end workflow |
| `tests/performance/` | Six simulated users on generated A1 pages using SQLite and a blocked processing stand-in; optional real-core blank-page timing |

The saved predictions rescore without drawings or weights: test precision 0.862, recall 0.892, mAP50 0.881, mAP50–95 0.723. Class-independent recall is 96.8% at IoU ≥ 0.5. OCR completeness on validation was 399/404 detections (98.8%); this is not an exact-text accuracy score.

## Troubleshooting

| Problem | Action |
|---|---|
| Model file not found | Supply authorised weights at the configured private location, then press Retry. |
| First drawing is slow | Detector/OCR load on first use; OCR may need a first-use download. |
| Empty KKS code | Type or correct it on the review screen. |
| Upload rejected | PDF/PNG/JPG only; up to 20 MB and 10 PDF pages; one upload at a time per session. |
| Database connection refused | Start local PostgreSQL, create the database and check `DATABASE_URL`. |
| Classmates cannot connect | Use `--lan` with both access settings; check firewall and Wi-Fi client isolation. |
| Port 8000 in use | Stop the conflicting server or use the direct Uvicorn command with `--port 8001`. |

## Core guide

How the core turns a drawing into results, step by step. Each step is one file in `src/pid_scope/core/`. Start with `pipeline.py`: `process_page()` processes an already rendered page (prepare for detection → find tags → read tags). `process_file()` first loads an image or renders PDF pages; the web upload path also calls `load_pages()` before the worker.

**Current stage (19 Nov 2026):** a fine-tuned YOLO11s model finds the KKS tag frames on GT drawings, OCR reads the code in each one, every tag starts as Include, and the user excludes what is not wanted before export. There are no selection criteria. The [training guide](#training-guide) explains the model workflow.

### The steps

| # | Step | File | What it decides, and why |
|---|---|---|---|
| 1 | Prepare the page | `prepare_image.py` | Turns an image or each PDF page into a picture (PDF at 300 DPI, long side capped at 20,000 px for the few huge pages). For the detector, the page is made greyscale and shrunk so its short side is 3,508 px (A3 at 300 DPI), never enlarged: the drawings were scanned at very different resolutions, and this brings tags to a similar size. Tile positions are evenly spaced 1,024 px tiles with at least 256 px overlap, so every tag (at most 207 px) is whole in at least one tile. **These rules repeat the training code exactly**; `tests/core/test_same_as_training.py` checks it. |
| 2 | Find the tag frames | `detect_tags.py` | Ultralytics is imported in offline mode (no connectivity check, telemetry or automatic dependency installation). The local YOLO model finds tags in every tile. On one spot it keeps only the strongest box, whatever its class, so one tag does not get two boxes. Boxes are moved back to page pixels. Overlapping tiles see a tag near their shared strip 2–4 times; whole boxes win over boxes cut by a tile edge, then the more confident one, and a box mostly inside a kept box is dropped. Boxes are collected down to confidence 0.01, merged, and only then cut at 0.25: training scored the model this way. 0.25 was chosen from the validation tile analysis because a missed tag is worse than an extra box the user can exclude. Each item has a class (Control Valve = KKS code `AA…`, Instrument DCS = every other tag) and a confidence. |
| 3 | Read the KKS code | `read_tags.py` | Cuts each tag out with a small margin, brings it to 48–160 px height, and reads its text lines with RapidOCR (PP-OCRv5 mobile). Lines get roles by pattern: system code (`MBV21`, `11MBL10`) then equipment code (`AA421`, `CP503`); letters and digits OCR confuses (O/0, I/1, S/5, B/8) are corrected by position. The tag is "system equipment". If a part is missing, the tag stays empty for the user to type. Sideways tags are read again turned by 90°. The text does not change the class. |
| 4 | Mark and export (after the user approves) | `marking_export.py` | Called by the website after approval. Writes a copy of the original page as PDF with one mark around the **tag frame** of every Include item, blue for valve tags and pink for instrument tags (colours in `[export]` of `config/settings.toml`), plus one CSV of all items (file name, page, type, tag, final status). Pixel boxes are turned into PDF points by comparing the page image's width with the page's width, and the page's stored rotation is respected, so marks land on the right place. A PNG/JPG upload becomes a one-page PDF of the same size. The uploaded file is never changed. |

Every found tag starts as **Include** (`INITIAL_STATUS` in `pipeline.py`). The user can set Exclude, type or correct the tag, or mark a box as "not a tag" (a false detection).

### Supporting files

| File | Role |
|---|---|
| `models.py` | The data shapes all steps share: `Box`, `Item`, `FinalItem`, `Settings`, `ReadResult`. |
| `src/pid_scope/config.py` | Loads `config/settings.toml` and the website's environment values from `.env`. |

### Settings that change behaviour

All in `config/settings.toml`: `pdf_dpi`, `max_page_px` (step 1); `[detector]` model file, `confidence`, `collect_confidence`, `agnostic_nms`, `target_short_side`, `tile_size`, `tile_overlap`, `merge_overlap`, `edge_px`, `batch_size` (steps 1–2; the size and tile values must match the training settings); `[ocr]` `enabled`, `padding`, `min_height_px`, `max_height_px` (step 3); `[export]` colours, line width, padding (step 4).

Paths in the step table are under `src/pid_scope/core/`; other file references are relative to the package root. The core never imports the website. The website calls the core and handles sessions, persistence and review. The original design and changes are documented in report Section 2.


## Training guide

The final detector is **YOLO11s**, run `fixed`, confidence 0.25, with class-agnostic NMS. I labelled and checked all 50 company GT drawings in Label Studio and trained the final model on a RunPod A100 GPU. The deployed detector and OCR run locally on my Mac.

The split is 35 training, 8 validation and 7 test drawings. Raw class IDs 4 and 15 map to class 0 (Control Valve) and class 1 (Instrument DCS). A label covers the whole closed KKS frame; unframed pipe tags are excluded. Related pages, redraws and repeated hydraulic templates stay together. The frozen groups and split are in [training/pid_kks/config.py](training/pid_kks/config.py). Report Section 4.2 explains the label corrections, training decisions and threshold; Section 5 reports the results and limitations.

### Training files

All paths in this table are relative to `training/`.

| Path | Purpose |
|---|---|
| `pid_kks/` | Data checks, label remap, preparation, split, training and evaluation source |
| `labels/`, `classes.txt`, `notes.json`, `task_to_image.tsv` | Original numeric YOLO export, class mapping and filename lookup |
| `annotations_full.json`, `annotations_v2.json` | Original/corrected annotation results; non-label personal metadata removed |
| `data/labels_2class/`, `data/classes_2class.txt` | Derived labels and final two class names |
| `data/drawings.csv`, `data/tiles_index.csv`, `data/train.txt`, `data/val.txt`, `data/test.txt` | Data description, tiling provenance and frozen split lists |

Company filenames/document IDs connect the numerical records. Images, tile images, generated inspection pictures, model weights and training run folders are excluded. The generated `training/data/data.yaml` is also absent; regenerate it for the machine used for an authorised reproduction. Paths in `evaluation/results/yolo_training_args.yaml` describe the original GPU machine and are historical evidence, not live configuration.

### Training commands

Install the environment with `uv sync` from the package root. The CLI is available without confidential inputs:

```bash
cd training
uv run python -m pid_kks --help
```

An authorised reproduction needs the 50 private images in `training/images/`, named according to `training/task_to_image.tsv`. From `training/`, rebuild the local inputs before optional training:

```bash
uv run python -m pid_kks table
uv run python -m pid_kks prepare
uv run python -m pid_kks split
uv run python -m pid_kks train reproduction --batch 16
```

The first three commands generate tables, labels, tiles and a machine-specific dataset YAML. Training downloads pretrained YOLO11s weights if absent and uses CUDA on an NVIDIA machine or MPS on the Mac. The command creates a new run named `reproduction`; the reported final run is `fixed`.

With the private final weights separately installed, run `uv run python -m pid_kks drawings --split val` from `training/` to evaluate validation. The test command is guarded by `--final`; the held-out set was used on 18 November 2026 and must not be used for tuning.

## Evaluation guide

`tests/` checks software behaviour. `evaluation/` contains the measured detection and OCR results and scripts for reproducing them. The [report](Implementation_Report.md) contains the metrics (Section 5), per-drawing results, evidence inventory and unresolved confusion-matrix provenance (Appendix A).

Run these commands from the package root:

```bash
uv run python -m evaluation.rescore_yolo     # saved predictions; no drawings or weights needed
uv run python -m evaluation.ocr_check        # needs private drawings and the final model
uv run pytest -s tests/performance           # web benchmark and optional core timing
```

If the preceding training commands left the terminal in `training/`, run `cd ..` first.

The original whole-drawing evaluation command is `drawings --split val|test` in `training/`. Preserve the held-out test split; do not run it again for tuning. OCR completeness is 399/404 detections (98.8%), with 402 validation labels and two false alarms; completeness is not exact-text accuracy. Visual observations do not replace the official IoU-based metrics. The web benchmark uses SQLite and a blocked processing stand-in; it does not measure concurrent real-model inference or PostgreSQL throughput.

## Package map

| Path | Content |
|---|---|
| [Implementation_Report.md](Implementation_Report.md) | Complete deliverable, all deviations, evaluation evidence inventory and submission contents |
| `src/pid_scope/core/` | Preparation, detection, OCR, marking/export and shared data objects |
| `src/pid_scope/web/` | FastAPI pages/routes, review, database, local files and one worker thread |
| `training/` | Training source, numeric labels, Label Studio exports and frozen split |
| `evaluation/` | Evaluation scripts and original numerical evidence |
| `tests/` | Automated core, website and performance tests |
| [config/settings.toml](config/settings.toml) | Application configuration |
| [docs/figures/architecture_as_built.svg](docs/figures/architecture_as_built.svg) | System architecture diagram, also shown in report Section 3.1 |
