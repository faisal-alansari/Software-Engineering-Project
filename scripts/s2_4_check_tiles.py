"""Step 2.4 — Look at sample tiles with their labels drawn, to check the tiling by eye.

Picks: tiles with clipped boxes (tag cut by the edge), tiles with whitened fragments,
the smallest-tag sheets (40, 45), a rotated sheet (32) and an empty tile (negative).
Blue = Control Valve (0), red = Instrument DCS (1).
"""
import csv
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
idx = [r for r in csv.DictReader(open(ROOT / "data" / "tiles_index.csv")) if r["kept"] == "1"]
random.seed(0)
pick = (random.sample([r for r in idx if int(r["clipped"]) > 0], 3)
        + random.sample([r for r in idx if int(r["whitened"]) > 0 and int(r["boxes"]) > 0], 2)
        + [max((r for r in idx if r["task"] == t), key=lambda r: int(r["boxes"])) for t in ("40", "45", "32")]
        + random.sample([r for r in idx if r["boxes"] == "0"], 1))
COLOR = {"0": (0, 90, 255), "1": (230, 0, 120)}
font = ImageFont.load_default(size=26)
S = 512
sheet = Image.new("RGB", (3 * S, 3 * S), "white")
for k, r in enumerate(pick):
    d = ROOT / "data" / "tiles" / f"task_{int(r['task']):02d}"
    im = Image.open(d / "images" / f"{r['tile']}.png").convert("RGB")
    dr = ImageDraw.Draw(im)
    for l in (d / "labels" / f"{r['tile']}.txt").read_text().splitlines():
        c, xc, yc, w, h = l.split()
        xc, yc, w, h = (float(v) * 1024 for v in (xc, yc, w, h))
        dr.rectangle([xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2], outline=COLOR[c], width=4)
    dr.rectangle([0, 0, 1023, 1023], outline=(0, 160, 0), width=4)
    dr.text((10, 8), f"{r['tile']}  boxes={r['boxes']} clipped={r['clipped']} whitened={r['whitened']}", fill=(0, 140, 0), font=font)
    sheet.paste(im.resize((S, S), Image.LANCZOS), ((k % 3) * S, (k // 3) * S))
sheet.save(ROOT / "outputs" / "s2_4_tile_samples.png")
print("saved")
