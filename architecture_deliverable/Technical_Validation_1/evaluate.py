"""Apply the preregistered matching rule and gates (Phase 4 plan) to the TV1 outputs.
Writes results/tv1_evaluation.json (numbers only).
Usage: evaluate.py <production ocr engine> [path to owner review_result.json]"""
import json
import sys
from collections import Counter, defaultdict

from common import DATA, RESULTS, save_result
from marks import INSTRUMENT_TYPES, MAJOR_TYPES, VALVE_TYPES, centre_in, expand, typed_marks

IDS = ["G1", "G2", "S2", "S5", "S8"]
FRACS = (0.25, 0.5, 1.0)
engine = sys.argv[1]
review_path = sys.argv[2] if len(sys.argv) > 2 else None


def load(name, default=None):
    try:
        return json.load(open(DATA / "det" / name))
    except FileNotFoundError:
        return default


def result(name):
    try:
        return json.load(open(RESULTS / name))
    except FileNotFoundError:
        return None


def recall(marks, dets, types=None):
    out = {}
    for f in FRACS:
        hit = sum(any(centre_in(d["bbox_px"], expand(m["bbox_px"], f)) and (types is None or d["project_type"] in types)
                      for d in dets) for m in marks)
        out[f"expand_{int(f * 100)}"] = {"hit": hit, "n": len(marks), "recall": round(hit / len(marks), 3) if marks else None}
    return out


def pool(per_drawing):
    tot = defaultdict(lambda: [0, 0])
    for r in per_drawing.values():
        for k, v in r.items():
            tot[k][0] += v["hit"]
            tot[k][1] += v["n"]
    return {k: {"hit": h, "n": n, "recall": round(h / n, 3) if n else None} for k, (h, n) in tot.items()}


ev = {"production_ocr_engine": engine, "matching_rule": "detection box centre inside mark box expanded by 50% of "
      "its longer side (25% and 100% sensitivity)", "marks": {}, "D1": {}, "D2": {}, "D4": {}, "D5": {}}
typed = {}
for rid in IDS:
    typed[rid] = typed_marks(rid, engine)
    ev["marks"][rid] = dict(Counter(m["group"] for m in typed[rid]))
ev["marks"]["all"] = dict(sum((Counter(v) for v in ev["marks"].values()), Counter()))

# D1: dimtri009 on valve / instrument marks
for cfg in ["mps_1280", "mps_640", "cpu_1280"]:
    per_tc, per_any, per_all = {}, {}, {}
    for rid in IDS:
        dets = load(f"rfdetr_{cfg}_{rid}.json")
        if dets is None:
            continue
        vm = [m for m in typed[rid] if m["group"] == "valve"]
        im = [m for m in typed[rid] if m["group"] == "instrument"]
        rv, ri = recall(vm, dets, VALVE_TYPES), recall(im, dets, INSTRUMENT_TYPES)
        per_tc[rid] = {k: {"hit": rv[k]["hit"] + ri[k]["hit"], "n": rv[k]["n"] + ri[k]["n"]} for k in rv}
        per_any[rid] = recall(vm + im, dets)
        per_all[rid] = recall(typed[rid], dets)
    if per_tc:
        ev["D1"][cfg] = {"type_consistent": pool(per_tc), "any_type": pool(per_any),
                         "all_marks_any_detection": pool(per_all),
                         "per_drawing_type_consistent_50": {r: v["expand_50"] for r, v in per_tc.items()}}

# D2: major-equipment marks
for method in ["owlv2", "template", "vlm"]:
    per = {}
    for rid in IDS:
        d = load(f"{method}_{rid}.json")
        if d is None:
            continue
        dets = d["detections"] if method == "vlm" else d
        mm = [m for m in typed[rid] if m["group"] == "major"]
        if method == "vlm":  # only marks inside the probed tiles
            mm = [m for m in mm if any(centre_in(m["bbox_px"], [v * d["scale"] for v in t]) for t in d["tiles"])]
        per[rid] = recall(mm, dets, MAJOR_TYPES)
    if per:
        ev["D2"][method] = pool(per)

