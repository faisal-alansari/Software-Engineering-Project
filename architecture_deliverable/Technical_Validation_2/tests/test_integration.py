"""TV2 scenarios: API -> PostgreSQL -> Procrastinate worker, including failure cases.
Gate Q (preregistered): stalled job -> Failed <= 120 s after worker restart; hung job -> Failed
<= time limit + 30 s; no orphan drawing or job after a forced rollback."""
import subprocess
from pathlib import Path
import time

import httpx

from conftest import BASE, CONNINFO, METRICS, ROOT, make_pdf, sql, wait_status

PDF = "application/pdf"


def upload(client, data, mode="succeed", **extra):
    return client.post("/api/drawings", files={"file": ("x.pdf", data, PDF)},
                       data={"mode": mode, **{k: str(v).lower() for k, v in extra.items()}})


def test_save_and_retrieve(client, worker):
    t0 = time.time()
    r = upload(client, make_pdf(pages=2))
    assert r.status_code == 201
    ids = r.json()["drawing_ids"]
    assert len(ids) == 2
    for d in ids:
        st, _ = wait_status(client, d, {"In review", "Failed"}, 60)
        assert st["status"] == "In review", st
        items = client.get(f"/api/drawings/{d}/items").json()
        assert len(items) == 200
        db_count = sql("select count(*) from item where drawing_id = %s", d)[0][0]
        assert db_count == 200
        job = sql("select j.status from drawing d join procrastinate_jobs j on j.id = d.job_id where d.id = %s", d)
        assert job[0][0] == "succeeded"
    METRICS["save_retrieve"] = {"passed": True, "pages": 2, "items_per_page": 200,
                                "upload_to_both_in_review_s": round(time.time() - t0, 2)}


def test_status_edit_writes_change_log(client, worker):
    d = upload(client, make_pdf()).json()["drawing_ids"][0]
    wait_status(client, d, {"In review"}, 60)
    item = client.get(f"/api/drawings/{d}/items").json()[0]
    r = client.patch(f"/api/drawings/{d}/items/{item['id']}", json={"final_status": "Include"})
    assert r.status_code == 200
    assert sql("select count(*) from change_log where item_id = %s", item["id"])[0][0] == 1
    assert client.patch(f"/api/drawings/{d}/items/{item['id']}", json={"final_status": "Maybe"}).status_code == 422
    METRICS["status_edit"] = {"passed": True}


def test_transactional_deferral_rollback(client, worker):
    before = sql("select (select count(*) from drawing), (select count(*) from procrastinate_jobs)")[0]
    r = upload(client, make_pdf(pages=3), fail_after_defer=True)
    assert r.status_code == 500
    after = sql("select (select count(*) from drawing), (select count(*) from procrastinate_jobs)")[0]
    assert after == before, (before, after)
    METRICS["transactional_deferral_OQ15"] = {"passed": True, "drawings_and_jobs_before": list(before),
                                              "after_forced_rollback": list(after)}


def test_invalid_uploads_store_nothing(client, worker):
    before = sql("select count(*) from drawing")[0][0]
    cases = {
        "not_pdf": (b"hello world", 415),
        "corrupt_pdf": (b"%PDF-1.7 garbage", 422),
        "too_many_pages": (make_pdf(pages=11), 422),
        "too_large": (b"%PDF-" + b"0" * (20 * 1024 * 1024 + 1), 413),
    }
    observed = {}
    for name, (data, code) in cases.items():
        r = upload(client, data)
        observed[name] = r.status_code
        assert r.status_code == code, (name, r.status_code, r.text)
    assert sql("select count(*) from drawing")[0][0] == before
    METRICS["invalid_uploads"] = {"passed": True, "status_codes": observed}


def test_job_exception_fails_without_retry_then_user_retry(client, worker):
    d = upload(client, make_pdf(), mode="raise").json()["drawing_ids"][0]
    st, secs = wait_status(client, d, {"Failed", "In review"}, 60)
    assert st["status"] == "Failed" and "injected" in st["error"]
    time.sleep(5)
    assert client.get(f"/api/drawings/{d}").json()["status"] == "Failed"
    attempts = sql("select j.attempts from drawing d join procrastinate_jobs j on j.id = d.job_id where d.id = %s", d)[0][0]
    assert attempts == 1
    assert client.post(f"/api/drawings/{d}/retry").status_code == 200
    st2, retry_s = wait_status(client, d, {"In review", "Failed"}, 60)
    assert st2["status"] == "In review"
    METRICS["exception_no_auto_retry"] = {"passed": True, "attempts": attempts,
                                          "failed_after_s": round(secs, 2), "retry_to_in_review_s": round(retry_s, 2)}


