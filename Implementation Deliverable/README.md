# P&ID Equipment Scope — Implementation

AI-assisted identification of P&ID equipment for the VR scope.

> **Current stage: model selection (branch `LLM-test-selection`).** Only the reading part of the core and the model test exist so far. The website and the criteria rules come later.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```bash
uv sync
cp .env.example .env   # then put your OpenRouter key in .env
```

## Run the tests (offline, no API calls)

```bash
uv run pytest
```

## Run the model reading test

The public datasets must be in `Public P&ID/` (not in git). Settings are in `config/settings.toml`, models in `config/models.toml`, pass targets in `config/targets.toml`.

```bash
# Show what would be sent, without calling any model:
uv run python -m evaluation.run_reading_test --model qwen35_flash --count 1 --dry-run
# Real test on 1 synthetic drawing:
uv run python -m evaluation.run_reading_test --model qwen35_flash --count 1
```

Results go to `evaluation/results/`: one folder per run (raw output and overlay images) and one row per run in `reading_summary.csv`.

## Where things are

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The AI pipeline. Start at `pipeline.py`. Guide: `docs/core_guide.md` |
| `src/pid_scope/web/` | The website (not built yet) |
| `config/` | Settings, models, pass targets |
| `prompts/` | Prompt texts |
| `evaluation/` | Model tests against the public answer keys |
| `tests/` | Automated tests |
