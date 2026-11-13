"""Model call failures: timeout, API down, bad key, bad reply (no real calls).

httpx.post is replaced by a fake, so these tests cost nothing and need no key.
"""

import httpx
import pytest
from PIL import Image

from pid_scope import config
from pid_scope.core import model_adapter
from pid_scope.core.model_adapter import ModelCallError, ask_model
from pid_scope.core.models import ModelSpec, Tile
from pid_scope.core.read_drawing import read_tile

SPEC = ModelSpec(name="fake", openrouter_id="fake/model", box_format="pixel_xyxy")
IMAGE = Image.new("RGB", (100, 100), "white")


def reply(content: str) -> httpx.Response:
    body = {"choices": [{"message": {"content": content}}], "usage": {"cost": 0.001}}
    return httpx.Response(200, json=body)


@pytest.fixture
def server(monkeypatch):
    """Answers each model call with the next prepared response (or raises it)."""
    answers, calls = [], []

    def fake_post(url, **kwargs):
        calls.append(url)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(model_adapter.httpx, "post", fake_post)
    monkeypatch.setattr(model_adapter.time, "sleep", lambda seconds: None)  # no real waiting
    return answers, calls


def ask():
    return ask_model(SPEC, "prompt", IMAGE, "key", timeout_seconds=1, max_output_tokens=100)


def test_timeout_is_retried_then_reported(server):
    answers, calls = server
    answers.extend([httpx.ReadTimeout("slow")] * model_adapter.MAX_ATTEMPTS)
    with pytest.raises(ModelCallError, match="network error"):
        ask()
    assert len(calls) == model_adapter.MAX_ATTEMPTS


def test_api_down_then_back_succeeds(server):
    answers, calls = server
    answers.extend([httpx.Response(503, text="down"), httpx.ConnectError("refused"), reply('{"items": []}')])
    text, stats = ask()
    assert text == '{"items": []}' and stats.cost_usd == 0.001 and len(calls) == 3


def test_bad_key_is_not_retried(server):
    answers, calls = server
    answers.append(httpx.Response(401, text="invalid key"))
    with pytest.raises(ModelCallError, match="HTTP 401"):
        ask()
    assert len(calls) == 1  # retrying cannot fix a bad key


def test_empty_reply_is_an_error(server):
    server[0].append(reply(""))
    with pytest.raises(ModelCallError, match="empty reply"):
        ask()


def tile_read(server, content: str):
    server[0].append(reply(content))
    tile = Tile(image=IMAGE, x_offset=1000, y_offset=0)
    return read_tile(tile, SPEC, "{width} {height}", "key", config.load_settings())


def test_unreadable_reply_fails_the_tile_not_the_program(server):
    items, stats = tile_read(server, "Sorry, I cannot help with that.")
    assert items == [] and stats.error.startswith("unreadable reply")


def test_broken_entries_are_skipped_and_good_ones_kept(server):
    content = ('{"items": ['
               '{"id": 1, "class": "valve", "box": [10, 10, 30, 30], "tag": "HV-1"},'
               '{"id": 2, "class": "valve"},'                          # no box
               '{"id": 3, "class": "spaceship", "box": [1, 1, 5, 5]},'  # unknown class
               '{"id": "x", "class": "valve", "box": [1, 1, 5, 5]}]}')  # bad id
    items, stats = tile_read(server, content)
    assert [(item.id, item.tag) for item in items] == [(1, "HV-1")]
    assert items[0].box.xmin == 1010  # tile offset added
    assert stats.error == ""
