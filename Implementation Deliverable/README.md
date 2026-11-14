# P&ID Equipment Scope — Implementation

AI-assisted identification of P&ID equipment for the VR scope.

> **Current stage:** the core reads a drawing with Gemini 3.8 Flash, applies the equipment-selection criteria (Include / Exclude / Review) and exports an approved drawing (annotated PDF + CSV file). The website lets a user upload a drawing, review and correct every item, approve it and download the export. Experiment code from model selection is kept in the git tag `experiments-final`.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```bash
uv sync
cp .env.example .env   # then put your OpenRouter key in .env
```

## Run the website

Settings are environment variables (see `.env.example`); limits are in `config/settings.toml` under `[web]`.

**Simplest (one computer, SQLite, no access code):**

```bash
uv run uvicorn pid_scope.web.app:create_app --factory --reload
```

Open http://localhost:8000, upload a PDF/PNG/JPG, wait for "In review", then open it. Each drawing costs about $0.07 of model credit.

**Same setup as the cloud (Docker, PostgreSQL):**

```bash
docker compose up --build
```

**Railway (cloud):** deploy this folder with the `Dockerfile` (one instance only: the background worker runs inside the app). Set these variables on the service: `OPENROUTER_API_KEY`, `DATABASE_URL` (Supabase connection string, "Session pooler"), `ACCESS_CODE`, `SESSION_SECRET`, `DATA_DIR=/data`, and mount a volume at `/data`. Health check path: `/health`.

## Run the tests (offline, no API calls)

```bash
uv run pytest
```

All tests are free: the model is replaced by a fake or the network call is faked.

| Folder | What it checks |
|---|---|
| `tests/core/` | Each core step: tiles, reply parsing, duplicate removal, criteria rules, marking and export, model errors (timeout, API down, bad key, unreadable reply) |
| `tests/web/` | Upload limits, background processing, review, approval gate, export, retry, session isolation, access code, and one end-to-end journey (`test_end_to_end.py`) |
| `tests/performance/` | 6 users at full drawing size while a drawing is processing (95% of actions under 3 s), and the core's own time per page. Add `-s` to see the measured times: `uv run pytest -s tests/performance` |
| `tests/evaluation/` | The answer-key reader and the metrics used by the evaluation |

## Run the evaluation

The public datasets must be in `Public P&ID/` (not in git). Settings are in `config/settings.toml`, models in `config/models.toml`, pass targets in `config/targets.toml`.

```bash
# Show what would be sent, without calling any model:
uv run python -m evaluation.run_reading_test --model gemini38_flash --count 1 --dry-run
# Reading test on chosen synthetic drawings (costs about $0.075 per drawing):
uv run python -m evaluation.run_reading_test --model gemini38_flash --pages 111,412
# Decisions (Include / Exclude / Review) scored from a saved reading run, no model calls:
uv run python -m evaluation.run_decision_test --drawings 111 412 --run <reading run folder>
# Draft the true kind labels and check sheets for new drawings (owner confirms them):
uv run python -m evaluation.draft_kind_labels --drawings 111 412 --run <reading run folder>
```

Results go to `evaluation/results/`: one folder per run, one row per reading run in `reading_summary.csv`. Truth labels for the decision test are in `evaluation/labels/synthetic/`.

**Final evaluation (reproduce, about $0.35):** 5 unseen drawings picked at random (seed 20261114):

```bash
uv run python -m evaluation.run_reading_test --model gemini38_flash --pages 35,130,294,311,489
uv run python -m evaluation.run_decision_test --drawings 35 130 294 311 489 --run <the new reading run folder>
```

The saved run is `evaluation/results/20261114-154920_gemini38_flash_synthetic/` (the decision test can be repeated on it for free). An example export of drawing 111 is in `evaluation/results/20261112-205118_export_example_111/`.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| A drawing shows **Failed: OPENROUTER_API_KEY is not set** | `.env` is missing or has no key. Copy `.env.example` to `.env`, add the key, restart the website, press **Retry**. |
| A drawing shows **Failed: The AI model could not read … parts** | The model service was down, timed out or refused the key (the message says which). Each call is already tried up to 3 times. Check the key and its credit on OpenRouter, then press **Retry**. |
| Upload rejected | Only PDF, PNG and JPG, up to 20 MB and 10 PDF pages (`[web]` in `config/settings.toml`), one upload at a time per user. |
| The website asks for an access code | `ACCESS_CODE` is set in the environment; enter that code. Leave it empty to run without one on your own computer. |
| `Address already in use` on start | Port 8000 is taken. Stop the other server or add `--port 8001`. |
| `docker compose up` hangs on "load metadata" | Docker Desktop's network is stuck. Quit and reopen Docker Desktop, then build again. |
| Evaluation says a drawing file is missing | The public drawings are not in git. Put the synthetic set in `Public P&ID/Dataset PID/` (`<number>.png` + `<number>.graphml`). Only 500 numbers exist, not every number up to 999. |

## Where things are

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The AI pipeline. Start at `pipeline.py`. Guide: `docs/core_guide.md` |
| `src/pid_scope/web/` | The website: `app.py` (set-up), `routes.py` (addresses), `drawings.py` (upload, status, delete), `review.py` (edits, approval, export), `worker.py` (background processing), `db.py` (tables), `files.py` (file storage), `templates/`, `static/` |
| `config/` | Settings, model, pass targets, tag prefix table |
| `prompts/` | Prompt texts |
| `docs/` | `core_guide.md` (the core step by step) and `figures/architecture_as_built.svg` (the system as built) |
| `evaluation/` | Reading and decision tests against the public answer keys |
| `tests/` | Automated tests |
