# P&ID KKS Tag Review — Implementation

Finds the KKS tag frames on the company's gas-turbine (GT) P&ID drawings with a fine-tuned YOLO11s model, reads the KKS code inside each one, and lets a user review them, exclude what is not wanted, approve, and export an annotated PDF and a CSV file.

> **Current stage (19 Nov 2026):** every found tag starts as Include, coloured by class (blue = valve tag `AA…`, pink = every other tag). There are no selection criteria: the user excludes tags in the review screen. Everything runs locally on the owner's Mac (FastAPI, PostgreSQL). The earlier Gemini version is kept under the git tag `gemini-final`; how the model was trained is in `training/`.

## Setup

Requires [uv](https://docs.astral.sh/uv/), Python 3.12+ and, for the demo, PostgreSQL (Homebrew `postgresql@18`).

```bash
uv sync
cp .env.example .env
```

**The model file** is not in git (it is large and was trained on confidential drawings). Put it at `training/runs/fixed/weights/best.pt`, or change `[detector] weights` in `config/settings.toml`. The OCR models are downloaded automatically the first time a drawing is read.

**Database.** Without `DATABASE_URL` the website uses a SQLite file in `data/web/` (fine for one person). For the demo with several users, use local PostgreSQL:

```bash
brew services start postgresql@18
createdb pid_scope
```

and set `DATABASE_URL=postgresql://localhost/pid_scope` in `.env`.

## Run the website

```bash
uv run uvicorn pid_scope.web.app:create_app --factory
```

Open http://localhost:8000, upload a PDF/PNG/JPG, wait for "In review" (about 5 s per drawing), then open it.

Or start everything with one script (PostgreSQL service, database, website on all network addresses): `bash run_local.sh`.

**For classmates on the same Wi-Fi (presentation day):** start with `--host 0.0.0.0`, set `ACCESS_CODE` and `SESSION_SECRET` in `.env`, and give them `http://<this Mac's IP>:8000` (System Settings → Wi-Fi → Details shows the IP). Drawings never leave the Mac.

## Run the tests

```bash
uv run pytest
```

| Folder | What it checks |
|---|---|
| `tests/core/` | The core prepares drawings exactly as in training and finds the same tags as the scored validation run (`test_same_as_training.py`); KKS reading from OCR lines; marking and export (colours, rotated PDF pages, capped page size) |
| `tests/web/` | Upload limits, background processing, review, approval gate, export, retry, session isolation, access code, a missing model file, and one end-to-end journey (`test_end_to_end.py`) |
| `tests/performance/` | 6 users at A1 drawing size while a drawing is processing (95% of actions under 3 s), and the whole core on an A1 page. Add `-s` to see the times |

Tests that need the company drawings or the model file are skipped when those are missing.

## Model results

On 7 test drawings never used before (406 tags): precision 0.862, recall 0.892, mAP50 0.881; every tag was found. KKS reading on the 8 validation drawings: 399 of 404 tags read as a full code. All results, and the commands that repeat them, are in `evaluation/README.md`.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| A drawing shows **Failed: Model file not found** | Put the model file at the path in `config/settings.toml` (`[detector] weights`), then press **Retry**. |
| The first drawing is slow | The model and the OCR load on first use (a few seconds); later drawings take about 5 s. |
| A tag shows no KKS code | The OCR could not read a complete code (tiny or broken text). Type it in the review screen. |
| Upload rejected | Only PDF, PNG and JPG, up to 20 MB and 10 PDF pages (`[web]` in `config/settings.toml`), one upload at a time per user. |
| Classmates cannot open the site | Start with `--host 0.0.0.0`; check the Mac's firewall and that the Wi-Fi lets devices reach each other. |
| `connection refused` to the database | PostgreSQL is not running: `brew services start postgresql@18`. |
| `Address already in use` on start | Port 8000 is taken. Stop the other server or add `--port 8001`. |

## Where things are

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The pipeline. Start at `pipeline.py`. Guide: `docs/core_guide.md` |
| `src/pid_scope/web/` | The website: `app.py` (set-up), `routes.py` (addresses), `drawings.py` (upload, status, delete), `review.py` (edits, approval, export), `worker.py` (background processing), `db.py` (tables), `files.py` (file storage), `templates/`, `static/` |
| `training/` | How the YOLO model was made: data checks, labels, tiling, split, training, threshold, test |
| `config/settings.toml` | All settings: page images, detector, OCR, mark colours, website limits |
| `docs/` | `core_guide.md` (the core step by step) and `figures/` |
| `tests/` | Automated tests |
| `evaluation/` | Measured results (numbers only) and the scripts that repeat them |
| `history.md` | Every decision, experiment and result, including the YOLO training log |
| `run_local.sh` | Starts PostgreSQL and the website for the local demo |
| `SUBMISSION.md` | Where each item of the required submission package is |
