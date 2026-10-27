"""OQ11 / gate X: export timing and interactive latency of 6 sessions while an export and a real
AI process run. Uses real drawings (local only); writes numbers only to results/.
Usage: load_test.py <A3 drawing ID> <A1 drawing ID> <ai_load_cmd...> (IDs from the TV1 registry)"""
import asyncio
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent / "tests"))
from conftest import BASE, ENV, PORT, ROOT, make_pdf, sql  # noqa: E402

RESULTS = ROOT / "results"
WINDOW_S = 60
N_SESSIONS = 6


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))], 3)


def summary(xs):
    return {"n": len(xs), "p50_s": pct(xs, 50), "p95_s": pct(xs, 95), "max_s": round(max(xs), 3)}


async def ready_session(client, pdf_bytes, name="x.pdf"):
    r = await client.post("/api/drawings", files={"file": (name, pdf_bytes, "application/pdf")})
    d = r.json()["drawing_ids"][0]
    while (await client.get(f"/api/drawings/{d}")).json()["status"] != "In review":
        await asyncio.sleep(0.5)
    items = (await client.get(f"/api/drawings/{d}/items")).json()
    return d, [i["id"] for i in items]


async def interactive_user(client, d, items, stop, lat):
    while not stop.is_set():
        for kind, call in [("list", lambda: client.get("/api/drawings")),
                           ("drawing", lambda: client.get(f"/api/drawings/{d}")),
                           ("items", lambda: client.get(f"/api/drawings/{d}/items")),
                           ("edit", lambda: client.patch(f"/api/drawings/{d}/items/{random.choice(items)}",
                                                         json={"final_status": random.choice(["Include", "Exclude"])}))]:
            t = time.perf_counter()
            r = await call()
            lat.setdefault(kind, []).append(time.perf_counter() - t)
            assert r.status_code == 200, (kind, r.status_code)
            await asyncio.sleep(random.uniform(0.5, 1.5))     # think time


async def exporter(client, d, stop, times):
    while not stop.is_set():
        t = time.perf_counter()
        r = await client.get(f"/api/drawings/{d}/export.pdf")
        assert r.status_code == 200
        times.append(time.perf_counter() - t)


async def main(a3_pdf, a1_pdf, ai_cmd):
    out = {"uvicorn_processes": 1, "sessions": N_SESSIONS, "window_s": WINDOW_S}
    async with httpx.AsyncClient(base_url=BASE, timeout=120) as owner:
        drawings = {"A3": await ready_session(owner, Path(a3_pdf).read_bytes()),
                    "A1": await ready_session(owner, Path(a1_pdf).read_bytes())}
        # 1. export timing, no other load (10 runs each)
        exp = {}
        for size, (d, _) in drawings.items():
            for fmt in ("csv", "pdf"):
                ts, nbytes = [], 0
                for _ in range(10):
                    t = time.perf_counter()
                    r = await owner.get(f"/api/drawings/{d}/export.{fmt}")
                    ts.append(time.perf_counter() - t)
                    nbytes = len(r.content)
                exp[f"{size}_{fmt}"] = {**summary(ts), "bytes": nbytes}
        out["export_idle"] = exp
        out["drawings"] = {"A3": sys.argv[1], "A1": sys.argv[2]}
        out["original_pdf_bytes"] = {"A3": Path(a3_pdf).stat().st_size, "A1": Path(a1_pdf).stat().st_size}

        users = [httpx.AsyncClient(base_url=BASE, timeout=120) for _ in range(N_SESSIONS)]
        sessions = [await ready_session(u, make_pdf()) for u in users]

        for condition in ("idle", "ai_and_export"):
            stop, lat, export_times = asyncio.Event(), {}, []
            ai = subprocess.Popen(ai_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) \
                if condition != "idle" else None
            tasks = [asyncio.create_task(interactive_user(u, d, items, stop, lat))
                     for u, (d, items) in zip(users, sessions)]
            if condition != "idle":
                tasks.append(asyncio.create_task(exporter(owner, drawings["A1"][0], stop, export_times)))
            await asyncio.sleep(WINDOW_S)
            stop.set()
            await asyncio.gather(*tasks)
            if ai:
                ai.terminate()
                ai.wait()
            all_lat = [x for xs in lat.values() for x in xs]
            out[f"interactive_{condition}"] = {"all": summary(all_lat), **{k: summary(v) for k, v in lat.items()}}
            if export_times:
                out[f"interactive_{condition}"]["concurrent_A1_pdf_export"] = summary(export_times)
        for u in users:
            await u.aclose()
    (RESULTS / "oq11_export_load.json").write_text(json.dumps(out, indent=2, sort_keys=True))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "tv2app.api:api", "--port", str(PORT),
                            "--log-level", "warning"], cwd=ROOT, env=ENV)
    worker = subprocess.Popen([sys.executable, "-m", "tv2app.worker"], cwd=ROOT, env=ENV)
    try:
        time.sleep(4)
        reg = json.load(open(Path.home() / "pid_tv_data" / "registry.json"))
        asyncio.run(main(reg[sys.argv[1]]["original"], reg[sys.argv[2]]["original"], sys.argv[3:]))
    finally:
        worker.terminate()
        api.terminate()
