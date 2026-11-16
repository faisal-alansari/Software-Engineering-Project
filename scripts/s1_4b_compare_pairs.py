"""Step 1.4b — Side-by-side thumbnails of drawing pairs flagged as possibly related (near-duplicate check)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
image_of = {int(l.split("\t")[0]): l.split("\t")[1] for l in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]}
PAIRS = [tuple(map(int, a.split('-'))) for a in sys.argv[1:]] or [(1, 27), (4, 24), (40, 42), (40, 43)]
font = ImageFont.load_default(size=22)
TW = 900
for a, b in PAIRS:
    ims = []
    for t in (a, b):
        im = Image.open(ROOT / "images" / image_of[t]).convert("L")
        im.thumbnail((TW, TW))
        ims.append((t, im))
    h = max(i.height for _, i in ims)
    sheet = Image.new("L", (2 * TW + 30, h + 40), 255)
    d = ImageDraw.Draw(sheet)
    for k, (t, im) in enumerate(ims):
        sheet.paste(im, (k * (TW + 30), 40))
        d.text((k * (TW + 30), 5), f"task {t}", fill=0, font=font)
    sheet.save(ROOT / "outputs" / f"s1_4b_pair_{a}_{b}.png")
print("done")
