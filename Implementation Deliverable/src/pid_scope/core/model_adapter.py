"""The single place where the system talks to an LLM.

All models are called through OpenRouter, which offers many providers behind
one API. Swapping the model is a change in config/models.toml, not in code.
This file also turns each model's box format into plain pixels, because
model families report positions differently.
"""

import base64
import io
import json
import re
import time

import httpx
from PIL import Image

from pid_scope.core.models import Box, CallStats, ModelSpec

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 3


class ModelCallError(RuntimeError):
    """The model could not be reached or gave no usable answer."""


def ask_model(spec: ModelSpec, prompt: str, image: Image.Image, api_key: str,
              timeout_seconds: float, max_output_tokens: int,
              reply_schema: dict | None = None) -> tuple[str, CallStats]:
    """Send one image and prompt to the model and return its text reply.

    With `reply_schema`, the provider is told the exact JSON shape to return,
    so the reply is always valid JSON (e.g. a tag like 4"-US-5949 with an inch
    mark cannot break it).
    """
    payload = {
        "model": spec.openrouter_id,
        "temperature": 0,  # same input -> as close to the same answer as possible
        "max_tokens": max_output_tokens,  # stops a looping reply from running on
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": _as_data_url(image)}},
            ],
        }],
        "usage": {"include": True},  # ask OpenRouter to report the real cost
    }
    if spec.reasoning is not None:
        payload["reasoning"] = spec.reasoning
    if reply_schema is not None and spec.structured_output:
        payload["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "reply", "strict": True, "schema": reply_schema},
        }
    headers = {"Authorization": f"Bearer {api_key}"}

    started = time.monotonic()
    last_problem = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = httpx.post(OPENROUTER_URL, json=payload, headers=headers, timeout=timeout_seconds)
        except httpx.HTTPError as error:
            last_problem = f"network error: {error}"
        else:
            if response.status_code == 200:
                return _read_reply(spec, response.json(), time.monotonic() - started)
            last_problem = f"HTTP {response.status_code}: {response.text[:300]}"
            if response.status_code not in RETRYABLE_STATUS:
                break  # e.g. bad key or bad request: retrying will not help
        if attempt < MAX_ATTEMPTS:
            time.sleep(2 ** attempt)  # wait a little longer after each failure
    raise ModelCallError(f"{spec.name}: {last_problem}")


def _read_reply(spec: ModelSpec, body: dict, seconds: float) -> tuple[str, CallStats]:
    if "error" in body:
        raise ModelCallError(f"{spec.name}: {body['error']}")
    choices = body.get("choices") or []
    text = (choices[0].get("message", {}).get("content") or "") if choices else ""
    usage = body.get("usage") or {}
    stats = CallStats(
        model=spec.name,
        seconds=seconds,
        input_tokens=usage.get("prompt_tokens", 0),
        output_tokens=usage.get("completion_tokens", 0),
        cost_usd=float(usage.get("cost") or 0.0),
        provider=body.get("provider", ""),
    )
    if not text:
        raise ModelCallError(f"{spec.name}: empty reply")
    return text, stats


def _as_data_url(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def parse_json_reply(text: str) -> dict:
    """Get the JSON object out of a reply, even if the model wrapped it in ``` fences or added text.

    Only the first complete JSON object is used; anything after it (a note,
    or a repeated second object) is ignored instead of failing the tile.
    """
    cleaned = re.sub(r"```(?:json)?", "", text)
    start = cleaned.find("{")
    if start == -1:
        raise ValueError("no JSON object in reply")
    reply, _ = json.JSONDecoder().raw_decode(cleaned[start:])
    if not isinstance(reply, dict):
        raise ValueError("reply is not a JSON object")
    return reply


def to_pixel_box(raw: list, box_format: str, width: int, height: int) -> Box:
    """Convert a box from the model's format into pixels of the image it saw."""
    a, b, c, d = (float(value) for value in raw[:4])
    if box_format == "norm1000_xyxy":
        x1, y1, x2, y2 = a * width / 1000, b * height / 1000, c * width / 1000, d * height / 1000
    elif box_format == "norm1000_yxyx":
        x1, y1, x2, y2 = b * width / 1000, a * height / 1000, d * width / 1000, c * height / 1000
    elif box_format == "pixel_xyxy":
        x1, y1, x2, y2 = a, b, c, d
    else:
        raise ValueError(f"unknown box format: {box_format}")
    # Models sometimes swap corners or step outside the image; fix both.
    x1, x2 = sorted((x1, x2))
    y1, y2 = sorted((y1, y2))
    return Box(max(0.0, x1), max(0.0, y1), min(float(width), x2), min(float(height), y2))
