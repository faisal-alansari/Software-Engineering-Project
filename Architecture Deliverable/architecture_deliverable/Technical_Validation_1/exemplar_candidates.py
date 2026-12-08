"""P4-D4: find major-equipment exemplar candidates on the unmarked drawings from KKS
equipment-unit codes read by OCR, and build a LOCAL review page for the owner.
The owner draws a box around the symbol on each good candidate and saves the selection JSON.
Usage: exemplar_candidates.py <ocr engine name>"""
import base64
import json
import sys
from collections import Counter

import cv2
import fitz

from common import DATA, save_result
from render import render_dpi, render_gray

CLASSES = ["pump", "tank", "heater", "heat_exchanger", "filter", "motor"]
GROUP_TO_CLASS = {"pump": "pump", "tank": "tank", "heater": "heater", "heat_exchanger": "heat_exchanger",
                  "filter": "filter"}
WIN = 900          # crop window around the tag, canonical px (about 7.6 cm at 300 DPI)
PER_CLASS_MAX = 15

engine = sys.argv[1]
reg = json.load(open(DATA / "registry.json"))
review = DATA / "exemplar_review"
(review / "crops").mkdir(parents=True, exist_ok=True)

cands, counts = [], Counter()
for rid, info in reg.items():
    if info["role"] != "unmarked":
        continue
    f = DATA / "ocr" / f"{engine}_{rid}.json"
    if not f.exists():
        continue
    toks = json.load(open(f))["ocr"]
    page = fitz.open(info["original"])[0]
    gray = render_gray(page, render_dpi(page))
    h, w = gray.shape
    for t in toks:
        k = t.get("kks")
        if not k:
            continue
        cls = "motor" if (k.get("component") or "").startswith("M") else GROUP_TO_CLASS.get(k["group"])
        if cls is None or counts[cls] >= PER_CLASS_MAX:
            continue
        cx, cy = (t["bbox_px"][0] + t["bbox_px"][2]) / 2, (t["bbox_px"][1] + t["bbox_px"][3]) / 2
        x0, y0 = int(max(0, min(w - WIN, cx - WIN / 2))), int(max(0, min(h - WIN, cy - WIN / 2)))
        cid = f"cand_{len(cands):03d}"
        cv2.imwrite(str(review / "crops" / f"{cid}.png"), gray[y0:y0 + WIN, x0:x0 + WIN])
        cands.append({"id": cid, "drawing": rid, "suggested_class": cls, "crop_origin_px": [x0, y0],
                      "render_dpi": render_dpi(page)})
        counts[cls] += 1

(review / "candidates.json").write_text(json.dumps(cands, indent=1))
save_result("exemplar_candidates_summary.json", {"engine": engine, "candidates_per_class": dict(counts),
                                                 "unmarked_drawings_used": sorted({c["drawing"] for c in cands})})

cards = []
for c in cands:
    b64 = base64.b64encode((review / "crops" / f"{c['id']}.png").read_bytes()).decode()
    opts = "".join(f'<option {"selected" if k == c["suggested_class"] else ""}>{k}</option>' for k in CLASSES + ["skip"])
    cards.append(f'''<div class="card" data-id="{c['id']}"><div class="hd">{c['id']} &middot; {c['drawing']}
      &middot; <select>{opts}</select> <button onclick="clearBox(this)">clear</button></div>
      <canvas width="{WIN}" height="{WIN}" data-src="data:image/png;base64,{b64}"></canvas></div>''')

html = f'''<!doctype html><html><head><meta charset="utf-8"><title>Exemplar review</title><style>
body{{font:14px system-ui;margin:16px}} .card{{display:inline-block;margin:8px;border:1px solid #ccc;padding:6px}}
canvas{{width:450px;height:450px;cursor:crosshair;display:block}} .hd{{margin-bottom:4px}}
#bar{{position:sticky;top:0;background:#fff;padding:8px;border-bottom:1px solid #ccc;z-index:2}}</style></head><body>
<div id="bar"><b>Exemplar review (local only).</b> For each good candidate: check the class, then drag a tight box
around the <u>symbol</u> (not the tag). Aim for 3-5 per class, different drawings/orientations. Leave others empty or set "skip".
<button onclick="save()">Save selection</button> <span id="n"></span></div>
{"".join(cards)}
<script>
const boxes = {{}};
document.querySelectorAll('canvas').forEach(cv => {{
  const ctx = cv.getContext('2d'), img = new Image(); img.src = cv.dataset.src;
  const id = cv.parentElement.dataset.id; let start = null;
  const draw = () => {{ ctx.drawImage(img, 0, 0); const b = boxes[id];
    if (b) {{ ctx.strokeStyle = 'red'; ctx.lineWidth = 4; ctx.strokeRect(b[0], b[1], b[2]-b[0], b[3]-b[1]); }} }};
  img.onload = draw;
  const pos = e => {{ const r = cv.getBoundingClientRect(); return [(e.clientX-r.left)*cv.width/r.width, (e.clientY-r.top)*cv.height/r.height]; }};
  cv.onmousedown = e => start = pos(e);
  cv.onmouseup = e => {{ if (!start) return; const p = pos(e);
    const b = [Math.min(start[0],p[0]), Math.min(start[1],p[1]), Math.max(start[0],p[0]), Math.max(start[1],p[1])].map(Math.round);
    if (b[2]-b[0] > 8 && b[3]-b[1] > 8) boxes[id] = b; start = null; draw(); count(); }};
  cv.redraw = draw;
}});
function clearBox(btn) {{ const card = btn.closest('.card'); delete boxes[card.dataset.id]; card.querySelector('canvas').redraw(); count(); }}
function count() {{ document.getElementById('n').textContent = Object.keys(boxes).length + ' boxes'; }}
function save() {{
  const sel = [];
  document.querySelectorAll('.card').forEach(c => {{ const id = c.dataset.id, cls = c.querySelector('select').value;
    if (boxes[id] && cls !== 'skip') sel.push({{id, class: cls, box_in_crop_px: boxes[id]}}); }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(sel, null, 1)], {{type: 'application/json'}}));
  a.download = 'exemplar_selection.json'; a.click();
}}
</script></body></html>'''
(review / "review.html").write_text(html)
print("candidates per class:", dict(counts))
