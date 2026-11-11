# OPEN100 Include/Exclude Labels

These labels are the answer key for the Include/Exclude test. They are filled in by the project owner, using `equipment_selection_criteria_final.md`.

## Files per drawing

| File | What it is |
|---|---|
| `<n>_numbered.png` | The drawing, with every symbol in a red box and a number |
| `<n>_labels.csv` | One row per number. **Fill in `status`** (and `rule`/`note` if useful) |
| `<n>_numbers_to_nodes.csv` | Links each number to the answer-key graph. Do not edit |

## How to fill in `<n>_labels.csv`

Open the PNG and the CSV side by side (the CSV opens in Excel or Numbers). For each number:

| Column | What to write |
|---|---|
| `status` | **Include**, **Exclude** or **Review**, per the final criteria |
| `rule` | Optional: the rule ID that decides it (e.g. `S04`, `S12`, `S19`) |
| `note` | Optional: anything unclear, e.g. "might be a drain valve" |

The other columns are already filled: `class` is the answer key's symbol type (`valve`, `instrumentation`, `pump`, `tank`, `general`, `inlet/outlet`), and `x`, `y` is the symbol's centre in pixels.

Notes:
- `inlet/outlet` symbols are off-page connector boxes, i.e. drawing information (S01).
- `general` covers many things: flanges, caps, nozzles, reference hexagons, and also large equipment such as the reactor vessel or steam generator. Judge each one by what it actually is.
- These drawings use ISA tags, not KKS. Use the tag letters (e.g. PT, TE, TCV, PSV) for the type.
- If the answer key missed a symbol you consider equipment, add a row at the end with the next number and describe it in `note`.
