"""P4-D3: LOCAL overlay check for the owner. Two regions per drawing (the VLM probe tiles with
major-equipment marks first, else the tiles with the most marks), with the boxes of every method.
The owner clicks wrong boxes, rates Stage 3 decisions and enters missed counts; the page saves
review_result.json. Region images never leave the local data dir.
Usage: review_package.py <IDs...>"""
import base64
import json
import random
import sys

import cv2
import fitz

from common import DATA
from marks import centre_in
from render import render_dpi, render_gray

IDS = sys.argv[1:]
reg = json.load(open(DATA / "registry.json"))
out_dir = DATA / "review"
out_dir.mkdir(exist_ok=True)
COLORS = {"rfdetr": "#1f6feb", "owlv2": "#1a7f37", "template": "#d4a72c", "vlm": "#8250df"}


def load(name):
    try:
        return json.load(open(DATA / "det" / name))
    except FileNotFoundError:
        return None


regions = []
for rid in IDS:
    page = fitz.open(reg[rid]["original"])[0]
    gray = render_gray(page, render_dpi(page))
    marks = json.load(open(DATA / "marks" / f"{rid}.json"))["marks"]
    vlm = load(f"vlm_{rid}.json") or {"tiles": [], "scale": 2.0, "detections": []}
    sc = vlm["scale"]
    cand = [[v * sc for v in t] for t in vlm["tiles"]]
    if not cand:
        size = 1920
        cand = [[x, y, x + size, y + size] for y in range(0, gray.shape[0] - size, size // 2)
                for x in range(0, gray.shape[1] - size, size // 2)]
    cand.sort(key=lambda r: -sum(centre_in(m["bbox_px"], r) for m in marks))
    # OWLv2 is left out: tens of thousands of boxes per page cannot be judged (precision bounded instead)
    dets = {"rfdetr": load(f"rfdetr_mps_1280_{rid}.json") or [],
            "template": load(f"template_{rid}.json") or [], "vlm": vlm["detections"]}
    s3 = load(f"stage3_{rid}.json") or []
    for n, r in enumerate(cand[:2]):
        x0, y0, x1, y1 = map(int, r)
        crop = gray[y0:y1, x0:x1]
        ok, png = cv2.imencode(".png", crop)
        boxes = []
        for src, lst in dets.items():
            for i, d in enumerate(lst):
                if centre_in(d["bbox_px"], r):
                    b = d["bbox_px"]
                    boxes.append({"key": f"{src}:{i}", "src": src, "type": d["project_type"],
                                  "score": round(d.get("score", 1.0), 2),
                                  "b": [b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0]})
        s3d = [{"key": f"s3:{k}", "status": d["status"], "rule": d["rule"],
                "b": [d["bbox_px"][0] - x0, d["bbox_px"][1] - y0, d["bbox_px"][2] - x0, d["bbox_px"][3] - y0]}
               for k, d in enumerate(s3) if centre_in(d["bbox_px"], r) and d["status"] != "Review"]
        # template matching: a fixed random sample of 20 boxes per region (unbiased precision estimate)
        tm = [b for b in boxes if b["src"] == "template"]
        if len(tm) > 20:
            keep = {b["key"] for b in random.Random(f"{rid}_{n}").sample(tm, 20)}
            boxes = [b for b in boxes if b["src"] != "template" or b["key"] in keep]
        regions.append({"id": f"{rid}_r{n + 1}", "drawing": rid, "origin": [x0, y0], "w": x1 - x0, "h": y1 - y0,
                        "img": "data:image/png;base64," + base64.b64encode(png).decode(),
                        "boxes": boxes, "stage3": s3d})

html = """<!doctype html><html><head><meta charset="utf-8"><title>TV1 local review</title><style>
body{font:14px system-ui;margin:0} #bar{position:sticky;top:0;background:#fff;border-bottom:1px solid #ccc;padding:8px;z-index:3}
.reg{margin:12px 16px;border:1px solid #ccc;padding:8px} canvas{width:100%;max-width:1100px;cursor:pointer;display:block}
label{margin-right:12px} input[type=number]{width:60px} .legend span{margin-right:12px;font-weight:600}
</style></head><body><div id="bar"><b>TV1 local review (only on this Mac).</b>
<span class="legend"><span style="color:#1f6feb">RF-DETR</span>
<span style="color:#d4a72c">Template</span><span style="color:#8250df">VLM</span><span style="color:#cf222e">Stage 3 label</span></span>
Show: <label><input type=checkbox checked data-src=rfdetr>RF-DETR</label>
<label><input type=checkbox checked data-src=template>Template</label><label><input type=checkbox checked data-src=vlm>VLM</label>
<button onclick="save()">Save review_result.json</button><br>
Click a box that is <b>not</b> a correct detection of a real symbol of the shown type: it turns into a red X (click again to undo).
Click a Stage 3 label to cycle: ? &rarr; correct &rarr; wrong. Enter how many real symbols in the region no method found.</div>
<div id="regs"></div><script>
const R = __REGIONS__;
const wrong = {}, s3 = {}, missed = {}, show = {rfdetr:1, template:1, vlm:1};
const COL = __COLORS__;
const root = document.getElementById('regs');
R.forEach(r => {
  const div = document.createElement('div'); div.className = 'reg';
  div.innerHTML = `<b>${r.id}</b> (${r.boxes.length} boxes, ${r.stage3.length} Stage 3 decisions) &nbsp; Missed:
   <label>valves <input type=number min=0 value=0 data-k=valve></label>
   <label>instruments <input type=number min=0 value=0 data-k=instrument></label>
   <label>major equipment <input type=number min=0 value=0 data-k=major></label><canvas></canvas>`;
  root.appendChild(div);
  missed[r.id] = {valve:0, instrument:0, major:0};
  div.querySelectorAll('input[type=number]').forEach(i => i.oninput = () => missed[r.id][i.dataset.k] = +i.value);
  const cv = div.querySelector('canvas'), ctx = cv.getContext('2d'), img = new Image();
  cv.width = r.w; cv.height = r.h;
  const draw = () => { ctx.drawImage(img, 0, 0); ctx.lineWidth = 3; ctx.font = '22px system-ui';
    r.boxes.forEach(b => { if (!show[b.src]) return; const [x0,y0,x1,y1] = b.b;
      ctx.strokeStyle = COL[b.src]; ctx.strokeRect(x0, y0, x1-x0, y1-y0);
      if (wrong[b.key + '@' + r.id]) { ctx.strokeStyle = '#cf222e'; ctx.beginPath(); ctx.moveTo(x0,y0); ctx.lineTo(x1,y1); ctx.moveTo(x1,y0); ctx.lineTo(x0,y1); ctx.stroke(); } });
    r.stage3.forEach(d => { const v = s3[d.key + '@' + r.id] || '?'; ctx.fillStyle = '#cf222e';
      ctx.fillText(`${d.status} ${d.rule} [${v}]`, d.b[0], d.b[1] - 6); }); };
  img.onload = draw; img.src = r.img; cv.redraw = draw;
  cv.onclick = e => { const rc = cv.getBoundingClientRect(), x = (e.clientX-rc.left)*cv.width/rc.width, y = (e.clientY-rc.top)*cv.height/rc.height;
    for (const d of r.stage3) { if (x >= d.b[0] && x <= d.b[0]+260 && y >= d.b[1]-28 && y <= d.b[1]) {
      const k = d.key + '@' + r.id, cyc = {'?':'correct', correct:'wrong', wrong:'?'}; s3[k] = cyc[s3[k] || '?']; draw(); return; } }
    const hits = r.boxes.filter(b => show[b.src] && x >= b.b[0] && x <= b.b[2] && y >= b.b[1] && y <= b.b[3]);
    if (!hits.length) return; hits.sort((a, b) => (a.b[2]-a.b[0])*(a.b[3]-a.b[1]) - (b.b[2]-b.b[0])*(b.b[3]-b.b[1]));
    const k = hits[0].key + '@' + r.id; wrong[k] = !wrong[k]; draw(); };
});
document.querySelectorAll('#bar input[type=checkbox]').forEach(c => c.onchange = () => { show[c.dataset.src] = c.checked ? 1 : 0;
  document.querySelectorAll('canvas').forEach(cv => cv.redraw()); });
function save() {
  const res = R.map(r => ({region: r.id, drawing: r.drawing,
    boxes: r.boxes.map(b => ({key: b.key, src: b.src, type: b.type, score: b.score, wrong: !!wrong[b.key + '@' + r.id], shown: !!show[b.src]})),
    stage3: r.stage3.map(d => ({key: d.key, status: d.status, rule: d.rule, verdict: s3[d.key + '@' + r.id] || '?'})),
    missed: missed[r.id]}));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(res, null, 1)], {type: 'application/json'}));
  a.download = 'review_result.json'; a.click();
}
</script></body></html>"""
html = html.replace("__REGIONS__", json.dumps(regions)).replace("__COLORS__", json.dumps(COLORS))
(out_dir / "review.html").write_text(html)
print("regions:", len(regions), "boxes:", sum(len(r["boxes"]) for r in regions),
      "stage3 decisions:", sum(len(r["stage3"]) for r in regions))
