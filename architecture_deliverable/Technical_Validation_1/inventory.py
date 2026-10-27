"""Inventory of all original/annotated pairs (metadata only, no rendering).

Writes the ID -> file registry to the local data dir (file names stay out of the deliverable)
and an anonymised summary (IDs and numbers only) to results/."""
import json
from pathlib import Path

import fitz

from common import DATA, DRAWINGS_ROOT, save_result
from render import native_dpi

# Rule-development pairs (equipment_selection_criteria_updated.md, Section 2): ID -> distinctive part of
# the file name. Kept in the local data dir, because drawing titles stay out of the deliverable.
RULE_DEV = json.loads((DATA / "rule_dev_ids.json").read_text())


def page_facts(path):
    doc = fitz.open(path)
    page = doc[0]
    nd = native_dpi(page)
    big = max(page.get_image_info(), key=lambda i: i["width"] * i["height"], default=None)
    return {
        "pages": doc.page_count,
        "page_pt": [round(page.rect.width), round(page.rect.height)],
        "rotation": page.rotation,
        "native_dpi": round(nd) if nd else None,
        "scan_px": [big["width"], big["height"]] if big else None,
        "text_words": len(page.get_text("words")),
        "annots": len(list(page.annots() or [])),
        "drawings": len(page.get_drawings()),
    }


def find(folder, key):
    hits = [p for p in folder.iterdir() if key.lower() in p.name.lower()]
    return hits[0] if len(hits) == 1 else None


pairs = []
for group in ["GT", "ST"]:
    orig_dir = DRAWINGS_ROOT / group / group
    ann_dir = DRAWINGS_ROOT / group / f"{group} Annontated"
    ann_names = {p.stem.lower(): p for p in ann_dir.iterdir() if p.suffix.lower() == ".pdf"}
    for orig in sorted(p for p in orig_dir.iterdir() if p.suffix.lower() == ".pdf"):
        ann = ann_names.get(orig.stem.lower())
        pairs.append({"group": group, "original": str(orig), "annotated": str(ann) if ann else None})

registry, summary = {}, {}
seq = {"GT": 0, "ST": 0}
for pair in pairs:
    rid = next((k for k, v in RULE_DEV.items() if v.lower() in Path(pair["original"]).name.lower()), None)
    if rid is None:
        seq[pair["group"]] += 1
        rid = f"{pair['group']}-{seq[pair['group']]:02d}"
    o = page_facts(pair["original"])
    a = page_facts(pair["annotated"]) if pair["annotated"] else None
    added = (a["annots"] - o["annots"]) + max(0, a["drawings"] - o["drawings"]) if a else None
    marks = a["annots"] if a else None
    role = "rule_dev" if rid in RULE_DEV else ("unmarked" if marks == 0 else "held_out")
    registry[rid] = {**pair, "role": role}
    summary[rid] = {"group": pair["group"], "role": role, "original": o,
                    "annotated_added_objects": added, "annotated_annots": a["annots"] if a else None}

(DATA / "registry.json").write_text(json.dumps(registry, indent=2))
save_result("inventory.json", summary)
roles = {}
for v in summary.values():
    roles[v["role"]] = roles.get(v["role"], 0) + 1
print("roles", roles)
for rid, v in summary.items():
    if v["role"] == "rule_dev":
        o = v["original"]
        print(rid, o["page_pt"], "rot", o["rotation"], "dpi", o["native_dpi"], "scan", o["scan_px"],
              "words", o["text_words"], "added", v["annotated_added_objects"], "annots", v["annotated_annots"])