# D4: text step
for eng in ["rapid_server", "rapid_mobile", "paddle_server"]:
    times = (result(f"ocr_{eng}_test.json") or {}).get("drawings", {})
    if eng == "paddle_server":
        times = {"S2": (result("ocr_paddle_fullpage.json") or {}).get("S2", {})}
    cov = {}
    for rid in IDS:
        try:
            tm = typed_marks(rid, eng)
        except FileNotFoundError:
            continue
        cov[rid] = {"marks": len(tm), "kks_inside": sum(m["kks_inside"] > 0 for m in tm),
                    "kks_within_50": sum(m["kks_near_50"] > 0 for m in tm),
                    "kks_within_100": sum(m["kks_near_100"] > 0 for m in tm)}
    n = sum(c["marks"] for c in cov.values())
    ev["D4"][eng] = {
        "text_step_s": {r: v.get("ocr_s") for r, v in times.items()},
        "per_drawing": cov,
        "kks_inside_rate": round(sum(c["kks_inside"] for c in cov.values()) / n, 3) if n else None,
        "kks_within_50_rate": round(sum(c["kks_within_50"] for c in cov.values()) / n, 3) if n else None,
        "kks_within_100_rate": round(sum(c["kks_within_100"] for c in cov.values()) / n, 3) if n else None,
    }

# D5: Stage 3 against marks (marked valve excluded = false Exclude)
s3 = {"decided": Counter(), "marked_valves": 0, "marked_valves_excluded": 0, "marked_valves_included": 0}
for rid in IDS:
    dec = load(f"stage3_{rid}.json")
    if dec is None:
        continue
    for d in dec:
        s3["decided"][d["status"]] += 1
        if any(centre_in(d["bbox_px"], expand(m["bbox_px"], 0.5)) for m in typed[rid]):
            s3["marked_valves"] += 1
            s3["marked_valves_excluded"] += d["status"] == "Exclude"
            s3["marked_valves_included"] += d["status"] == "Include"
s3["decided"] = dict(s3["decided"])
if s3["marked_valves"]:
    s3["marked_valves_excluded_rate"] = round(s3["marked_valves_excluded"] / s3["marked_valves"], 3)
ev["D5"]["against_marks"] = s3

# Local precision review (format of review_result.json; see its "meta" for who judged it)
if review_path:
    raw = json.load(open(review_path))
    rev = raw["regions"] if isinstance(raw, dict) else raw
    prec = defaultdict(lambda: [0, 0, 0])          # correct, real symbol (any type), judged
    verdicts = Counter()
    for r in rev:
        for b in r["boxes"]:
            if not b["shown"]:
                continue
            groups = [b["src"], f"{b['src']}@{r['drawing']}"]
            if b["src"] == "rfdetr":
                groups.append("rfdetr:" + ("valve" if b["type"] in VALVE_TYPES else
                                           "instrument" if b["type"] in INSTRUMENT_TYPES else "other"))
                if b["type"] in VALVE_TYPES | INSTRUMENT_TYPES:
                    groups.append("rfdetr:valve+instrument")
            for g in groups:
                prec[g][0] += not b["wrong"]
                prec[g][1] += b.get("real_symbol", not b["wrong"])
                prec[g][2] += 1
        for d in r["stage3"]:
            verdicts[d["verdict"]] += 1
    ev["precision_review"] = {
        "judged_by": raw.get("meta", {}).get("judged_by", "owner") if isinstance(raw, dict) else "owner",
        "regions": len(rev),
        "precision": {k: {"correct": c, "real_symbol": rs, "judged": n,
                          "precision": round(c / n, 3) if n else None,
                          "localisation_precision": round(rs / n, 3) if n else None}
                      for k, (c, rs, n) in sorted(prec.items())},
        "stage3_verdicts": dict(verdicts)}
    rated = verdicts["correct"] + verdicts["wrong"]
    ev["D5"]["review"] = {"rated": rated, "correct_rate": round(verdicts["correct"] / rated, 3) if rated else None}

save_result("tv1_evaluation.json", ev)
print(json.dumps(ev, indent=1)[:6000])
