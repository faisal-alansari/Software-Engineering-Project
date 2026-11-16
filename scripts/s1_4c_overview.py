"""Step 1.4c — Thumbnail of every drawing with its labels drawn on top.

Used for two checks by eye: (1) do the boxes sit on the tags (label alignment, incl. the rotated
sheets 32/37), and (2) are there drawings that are copies / redraws of each other.
Blue = Control Valve, red = Instrument DCS.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "overview"
OUT.mkdir(parents=True, exist_ok=True)
image_of = {int(l.split("\t")[0]): l.split("\t")[1] for l in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]}
COLOR = {4: (0, 90, 255), 15: (230, 0, 120)}
font = ImageFont.load_default(size=28)
TW = 1400

thumbs = {}
for t, name in sorted(image_of.items()):
    im = Image.open(ROOT / "images" / name).convert("RGB")
    W, H = im.size
    im.thumbnail((TW, TW), Image.BOX)
    s = im.width / W
    d = ImageDraw.Draw(im)
    for l in (ROOT / "labels" / f"{Path(name).stem}.txt").read_text().splitlines():
        if l.strip():
            c, xc, yc, w, h = l.split()
            xc, yc, w, h = float(xc) * W * s, float(yc) * H * s, float(w) * W * s, float(h) * H * s
            d.rectangle([xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2], outline=COLOR[int(c)], width=2)
    d.text((10, 10), f"task {t}", fill=(0, 160, 0), font=font)
    im.save(OUT / f"task_{t:02d}.png")
    thumbs[t] = im

# contact sheets: 10 drawings per page (2 columns x 5 rows)
CW, CH = 700, 500
for page in range(5):
    sheet = Image.new("RGB", (2 * CW, 5 * CH), "white")
    for k, t in enumerate(range(page * 10 + 1, page * 10 + 11)):
        im = thumbs[t].copy()
        im.thumbnail((CW - 10, CH - 10))
        sheet.paste(im, ((k % 2) * CW, (k // 2) * CH))
    sheet.save(OUT / f"contact_{page * 10 + 1:02d}-{page * 10 + 10:02d}.png")
print("done")