def test_time_limit_hung_job(client, worker):
    """OQ10: a hung step is ended by the watchdog (limit shortened to 10 s for the test)."""
    d = upload(client, make_pdf(), mode="hang").json()["drawing_ids"][0]
    wait_status(client, d, {"Processing"}, 30)
    t0 = time.time()
    st, _ = wait_status(client, d, {"Failed"}, 10 + 30 + 5)
    failed_s = time.time() - t0
    assert st["error"] == "timed out"
    worker.proc.wait(10)
    exit_code = worker.proc.returncode
    t1 = time.time()
    worker.start()                     # supervisor restart (Phase 6); recovery closes the job
    while sql("select j.status from drawing d join procrastinate_jobs j on j.id = d.job_id where d.id = %s", d)[0][0] == "doing":
        assert time.time() - t1 < 120
        time.sleep(1)
    job_closed_s = time.time() - t1
    assert failed_s <= 10 + 30
    METRICS["time_limit_OQ10"] = {"passed": True, "limit_s": 10, "processing_to_failed_s": round(failed_s, 2),
                                  "worker_exit_code": exit_code,
                                  "restart_to_job_closed_s": round(job_closed_s, 2)}


def test_worker_crash_stalled_job(client, worker):
    """OQ9: kill -9 during processing; the restarted worker detects the stalled job."""
    d = upload(client, make_pdf(), mode="slow120").json()["drawing_ids"][0]
    wait_status(client, d, {"Processing"}, 30)
    time.sleep(2)
    worker.kill9()
    t0 = time.time()
    worker.start()
    st, _ = wait_status(client, d, {"Failed", "In review"}, 150)
    detect_s = time.time() - t0
    assert st["status"] == "Failed" and st["error"] == "worker stopped during processing"
    job = sql("select j.status from drawing d join procrastinate_jobs j on j.id = d.job_id where d.id = %s", d)[0][0]
    assert job == "failed"
    assert detect_s <= 120
    METRICS["worker_crash_OQ9"] = {"passed": True, "restart_to_failed_s": round(detect_s, 2),
                                   "heartbeat_timeout_s": 30, "procrastinate_job_status": job}


def test_cross_session_isolation(client, worker):
    d = upload(client, make_pdf()).json()["drawing_ids"][0]
    wait_status(client, d, {"In review"}, 60)
    item = client.get(f"/api/drawings/{d}/items").json()[0]["id"]
    with httpx.Client(base_url=BASE, timeout=30) as other:
        codes = {
            "get": other.get(f"/api/drawings/{d}").status_code,
            "items": other.get(f"/api/drawings/{d}/items").status_code,
            "edit": other.patch(f"/api/drawings/{d}/items/{item}", json={"final_status": "Exclude"}).status_code,
            "retry": other.post(f"/api/drawings/{d}/retry").status_code,
            "export_csv": other.get(f"/api/drawings/{d}/export.csv").status_code,
            "export_pdf": other.get(f"/api/drawings/{d}/export.pdf").status_code,
        }
        listed = other.get("/api/drawings").json()
    assert set(codes.values()) == {404} and listed == []
    METRICS["cross_session_isolation"] = {"passed": True, "status_codes": codes}


def test_database_down_returns_503(client, worker):
    pg = ["/opt/homebrew/opt/postgresql@18/bin/pg_ctl", "-D", "/opt/homebrew/var/postgresql@18"]
    env = {"LC_ALL": "en_US.UTF-8", "PATH": "/usr/bin:/bin"}
    subprocess.run(pg + ["stop", "-m", "fast"], check=True, env=env, capture_output=True)
    try:
        down = client.get("/api/drawings").status_code
    finally:
        subprocess.run(pg + ["-l", str(Path.home() / "pid_tv_data" / "postgres.log"),
                             "-o", "-c listen_addresses=localhost -p 5432", "start", "-w"],
                       check=True, env=env, capture_output=True)
    time.sleep(2)
    up = client.get("/api/drawings").status_code
    assert down == 503 and up == 200
    METRICS["database_down"] = {"passed": True, "while_down": down, "after_restart": up}


def test_watchdog_exits_even_if_status_update_fails(monkeypatch):
    """Added after review: with the database down (or the drawing deleted) the watchdog must still
    end the worker process, so a hung pipeline cannot keep the only worker busy."""
    from tv2app import jobs

    def db_down(*args):
        raise RuntimeError("database unavailable")

    exits = []
    monkeypatch.setattr(jobs, "set_status", db_down)
    monkeypatch.setattr(jobs.os, "_exit", exits.append)
    jobs.Watchdog("drawing", 1)._expire("drawing")
    assert exits == [70]
