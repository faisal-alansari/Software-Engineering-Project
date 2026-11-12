# Core Guide

How the core turns a drawing into results, step by step. Each step is one file in `src/pid_scope/core/`. Start with `pipeline.py`: `process_page()` runs the whole flow for one page (read → remove copies → criteria).

**Current stage:** symbol reading (Gemini 3.8 Flash) and the criteria rules form the flow. Marking and export are still to come.

## The steps

| # | Step | File | What it decides, and why |
|---|---|---|---|
| 1 | Prepare the image | `prepare_image.py` | Turns an image or each PDF page into a picture. Shrinks it by `scale` (75%), then cuts it into overlapping tiles. Smaller tiles let the model see small symbols, and tiles are sent in parallel to save time. The overlap makes sure a symbol on a tile edge is seen whole at least once. |
| 2 | Read each tile | `read_drawing.py` | Asks the model which symbols it sees (class, a tight box around the symbol only, tag). The model only *reports*; it makes no Include/Exclude decision. A broken reply makes that tile count as failed, not the whole page. |
| 3 | Join the tiles | `merge_items.py` | Puts all tiles together. Two items of the same class with strongly overlapping boxes are one symbol seen twice. The larger box is kept, because the smaller one is usually cut off by a tile edge. |
| 4 | Back to page size | `pipeline.py` | Boxes are scaled back from the shrunken page to the original page pixels, so they line up with the real drawing. |
| (5) | Find connections — **not in the flow** | `trace_lines.py` | Not called by `process_page()` since 2026-11-12: on the synthetic drawings no criteria rule uses connections. Kept, with its tests and measured result, for the valve-function rules on real drawings. What it does: Code, not AI. Paints the found symbols out, keeps long horizontal and vertical line pieces, joins pieces at corners and T-junctions, keeps "+" crossings apart, bridges dashed lines, and collects the symbols touched by each line network. All symbols on one network are connected. Diagonal lines are not followed yet. |
| 5 | Remove copies | `remove_duplicates.py` | Code. The model sometimes reports one symbol twice: once per class (e.g. a relief valve also read as a fitting) or as a cut-off copy. Copies are found by box overlap (strong overlap needed across classes, so a fitting next to a valve is kept). The copy whose class agrees with its tag prefix is kept; otherwise the larger box. If two classes remain possible, the item is marked so the criteria send it to Review (S26). Added after the test on drawings 111 and 412, where copies caused the only false Exclude. |
| 6 | Apply the criteria | `criteria_rules.py` | Code, not AI. Gives every item Include, Exclude or Review, with the rule IDs from `equipment_selection_criteria_final.md` and a short reason. The class comes from the symbol shape (read by the model); the kind inside the class (valve kind, instrument bubble type) comes from the tag prefix, looked up in `config/tag_prefixes.csv`. If the two classes disagree, the item is Review (S26). Valves: check → Exclude, all others → Include. Instruments: by bubble type. Untagged small items are fittings → Exclude. Anything unclear → Review, never a guess. Read it side by side with the criteria file: the function `decide()` follows the decision sequence of criteria Section 5. |

`connections.py` holds the earlier model-based connection method (numbered symbols sent to a strong model). It was tested and replaced by `trace_lines.py`; see `history.md`.

## Supporting files

| File | Role |
|---|---|
| `model_adapter.py` | The only place that calls an LLM (through OpenRouter). It retries short outages, limits reply length, records time and cost, and converts each model family's box format into pixels. Changing the model is a config change, not a code change. |
| `models.py` | The data shapes all steps share: `Box`, `Item`, `Decision`, `Tile`, `ReadResult`, and so on. |
| `../config.py` | Loads `config/settings.toml`, `config/models.toml`, `config/targets.toml`, `config/tag_prefixes.csv` and the API key from `.env`. |
| `prompts/read_drawing.md` | The instructions sent to the model for reading symbols. |

## Settings that change behaviour

In `config/settings.toml`: `scale`, `tile_size`, `tile_overlap` (step 1); `max_parallel_calls`, `request_timeout_seconds`, `max_output_tokens` (step 2); `merge_iou` (step 3). Line-tracing values (ink threshold, dash gap, and so on) are in `TraceSettings` in `trace_lines.py`.
