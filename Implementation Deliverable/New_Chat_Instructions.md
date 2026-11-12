# New Chat Instructions: Where We Are and What Comes Next

**Written:** Thursday 12 November 2026 (Day 2 of 5)
**Deadline:** Sunday 15 November 2026, 11:30 PM
**Read this file first.** It replaces the "where we stand" parts of `Implementation_Context.md`, which was written on 10 November, before any test was run.

---

## 1. The Newest Decision (12 Nov): Synthetic Drawings Only

The owner has emailed the doctor: the project will **depend only on the synthetic drawings** (`Public P&ID/Dataset PID/`, 500 drawings with `.graphml` answer keys).

What this changes:
- **OPEN100 is no longer part of the plan.** It was meant for the Include/Exclude decision tests, but those tests will now be done on synthetic drawings. The OPEN100 work (label sheets, autofix run) stays in the history as a record but is not continued.
- **The final criteria (`equipment_selection_criteria_final.md`) must be adjusted to fit the synthetic drawings.** This is the **first next step** (Section 6, Step 1).
- The Include/Exclude answer key will have to come from the owner labelling some synthetic drawings with the adjusted criteria, because the `.graphml` files have no Include/Exclude labels.

## 2. Rules for Working With the Owner

- **Discuss before writing.** For any document change (criteria, report, plan), agree on the content in chat first, one section at a time, then write it.
- **The submitted architecture in `../Architecture Deliverable/` must never be edited.** `Architecture_Report.md` in this folder is a copy and a **starting base**. It changes only after a passed test and the owner's decision.
- **Do not change the scoring or the pass targets** (`config/targets.toml`) without the owner's decision.
- **`history.md`:** record every decision, experiment and result (rules in `CLAUDE.md`). Record the owner's decisions, not untaken suggestions.
- **Commit or push only when the owner asks.** Ask before any test that costs money, and say the expected cost.
- **The API key** lives only in `.env` (ignored by git). The owner pastes it there. Never show it in chat and never commit it.
- Write in short, plain English. Explain results simply.
- Code rules (core separate from website, one file per step, rule IDs in code, config in one place) are in `CLAUDE.md`.

## 3. Where the Project Stands

### 3.1 Done
- **Day 1 (model selection) is done.** All tests ran through OpenRouter (one API key, `.env`) and were scored against the synthetic answer keys.
- **Selected setup (Decided):**
  - **Finding symbols:** **Gemini 3.8 Flash** (`google/gemini-3.8-flash`, low reasoning). The page is resized to 75% of its size (7,168 → 5,376 px wide), cut into 1,024 px tiles with 160 px overlap, and the tiles are read in parallel. Duplicates from the overlaps are merged.
  - **Connections:** **code line tracing (no AI)**. It follows horizontal and vertical lines between the symbol boxes. It replaced the earlier Opus 5.5 selection, because it was far better and free.
- Cheaper models (Qwen 3.5 Flash, GPT-6 Luna, Qwen3-VL 30B) failed. Sonnet 5.5 and Opus 5.5 were tested and are not used.

### 3.2 Results on synthetic drawings (5 test drawings: 91, 9, 431, 66, 189)

| Measure | Result | Target |
|---|---|---|
| Symbols found | 98% | ≥ 85% |
| Symbol boxes correct | 95% | ≥ 85% |
| Correct class | 96% | ≥ 90% |
| Connections found | 84% | ≥ 70% |
| Connections correct | 89% | ≥ 70% |
| Time per drawing | about 18 s | ≤ 180 s |
| Cost per drawing | about $0.07 | ≤ $0.10 |

**All targets pass on synthetic drawings.** (OPEN100 real drawings were weaker, but they are now out of scope.)

### 3.3 Branches (nothing pushed except `main` and `beginning-of-implementation-rubric`)
- **`LLM-test-selection` (current base, Decided 12 Nov):** the setup selected on synthetic drawings (fixed 75% page size), before any OPEN100 work. The pipeline code is the same as commit `07573c8`; the tip `6db75fa` only adds OPEN100 label sheets and notes. 21 automated tests pass.
- `open100-tests` and `open100-autofix`: OPEN100 work, kept for the record but **not used**. The autofix branch scored slightly higher on synthetic when re-scored (symbols 99% / 95%, connections 85% / 92%), but the owner chose to return to the selection setup.
### 3.4 Money
- About **$7.21 of the $10** OpenRouter credit has been used (about $2.8 left). Check the balance before larger runs.

## 4. What the Synthetic Drawings Contain (Facts for the Criteria Work)

Counted over all 500 answer keys:
- **Symbol classes:** valve (28,262), general (17,600), instrumentation (11,979), arrow (1,657). Also line points that are not symbols: connector and crossing.
- **No pumps, no tanks, no inlet/outlet** in any of the 500 drawings.
- The answer key does **not** split valves into manual, actuated, relief or check, and gives no Include/Exclude.
- Each connection has a line type: **solid** (242,117) or **non-solid** (10,409, dashed lines such as signal lines). This could help rules about instrument-only lines.
- Tags are **random** (e.g. `AV-22738`, `ZLC 618`). The drawing notes say all data is randomly generated. There is **no KKS**. Tag letters look ISA-style.
- The answer-key boxes are around the **symbols**, not the tag text.

