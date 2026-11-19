"""Pictures for checking the data by eye (written to outputs/).

Blue = Control Valve, red = Instrument DCS.
"""

import csv
import random

from PIL import Image, ImageDraw, ImageFont

from pid_kks import config
from pid_kks.dataset import open_drawing, read_boxes, task_images

COLORS = {0: (0, 90, 255), 1: (230, 0, 120), 4: (0, 90, 255), 15: (230, 0, 120)}  # training and raw class ids


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(size=size)


def _save(image: Image.Image, name: str) -> None:
    path = config.OUTPUTS_DIR / name
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    print("saved", path)


def tag_crops(tasks: tuple[int, ...] = (3, 7, 45), target: int = 1280, panel: int = 320) -> None:
    """Step 1.3 — a tag at full resolution next to how small it gets if the whole sheet is resized."""
    font, gap, head = _font(18), 20, 30
    rows = []
    for task in tasks:
        im = open_drawing(task)
        W, H = im.size
        scale = target / max(W, H)
        boxes = read_boxes(task)
        for cls, name in config.RAW_CLASS_IDS.items():
            _, xc, yc, w, h = next(b for b in boxes if b[0] == cls)
            pad = 1.25  # a little context around the tag
            crop = im.crop((int((xc - w / 2 * pad) * W), int((yc - h / 2 * pad) * H),
                            int((xc + w / 2 * pad) * W), int((yc + h / 2 * pad) * H)))  # fmt: skip
            full = crop.copy()
            full.thumbnail((panel, panel))
            tiny = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))), Image.LANCZOS)
            rows.append((f"Task {task} - {name} | full: {round(w * W)}x{round(h * H)}px", full,
                         f"whole sheet @{target}: {round(w * W * scale)}x{round(h * H * scale)}px",
                         tiny.resize(full.size, Image.NEAREST)))  # fmt: skip

    sheet = Image.new("L", (2 * panel + 3 * gap, len(rows) * (panel + head + gap) + gap), 255)
    draw = ImageDraw.Draw(sheet)
    y = gap
    for left_title, left, right_title, right in rows:
        draw.text((gap, y), left_title, fill=0, font=font)
        draw.text((2 * gap + panel, y), right_title, fill=0, font=font)
        sheet.paste(left, (gap, y + head))
        sheet.paste(right, (2 * gap + panel, y + head))
        y += panel + head + gap
    _save(sheet, "s1_3_tag_crops.png")


def compare_pairs(pairs: list[tuple[int, int]], width: int = 900) -> None:
    """Step 1.4b — two drawings side by side, to judge whether one is a copy of the other."""
    font = _font(22)
    for a, b in pairs:
        thumbs = []
        for task in (a, b):
            im = open_drawing(task)
            im.thumbnail((width, width))
            thumbs.append((task, im))
        sheet = Image.new("L", (2 * width + 30, max(im.height for _, im in thumbs) + 40), 255)
        draw = ImageDraw.Draw(sheet)
        for k, (task, im) in enumerate(thumbs):
            sheet.paste(im, (k * (width + 30), 40))
            draw.text((k * (width + 30), 5), f"task {task}", fill=0, font=font)
        _save(sheet, f"s1_4b_pair_{a}_{b}.png")


