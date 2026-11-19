# P&ID KKS Tag Review — Implementation

A local web application for the company's gas-turbine (GT) P&IDs: fine-tuned YOLO11s finds KKS tag frames, RapidOCR (PP-OCRv5 mobile) reads their codes, and an engineer reviews and exports an annotated PDF and CSV. Every detection starts **Include**; the user can choose **Exclude**, correct a code or hide a false box. There are no equipment-selection rules. ST drawings are out of scope.

Blue means Control Valve (`AA…`); pink means Instrument DCS (all other tag classes, including equipment such as pumps). The detector supplies the class; OCR does not change it. See the [implementation report](Implementation_Report.md) and [core guide](docs/core_guide.md).

## Install and configure

Requires [uv](https://docs.astral.sh/uv/), Python 3.12 or newer, and local PostgreSQL for the supervised demo. From the extracted package root:

```bash
uv sync
cp .env.example .env
```

Keep `.env` private. The supplied example selects `postgresql://localhost/pid_scope`.

### Database

On the owner's Mac, install PostgreSQL 18 if needed, start it and create the database once:

```bash
brew install postgresql@18
export PATH="$(brew --prefix postgresql@18)/bin:$PATH"
brew services start postgresql@18
createdb pid_scope
```

If `pid_scope` already exists, skip `createdb`. The app creates its tables on startup. These commands run on the machine where the app will be used; the submission contains no database.

For a quick single-user check without PostgreSQL, leave `DATABASE_URL=` empty in `.env` and use the direct Uvicorn command below. This explicitly selects a local SQLite file in `data/web/`; `run_local.sh` requires local PostgreSQL.

### The model file

**No company drawings or model weights are included.** To process drawings, an authorised owner must separately provide the fine-tuned model at `training/runs/fixed/weights/best.pt`, or set `[detector] weights` in [config/settings.toml](config/settings.toml) to its private location. An absolute path outside the submission is supported. Without it the website starts, tests run, and uploads fail with a clear missing-model message.

RapidOCR may download its pretrained models on first use. Prepare them before an offline demonstration. The detector forces Ultralytics offline mode before import, disabling its connectivity check and telemetry. Detection and OCR inference run locally; no cloud inference API or API key is used. Initial dependency/model downloads require internet access.

## Run

```bash
uv run uvicorn pid_scope.web.app:create_app --factory
```

Open [localhost:8000](http://localhost:8000). Upload an authorised GT PDF, PNG or JPG, wait for **In review**, correct or exclude tags, check for missed tags, approve and export. Historical processing times were about 5–6 seconds per drawing on the owner's Mac; dense drawings take longer. The package cannot repeat private-model inference without the excluded inputs.

After database setup, `bash run_local.sh` checks the local PostgreSQL connection and starts the site on this Mac only. It does not install or start PostgreSQL or create the database.

For classmates on the same trusted Wi-Fi, set `ACCESS_CODE` and `SESSION_SECRET` in `.env`, then run:

```bash
bash run_local.sh --lan
```

LAN mode refuses to start without both settings. Create a session secret with `uv run python -c "import secrets; print(secrets.token_hex(32))"`. Classmates open `http://<this Mac's IP>:8000`. Inference and storage stay on the Mac; authorised browsers receive drawing previews and exported files over the local network. Plain HTTP is intended for a supervised trusted network, as declared in the architecture deviations.

## Verify without confidential files

```bash
uv run pytest
uv run ruff check
uv run python -m evaluation.rescore_yolo
```

The submission suite has 55 cases: 53 pass without private inputs and 2 explicitly skip. Tests use isolated SQLite databases; the end-to-end workflow substitutes both inference engines but runs real rendering, tiling, OCR cropping/parsing, review and export. The optional detector comparison requires the model, all validation images and MPS. See [current verification](evaluation/results/submission_verification.txt) and [evaluation evidence](evaluation/README.md).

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

## Package map

| Path | Content |
|---|---|
| `src/pid_scope/core/` | Preparation, detection, OCR, marking/export and shared data objects |
| `src/pid_scope/web/` | FastAPI pages/routes, review, database, local files and one worker thread |
| [training/README.md](training/README.md) | Training recipe, label provenance, frozen split and limitations |
| [docs/core_guide.md](docs/core_guide.md) | Core steps and settings |
| [Architecture_Deviations.md](Architecture_Deviations.md) | Original design, final implementation and reasons for changes |
| [SUBMISSION.md](SUBMISSION.md) | Required artifacts and exclusions |
