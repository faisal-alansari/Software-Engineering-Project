# P&ID Equipment Scope — Implementation

AI-assisted identification of P&ID equipment for the VR scope.

> **Current stage:** the core reads a drawing with Gemini 3.8 Flash, applies the equipment-selection criteria (Include / Exclude / Review) and exports an approved drawing (annotated PDF + CSV files). The website comes next. Experiment code from model selection is kept in the git tag `experiments-final`.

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

## Where things are

| Path | Content |
|---|---|
| `src/pid_scope/core/` | The AI pipeline. Start at `pipeline.py`. Guide: `docs/core_guide.md` |
| `src/pid_scope/web/` | The website (not built yet) |
| `config/` | Settings, model, pass targets, tag prefix table |
| `prompts/` | Prompt texts |
| `evaluation/` | Reading and decision tests against the public answer keys |
| `tests/` | Automated tests |