def overview(width: int = 1400) -> None:
    """Step 1.4c — every drawing with its raw labels drawn on, plus contact sheets of 10 drawings."""
    font = _font(28)
    thumbs = {}
    for task in sorted(task_images()):
        im = open_drawing(task, "RGB")
        W, H = im.size
        im.thumbnail((width, width), Image.BOX)
        s = im.width / W
        draw = ImageDraw.Draw(im)
        for c, xc, yc, w, h in read_boxes(task):
            draw.rectangle([(xc - w / 2) * W * s, (yc - h / 2) * H * s, (xc + w / 2) * W * s, (yc + h / 2) * H * s],
                           outline=COLORS[c], width=2)  # fmt: skip
        draw.text((10, 10), f"task {task}", fill=(0, 160, 0), font=font)
        _save(im, f"overview/task_{task:02d}.png")
        thumbs[task] = im

    cw, ch = 700, 500
    for first in range(1, len(thumbs) + 1, 10):
        sheet = Image.new("RGB", (2 * cw, 5 * ch), "white")
        for k, task in enumerate(range(first, first + 10)):
            im = thumbs[task].copy()
            im.thumbnail((cw - 10, ch - 10))
            sheet.paste(im, ((k % 2) * cw, (k // 2) * ch))
        _save(sheet, f"overview/contact_{first:02d}-{first + 9:02d}.png")


def tile_samples(panel: int = 512, seed: int = 0) -> None:
    """Step 2.4 — sample tiles with their labels: clipped, whitened, small-tag, rotated and negative."""
    index = [r for r in csv.DictReader(open(config.TILES_INDEX_CSV)) if r["kept"] == "1"]
    rng = random.Random(seed)
    picks = (
        rng.sample([r for r in index if int(r["clipped"]) > 0], 3)
        + rng.sample([r for r in index if int(r["whitened"]) > 0 and int(r["boxes"]) > 0], 2)
        + [max((r for r in index if r["task"] == t), key=lambda r: int(r["boxes"])) for t in ("40", "45", "32")]
        + rng.sample([r for r in index if r["boxes"] == "0"], 1)
    )
    size, font = config.TILE_SIZE, _font(26)
    sheet = Image.new("RGB", (3 * panel, 3 * panel), "white")
    for k, r in enumerate(picks):
        folder = config.TILES_DIR / f"task_{int(r['task']):02d}"
        im = Image.open(folder / "images" / f"{r['tile']}.png").convert("RGB")
        draw = ImageDraw.Draw(im)
        for line in (folder / "labels" / f"{r['tile']}.txt").read_text().splitlines():
            c, xc, yc, w, h = line.split()
            xc, yc, w, h = (float(v) * size for v in (xc, yc, w, h))
            draw.rectangle([xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2], outline=COLORS[int(c)], width=4)
        draw.rectangle([0, 0, size - 1, size - 1], outline=(0, 160, 0), width=4)
        draw.text((10, 8), f"{r['tile']}  boxes={r['boxes']} clipped={r['clipped']} whitened={r['whitened']}",
                  fill=(0, 140, 0), font=font)  # fmt: skip
        sheet.paste(im.resize((panel, panel), Image.LANCZOS), ((k % 3) * panel, (k // 3) * panel))
    _save(sheet, "s2_4_tile_samples.png")


def mistake_sheet(items: list[dict], name: str, title: str, crop: int = 360, cols: int = 6, limit: int = 60) -> None:
    """Step 5.1 — one crop per mistake: label in green, prediction in red (class:confidence)."""
    names = {0: "valve", 1: "instr"}
    items = items[:limit]
    rows = max(1, -(-len(items) // cols))
    font, small = _font(30), _font(18)
    sheet = Image.new("RGB", (cols * crop, rows * crop + 50), "white")
    ImageDraw.Draw(sheet).text((10, 8), f"{title}: {len(items)} shown", fill=(0, 0, 0), font=font)
    for k, m in enumerate(items):
        im = Image.open(m["path"]).convert("RGB")
        draw = ImageDraw.Draw(im)
        if "label" in m:
            draw.rectangle(m["label"]["box"], outline=(0, 170, 0), width=5)
        if "pred" in m:
            p = m["pred"]
            draw.rectangle(p["box"], outline=(230, 0, 0), width=3)
            draw.text(
                (p["box"][0], p["box"][1] - 22), f"{names[p['cls']]}:{p['conf']:.2f}", fill=(230, 0, 0), font=small
            )
        box = (m.get("label") or m["pred"])["box"]
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        half = max(crop / 2, (box[2] - box[0]) / 2 + 40, (box[3] - box[1]) / 2 + 40)
        x0, y0 = max(0, min(cx - half, im.width - 2 * half)), max(0, min(cy - half, im.height - 2 * half))
        panel = im.crop((x0, y0, x0 + 2 * half, y0 + 2 * half)).resize((crop, crop), Image.LANCZOS)
        caption = m.get("caption", m["path"].rsplit("/", 1)[1][:-4])
        ImageDraw.Draw(panel).text((4, crop - 22), caption, fill=(0, 0, 200), font=small)
        ImageDraw.Draw(panel).rectangle([0, 0, crop - 1, crop - 1], outline=(150, 150, 150))
        sheet.paste(panel, ((k % cols) * crop, 50 + (k // cols) * crop))
    _save(sheet, name)


def label_crops(tasks: list[int], cell: int = 260, cols: int = 8) -> None:
    """Every labelled tag of the given drawings, cut from the original drawing and grouped by label
    (no model involved). Used to check the test labels by eye against the AA rule."""
    names = {4: "valve", 15: "instrument"}
    for task in tasks:
        image = open_drawing(task)
        W, H = image.size
        for cls in (4, 15):
            boxes = [b for b in read_boxes(task) if b[0] == cls]
            rows = max(1, -(-len(boxes) // cols))
            sheet = Image.new("RGB", (cols * cell, rows * cell + 40), "white")
            draw = ImageDraw.Draw(sheet)
            draw.text((8, 6), f"task {task}: labelled {names[cls]} ({len(boxes)})", fill=COLORS[cls], font=_font(26))
            for k, (_, xc, yc, w, h) in enumerate(boxes):
                x1, y1 = (xc - w / 2) * W, (yc - h / 2) * H
                crop = image.crop((x1, y1, x1 + w * W, y1 + h * H)).convert("RGB")
                crop.thumbnail((cell - 10, cell - 30), Image.LANCZOS)
                x, y = (k % cols) * cell, 40 + (k // cols) * cell
                sheet.paste(crop, (x + 5, y + 5))
                draw.text((x + 5, y + cell - 24), f"#{k}", fill=(120, 120, 120), font=_font(18))
            _save(sheet, f"label_crops/task{task:02}_{names[cls]}.png")


def confidence_plot(real: list[float], false_alarms: list[float], name: str) -> None:
    """Step 5.2 — how confident the model is on real tags vs on false alarms."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4))
    bins = [i / 50 for i in range(51)]
    ax.hist(real, bins=bins, color="#2a6fdb", label=f"real tags found ({len(real)})")
    ax.hist(false_alarms, bins=bins, color="#d64545", label=f"false alarms ({len(false_alarms)})")
    ax.axvspan(max(false_alarms), min(real), color="#3aa655", alpha=0.15, label="safe zone")
    ax.set_yscale("log")
    ax.set_xlabel("model confidence")
    ax.set_ylabel("number of boxes (log scale)")
    ax.set_title("Val set: confidence of real tags vs false alarms")
    ax.legend(loc="upper center")
    fig.tight_layout()
    path = config.OUTPUTS_DIR / name
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("saved", path)


def drawing_result(task: int, r: dict, name: str, width: int = 2400) -> None:
    """Step 5.3 — one whole drawing: correct (green), mix-up (orange), false alarm (red), missed (magenta)."""
    im = open_drawing(task, "RGB")
    s = width / im.width
    im = im.resize((width, round(im.height * s)), Image.LANCZOS)
    draw = ImageDraw.Draw(im)
    styles = {"tp": ((0, 170, 0), 2), "mixup": ((255, 140, 0), 5), "fp": ((230, 0, 0), 5), "fn": ((220, 0, 220), 5)}
    for kind, (color, w) in styles.items():
        for m in r[kind]:
            box = (m.get("pred") or m["label"])["box"]
            draw.rectangle([v * s for v in box], outline=color, width=w)
    counts = " | ".join(f"{k} {len(r[k])}" for k in styles)
    draw.text((10, 10), f"task {task}: {counts}", fill=(0, 0, 0), font=_font(28))
    _save(im, name)
