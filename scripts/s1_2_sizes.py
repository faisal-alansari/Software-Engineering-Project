"""Step 1.2 — Image sizes, tag sizes in pixels, and what tags shrink to if the whole drawing is resized."""
import struct
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent


def png_size(path):
    # A PNG stores width and height in its header (bytes 16-24), so no image library is needed.
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def pct(values, p):
    s = sorted(values)
    return s[int(p / 100 * (len(s) - 1))]


task_of = {}
for line in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]:
    tid, name = line.split("\t")
    task_of[Path(name).stem] = int(tid)

rows = []          # one row per drawing
all_w, all_h = [], []
for img in sorted((ROOT / "images").glob("*.png")):
    W, H = png_size(img)
    ws, hs = [], []
    for line in (ROOT / "labels" / f"{img.stem}.txt").read_text().split("\n"):
        if line.strip():
            _, _, _, w, h = map(float, line.split())
            ws.append(w * W)
            hs.append(h * H)
    all_w += ws
    all_h += hs
    rows.append((task_of.get(img.stem), W, H, len(ws), median(ws), median(hs)))

rows.sort()
print("task |  width x height | boxes | median tag w x h (px)")
for t, W, H, n, mw, mh in rows:
    flag = "  <- portrait" if H > W else ""
    print(f"{t:4} | {W:6} x {H:6}  | {n:5} | {mw:5.0f} x {mh:4.0f}{flag}")

widths = [r[1] for r in rows]
print("\nA1  drawing width  min", min(widths), "| median", median(widths), "| max", max(widths))
print("A2  portrait drawings (tasks):", [r[0] for r in rows if r[2] > r[1]])

# A3: shrink the whole drawing so its long side = 640 or 1280, then measure the tag's short side
for target in (640, 1280):
    small = []
    for t, W, H, n, mw, mh in rows:
        scale = target / max(W, H)
        small += [min(mw, mh) * scale] * n
    under10 = sum(v < 10 for v in small) / len(small) * 100
    print(f"A3  whole drawing -> {target}px: tag short side median {median(small):.1f}px | {under10:.0f}% of tags under 10px")

# A4: are tags the same size everywhere?
print("A4  tag width  (px)  p5", round(pct(all_w, 5)), "| median", round(median(all_w)), "| p95", round(pct(all_w, 95)), "| max", round(max(all_w)))
print("    tag height (px)  p5", round(pct(all_h, 5)), "| median", round(median(all_h)), "| p95", round(pct(all_h, 95)), "| max", round(max(all_h)))
med_per_drawing = [r[4] for r in rows]
print("    median tag width per drawing ranges", round(min(med_per_drawing)), "to", round(max(med_per_drawing)), "px")