## 5. Code Map (`src/pid_scope/core/`, start at `pipeline.py`)

| File | Step |
|---|---|
| `pipeline.py` | Main flow: resize → tiles → read in parallel → merge → back to page size |
| `prepare_image.py` | Load PNG/JPG/PDF, resize, tiles, ink mask |
| `read_drawing.py` + `prompts/read_drawing.md` | Gemini reads each tile: class, box, tag |
| `model_adapter.py` | One way to call any model via OpenRouter; box formats; JSON parsing |
| `merge_items.py` | Remove overlap duplicates from neighbouring tiles |
| `trace_lines.py` | Connections by code (selected) |
| `connections.py` + `prompts/read_connections.md` | Connections by model (superseded, kept for the record) |
| `models.py` | Data shapes (Box, Item, ReadResult) |

Also:
- `config/`: `settings.toml` (sizes, tiles, paths), `models.toml`, `targets.toml`.
- `evaluation/`: `run_reading_test.py`, `run_connection_test.py --method code`, `answer_key.py`, `metrics.py`, `make_label_sheet.py` (numbered label sheets, built for OPEN100), and `results/` (summary CSVs).
- `docs/core_guide.md` explains the core steps. Keep it updated.
- **Not built yet:** `criteria_rules.py` (rules engine), escalation, `marking_export.py`, and the whole website (`web/`).

Commands:
```bash
uv run pytest
uv run python -m evaluation.run_reading_test --model gemini38_flash --count 1 --dry-run
```

## 6. Next Steps, in Order

### Step 1: Adjust the final criteria to the synthetic drawings (NEW, first)
Discuss each point with the owner, then edit `equipment_selection_criteria_final.md` and record the changes in `criteria_final_change_list.md` and `history.md`. Points to settle:
1. **Type identification:** "KKS first" cannot work (no KKS). Replace with **symbol shape first, then tag letters (ISA-style)**, then Review.
2. **Rules that cannot be tested on synthetic drawings** (pumps, tanks, vessels and other major equipment, motors, boxes, supplier boundaries): keep them as policy but mark them as not tested, or remove them? Owner decides.
3. **Valve rules:** the answer key has only "valve". Can the valve kind (actuated, relief, check, manual, drain/vent, bypass, instrument isolation) be seen from the synthetic symbols and tags? Look at a few drawings with the owner first.
4. **Instrument rules:** which bubbles are physical devices (Include) and which are logic or alarm (Exclude)? The tag letters (e.g. `ZLC`) may decide this. Also, can the solid / non-solid line type help (signal lines)?
5. **"General" items** (17,600 of them): what are they in the synthetic drawings (flanges, reducers, fittings…) and what status do they get?
6. **Missing or random tags:** all tags are random. Decide what "missing tag → Review" (S25) means here.
7. **Marking:** switch from "around the tag block" (K03) to **around the symbol**? The answer-key boxes are symbol boxes, so symbol marking can be checked directly.

### Step 2: Build the Include/Exclude answer key
- The owner labels a few synthetic drawings (for example the 5 test drawings) with the adjusted criteria. `make_label_sheet.py` may be reused to make numbered sheets.

### Step 3: Rules engine (Day 2–3)
- `criteria_rules.py`: the adjusted S-rules in code, each rule with its ID. The model gives facts; the code decides Include/Exclude/Review.
- Test it against the owner's labels. Record accuracy, false Excludes, Review rate, time and cost.
- If the model must give extra facts (valve kind, actuator, tag letters), update the prompt and re-check the reading targets.

### Step 4: Marking and export
- `marking_export.py`: marks on the drawing for final Include items (rules K01–K06, adjusted), plus CSV export.

### Step 5: Website (Day 3)
- Upload → background processing → review screen (change any status, resolve Review, approve) → export. Error handling (bad file, API failure/timeout, bad model output → Review), logging.

### Step 6: Testing, README, diagram (Day 4)
- Unit, integration, end-to-end, negative and performance tests. Full evaluation on synthetic drawings.
- README, `.env.example`, locked dependencies. Updated architecture diagram of the system as built.

### Step 7: Report, video, submission (Day 5)
- Implementation report (8–15 pages), proposal-to-implementation matrix, contribution and AI-usage declaration, demo video (5–10 min), final fresh-copy check. **Submit before 11:30 PM Sunday.**
- The report must explain the changes from the architecture, including: **synthetic public drawings instead of company drawings**, a **cloud LLM** (the architecture said no external AI and no drawing leaving the host, NFR-07), code line tracing, and the adjusted criteria.

## 7. Other Files

| File | Use |
|---|---|
| `Implementation_Checklist.md` | The 5-day plan. Its OPEN100 items are replaced by synthetic ones (this file). |
| `Implementation_Context.md` | Background from 10 Nov (criteria summary, dataset notes, early ideas). Older; this file wins where they differ. |
| `equipment_selection_criteria_final.md` | The criteria (S01–S27, P01–P09, K01–K06). To be adjusted in Step 1. |
| `criteria_final_change_list.md` | Old R-IDs → new S-IDs, and where the old rules were used. |
| `history.md` | Full decision log, including every model test (11–12 Nov). |
| `Implementation_Deliverable_Rubric.md` | Grading rubric. |
| `Architecture_Report.md`, `project_proposal.md`, `doctor_feedback.md` | Base and reference copies. |
