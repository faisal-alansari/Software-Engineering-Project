"""Step 1.3 — Show real tags at full resolution vs. how small they get if the whole drawing is resized to 1280 px."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None          # our drawings are bigger than Pillow's default safety limit
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

TASKS = [3, 7, 45]                     # large sheet (~500 px tags), medium (~185 px), smallest tags (~59 px)
CLASSES = {4: "Control Valve", 15: "Instrument DCS"}
TARGET = 1280                          # long side YOLO would see if we fed the whole drawing
PANEL = 320                            # display size of each panel
font = ImageFont.load_default(size=18)

image_of = {}
for line in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]:
    tid, name = line.split("\t")
    image_of[int(tid)] = name

rows = []
for task in TASKS:
    img = Image.open(ROOT / "images" / image_of[task]).convert("L")
    W, H = img.size
    scale = TARGET / max(W, H)
    boxes = [l.split() for l in (ROOT / "labels" / f"{Path(image_of[task]).stem}.txt").read_text().splitlines() if l.strip()]
    for cls, name in CLASSES.items():
        box = next(b for b in boxes if int(b[0]) == cls)          # first tag of this class on the sheet
        xc, yc, w, h = (float(v) for v in box[1:])
        pad = 0.25                                              # show a little context around the tag
        x0, y0 = (xc - w / 2 * (1 + pad)) * W, (yc - h / 2 * (1 + pad)) * H
        x1, y1 = (xc + w / 2 * (1 + pad)) * W, (yc + h / 2 * (1 + pad)) * H
        crop = img.crop((int(x0), int(y0), int(x1), int(y1)))

        full = crop.copy()
        full.thumbnail((PANEL, PANEL))
        tiny = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))), Image.LANCZOS)
        tiny_px = f"{round(w * W * scale)}x{round(h * H * scale)}px"
        tiny_view = tiny.resize(full.size, Image.NEAREST)        # blow it back up so we can look at it

        rows.append((f"Task {task} - {name}", f"full: {round(w * W)}x{round(h * H)}px", full,
                     f"whole sheet @1280: {tiny_px}", tiny_view))

GAP, HEAD = 20, 30
sheet = Image.new("L", (2 * PANEL + 3 * GAP, len(rows) * (PANEL + HEAD + GAP) + GAP), 255)
draw = ImageDraw.Draw(sheet)
y = GAP
for title, l1, a, l2, b in rows:
    draw.text((GAP, y), f"{title}   |   {l1}", fill=0, font=font)
    draw.text((2 * GAP + PANEL, y), l2, fill=0, font=font)
    sheet.paste(a, (GAP, y + HEAD))
    sheet.paste(b, (2 * GAP + PANEL, y + HEAD))
    y += PANEL + HEAD + GAP
sheet.save(OUT / "s1_3_tag_crops.png")
print("saved", OUT / "s1_3_tag_crops.png")
