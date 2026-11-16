"""Step 1.1 — Check that images and labels match and that labels look valid."""
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
images = {p.stem for p in (ROOT / "images").glob("*.png")}
labels = {p.stem for p in (ROOT / "labels").glob("*.txt")}

# Assumption 1: one label per image, same name
print("A1  images:", len(images), "| labels:", len(labels))
print("    images without label:", sorted(images - labels) or "none")
print("    labels without image:", sorted(labels - images) or "none")

class_counts = Counter()
bad_lines, out_of_range, empty_files = [], [], []
boxes_per_image = {}

for stem in sorted(labels):
    lines = (ROOT / "labels" / f"{stem}.txt").read_text().split("\n")
    lines = [l for l in lines if l.strip()]
    boxes_per_image[stem] = len(lines)
    if not lines:
        empty_files.append(stem)
    for line in lines:
        parts = line.split()
        if len(parts) != 5:                       # Assumption 2
            bad_lines.append((stem, line))
            continue
        class_counts[int(parts[0])] += 1          # Assumption 3
        if not all(0 <= float(v) <= 1 for v in parts[1:]):   # Assumption 4
            out_of_range.append((stem, line))

print("A2  lines without exactly 5 values:", len(bad_lines))
print("A3  boxes per class id:", dict(class_counts), "| total:", sum(class_counts.values()))
print("A4  boxes with coordinates outside 0-1:", len(out_of_range))
for s, l in out_of_range[:5]:
    print("     e.g.", s[:40], "->", l)
print("A5  empty label files:", empty_files or "none")

counts = sorted(boxes_per_image.values())
print("\nExtra: boxes per drawing  min", counts[0], "| median", counts[len(counts) // 2], "| max", counts[-1])
