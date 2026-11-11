# Core Guide

How the core turns a drawing into results, step by step. Each step is one file in `src/pid_scope/core/`. Start with `pipeline.py`: it calls the reading steps in order.

**Current stage:** model selection. Symbol reading (Gemini 3.8 Flash) and connection finding (code line tracing) exist. The criteria rules, marking and export are still to come.

## The steps

| # | Step | File | What it decides, and why |
|---|---|---|---|
| 1 | Prepare the image | `prepare_image.py` | Turns an image or each PDF page into a picture. Shrinks it by `scale` (75%), then cuts it into overlapping tiles. Smaller tiles let the model see small symbols, and tiles are sent in parallel to save time. The overlap makes sure a symbol on a tile edge is seen whole at least once. |
| 2 | Read each tile | `read_drawing.py` | Asks the model which symbols it sees (class, a tight box around the symbol only, tag). The model only *reports*; it makes no Include/Exclude decision. A broken reply makes that tile count as failed, not the whole page. |
| 3 | Join the tiles | `merge_items.py` | Puts all tiles together. Two items of the same class with strongly overlapping boxes are one symbol seen twice. The larger box is kept, because the smaller one is usually cut off by a tile edge. |
| 4 | Back to page size | `pipeline.py` | Boxes are scaled back from the shrunken page to the original page pixels, so they line up with the real drawing. |
| 5 | Find connections | `trace_lines.py` | Code, not AI. Paints the found symbols out, keeps long horizontal and vertical line pieces, joins pieces at corners and T-junctions, keeps "+" crossings apart, bridges dashed lines, and collects the symbols touched by each line network. All symbols on one network are connected. Diagonal lines are not followed yet. |

`connections.py` holds the earlier model-based connection method (numbered symbols sent to a strong model). It was tested and replaced by `trace_lines.py`; see `history.md`.

## Supporting files

| File | Role |
|---|---|
| `model_adapter.py` | The only place that calls an LLM (through OpenRouter). It retries short outages, limits reply length, records time and cost, and converts each model family's box format into pixels. Changing the model is a config change, not a code change. |
| `models.py` | The data shapes all steps share: `Box`, `Item`, `Tile`, `ReadResult`, and so on. |
| `../config.py` | Loads `config/settings.toml`, `config/models.toml`, `config/targets.toml` and the API key from `.env`. |
| `prompts/read_drawing.md` | The instructions sent to the model for reading symbols. |

## Settings that change behaviour

In `config/settings.toml`: `scale`, `tile_size`, `tile_overlap` (step 1); `max_parallel_calls`, `request_timeout_seconds`, `max_output_tokens` (step 2); `merge_iou` (step 3). Line-tracing values (ink threshold, dash gap, and so on) are in `TraceSettings` in `trace_lines.py`.
