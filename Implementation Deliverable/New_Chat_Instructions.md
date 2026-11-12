# New Chat Instructions: Where We Are and What Comes Next

**Written:** Thursday 12 November 2026, end of Day 2 (of 5)
**Deadline:** Sunday 15 November 2026, 11:30 PM
**Read this file first.** It replaces the "where we stand" parts of `Implementation_Context.md` (written on 10 November, before any test). Full details of every decision and test are in `history.md`.

---

## 1. Decisions Made on 12 November

- **Synthetic drawings only.** The project uses only the 500 public synthetic drawings (`Public P&ID/Dataset PID/`, with `.graphml` answer keys). OPEN100 is out of scope.
- **Criteria adjusted to the synthetic drawings** (`equipment_selection_criteria_final.md`, all 7 points settled; changes listed in `criteria_final_change_list.md`, Section 4):
  1. Class from the symbol shape (read by Gemini); **kind inside the class from the tag prefix**, looked up in `config/tag_prefixes.csv`. If the two classes disagree → Review (S26). No KKS.
  2. Rules that cannot be tested on synthetic drawings (pumps, tanks, motors, boxes, …) stay in the policy, marked "Not tested on synthetic drawings".
  3. **Valves by shape only:** check valve → Exclude; all other valves → Include. Valve-function rules (drain, vent, bypass, instrument isolation) are not applied (random layouts).
  4. **Instruments by bubble type:** plain circle → Include (RO → Exclude); single line, double line, circle in square → Exclude; STA square and LG box → Review.
  5. **"General" items:** untagged → fitting → Exclude; tagged `OP-` / `CS-` → Review.
  6. Missing tag on a would-be Include item → Review; random tags are only names.
  7. **Marks go around the symbol**, not the tag block.
- **Shape matching by code was rejected**; the tag table won (tested on drawing 91).
- **Line tracing and all connection work removed** from the flow: no rule uses connections. Gemini is no longer asked for connections (same accuracy, about 9% cheaper). Connection targets removed from `config/targets.toml`.
- **Copy removal added:** the model sometimes reports one symbol twice (e.g. as a valve and as a fitting); one copy is kept.
- **Dropped:** "cheap model first, strong model for uncertain items". Uncertain items go to Review.
- **`Architecture_Report.md` will not be updated.** Differences are recorded in `history.md`. Proposed (not yet agreed): a short `Architecture_Deviations.md` listing each difference (architecture said / built / why / history date), to feed the report. Agree its contents with the owner first.

## 2. Rules for Working With the Owner

- **Discuss before writing.** For any document change, agree on the content in chat first, then write it.
- **The submitted architecture in `../Architecture Deliverable/` must never be edited.**
- **Do not change the scoring or the pass targets** (`config/targets.toml`) without the owner's decision.
- **`history.md`:** record every decision, experiment and result (rules in `CLAUDE.md`). Record the owner's decisions, not untaken suggestions.
- **Commit, merge or push only when the owner asks.** Ask before any test that costs money, and say the expected cost.
- **The API key** lives only in `.env` (ignored by git). Never show it in chat and never commit it.
- Write in short, plain English. Explain results simply.
- Code rules (core separate from website, one file per step, rule IDs in code, config in one place) are in `CLAUDE.md`.

## 3. Where the Project Stands

### 3.1 The core is complete (reading → decisions → export)

`src/pid_scope/core/`, start at `pipeline.py`; step-by-step guide in `docs/core_guide.md`.

| # | Step | File |
|---|---|---|
| 1 | Load PNG/JPG/PDF, resize to 75%, cut into 1,024 px tiles (160 px overlap) | `prepare_image.py` |
| 2 | Gemini 3.8 Flash reads each tile: class, box, tag | `read_drawing.py`, `prompts/read_drawing.md`, `model_adapter.py` |
| 3 | Join the tiles | `merge_items.py` |
| 4 | Boxes back to page size | `pipeline.py` |
| 5 | Remove copies of the same symbol | `remove_duplicates.py` |
| 6 | Criteria rules → Include / Exclude / Review, with rule IDs and a reason | `criteria_rules.py` |
| 7 | After the user approves: annotated PDF (marks around Include symbols) + CSV of all items + CSV of Include items | `marking_export.py` |

- `process_page()` / `process_file()` in `pipeline.py` run steps 1–6. Step 7 (`export_drawing()`) is called by the website after approval; it refuses while any item is Review.
- Data shapes: `models.py` (`Item`, `Decision`, `FinalItem`, `ReadResult`, …). Settings: `config/settings.toml` (including `[export]`), `config/models.toml` (Gemini only), `config/targets.toml`, `config/tag_prefixes.csv`.
- **50 automated tests pass** (`uv run pytest`).
- **Not built yet:** the whole website (`src/pid_scope/web/` is empty).

### 3.2 Results (synthetic drawings)

Reading, new prompt, drawings 111 and 412 (never used before):

| Measure | Result | Target |
|---|---|---|
| Symbols found | 99.5% | ≥ 85% |
| Found boxes that are real symbols | 93.0% | ≥ 85% |
| Correct class | 92.4% | ≥ 90% |
| Time per drawing | about 20 s | ≤ 180 s |
| Cost per drawing | about $0.068 | ≤ $0.10 |

