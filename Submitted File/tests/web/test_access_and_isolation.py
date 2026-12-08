"""Access code and session isolation (NFR-05)."""

from fastapi.testclient import TestClient

from pid_scope.web.app import create_app
from tests.web.conftest import InlineWorker, fake_result, make_settings, upload_png


def test_other_session_cannot_see_or_change_a_drawing(client, drawing):
    with TestClient(client.app) as stranger:  # a second browser: its own cookie
        assert stranger.get("/api/drawings").json() == []
        assert stranger.get(f"/api/drawings/{drawing['id']}").status_code == 404
        item = drawing["items"][0]["id"]
        assert stranger.patch(f"/api/items/{item}", json={"status": "Exclude"}).status_code == 404
        assert stranger.get(f"/drawings/{drawing['id']}/image").status_code == 404
        assert stranger.post(f"/api/drawings/{drawing['id']}/approve", json={}).status_code == 404


def test_access_code_is_required(tmp_path):
    settings = make_settings(tmp_path, access_code="secret-code")
    with TestClient(create_app(settings, reader=fake_result, worker_class=InlineWorker)) as client:
        assert client.get("/", follow_redirects=False).headers["location"] == "/login"
        assert client.get("/api/drawings").status_code == 401
        assert upload_png(client).status_code == 303 and client.get("/api/drawings").status_code == 401
        assert client.get("/health").status_code == 200  # the platform's health check needs no code

        assert client.post("/login", data={"code": "wrong"}).status_code == 401
        assert client.post("/login", data={"code": "secret-code"}, follow_redirects=False).status_code == 303
        assert client.get("/api/drawings").status_code == 200
