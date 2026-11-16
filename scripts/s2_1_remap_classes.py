"""Step 2.1 — Remap class ids 4 -> 0 (Control Valve) and 15 -> 1 (Instrument DCS).

Writes new label files to data/labels_2class/; the original labels/ folder is never modified.
"""
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "labels", ROOT / "data" / "labels_2class"
DST.mkdir(parents=True, exist_ok=True)
REMAP = {"4": "0", "15": "1"}

before, after = Counter(), Counter()
for f in sorted(SRC.glob("*.txt")):
    out = []
    for line in f.read_text().splitlines():
        if line.strip():
            c, *rest = line.split()
            before[c] += 1
            out.append(" ".join([REMAP[c], *rest]))      # KeyError here would mean an unexpected class id
            after[REMAP[c]] += 1
    (DST / f.name).write_text("\n".join(out) + "\n")
(ROOT / "data" / "classes_2class.txt").write_text("Control Valve\nInstrument DCS\n")
print("before:", dict(before), "| after:", dict(after), "| files:", len(list(DST.glob('*.txt'))))