Decisions (architecture metrics, G.4.2):

| Drawings | Correctly assisted (target ≥ 60%) | Real Include items Included | False Exclude | Review |
|---|---|---|---|---|
| 91 | 86.7% | 100% | 0 | 11.4% |
| 111 + 412 | 79.9% | 98.9% | 0 | 17.0% |

- **The truth labels** (`evaluation/labels/synthetic/91_kinds.csv`, `111_kinds.csv`, `412_kinds.csv`) were drafted from the tag table and corrected by eye. **The owner has not yet confirmed them** on the check sheets (91: `evaluation/results/20261112-195525_shape_test_gemini_boxes/check_sheet.png`; 111 and 412: `evaluation/results/20261112-201725_gemini38_flash_synthetic/*_check_sheet.png`).
- Export example (drawing 111): `evaluation/results/20261112-205118_export_example_111/`; 51 of 116 items marked, 0.8 s.
- Known remaining error: zigzag boxes and LG boxes with no readable tag are Excluded as fittings instead of going to Review.
- The false-Exclude cap (architecture OQ8) is still open; fix it before the final evaluation run.

### 3.3 Git

- **`main`**: everything up to the cleanup (commit `f39f669`). Local only: 9 commits ahead of GitHub, **not pushed**.
- **`marking-export`** (current branch): `main` + marking and export (commit `8144d9a`) + today's end-of-day documents. **Not merged into `main` yet.**
- Tag **`experiments-final`**: all experiment code before the cleanup (model ladder, connection methods, OPEN100 label sheets, shape matching). The report can point to it.
- `LLM-test-selection`, `open100-tests`, `open100-autofix`: old branches, kept for the record.

### 3.4 Money

About **$7.50 of the $10** OpenRouter credit has been used (about $2.5 left). Check the balance before larger runs. One drawing costs about $0.07.

## 4. Commands

```bash
uv run pytest
# Reading test (dry run = no cost):
uv run python -m evaluation.run_reading_test --model gemini38_flash --count 1 --dry-run
uv run python -m evaluation.run_reading_test --model gemini38_flash --pages 111,412
# Decisions scored from a saved reading run (no cost):
uv run python -m evaluation.run_decision_test --drawings 111 412 --run 20261112-203555_gemini38_flash_synthetic
# Draft truth labels and check sheets for new drawings (owner confirms):
uv run python -m evaluation.draft_kind_labels --drawings <numbers> --run <reading run folder>
```

## 5. Next Steps, in Order

### Step 1: Website (Day 3, Fri 13 Nov)
Upload (PNG/JPG/PDF) → background processing with job status → review screen (drawing with coloured boxes, item list, rule and reason per item, change any status, resolve Review) → approve (no Review left) → export (calls `export_drawing()`). Error handling (bad file, API failure or timeout, bad model output → controlled error or Review) and logging. The website uses the core; the core never uses the website. Check the requirements in `Architecture_Report.md` (FR-01 to FR-25), but keep the build simple for the deadline: agree the scope with the owner first.

### Step 2: Testing and evaluation (Day 4, Sat 14 Nov)
- Unit, integration, end-to-end, negative and performance tests.
- Final evaluation on **new** synthetic drawings (never used before): reading and decisions, false Excludes, Review rate, time and cost. Fix the false-Exclude cap first. New drawings need truth labels confirmed by the owner (`draft_kind_labels`).
- README, `.env.example`, locked dependencies (`uv.lock` exists). Updated architecture diagram of the system as built.

### Step 3: Report, video, submission (Day 5, Sun 15 Nov)
Implementation report (8–15 pages), proposal-to-implementation matrix, contribution and AI-usage declaration, demo video (5–10 min), final fresh-copy check. **Submit before 11:30 PM Sunday.** The report must explain the changes from the architecture: synthetic public drawings instead of company drawings, a cloud LLM (the architecture said no external AI, NFR-07), the adjusted criteria, no connections, the tag table instead of KKS, marks around the symbol, no strong-model escalation.

### Small open items
- Owner: confirm the check sheets for drawings 91, 111 and 412.
- Owner: decide on `Architecture_Deviations.md`.
- Owner: decide when to merge `marking-export` into `main` and whether to push.

## 6. Other Files

| File | Use |
|---|---|
| `Implementation_Checklist.md` | The 5-day plan, ticked to the end of Day 2. |
| `Implementation_Context.md` | Background from 10 Nov. Older; this file wins where they differ. |
| `equipment_selection_criteria_final.md` | The criteria, adjusted to the synthetic drawings. |
| `criteria_final_change_list.md` | Old rule IDs → new IDs, and Section 4: every synthetic adjustment. |
| `history.md` | Full decision log, including every test. |
| `docs/core_guide.md` | The core, step by step. |
| `Implementation_Deliverable_Rubric.md` | Grading rubric. |
| `Architecture_Report.md`, `project_proposal.md`, `doctor_feedback.md` | Base and reference copies (not updated). |
