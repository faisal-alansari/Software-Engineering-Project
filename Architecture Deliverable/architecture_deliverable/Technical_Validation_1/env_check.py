"""TV1 part 7 / OQ19: can PyTorch (RF-DETR, OWLv2) and PaddlePaddle (PP-OCRv5) run in one
Python 3.13 process on this Mac? Uses a synthetic image only."""
import importlib.metadata as md
import platform
import sys
import time
import traceback

import fitz
import numpy as np

from common import PeakRSS, save_result


def synthetic_image():
    doc = fitz.open()
    page = doc.new_page(width=600, height=300)
    page.draw_circle((150, 150), 40, width=2)
    page.draw_line((0, 150), (110, 150), width=2)
    page.draw_line((190, 150), (600, 150), width=2)
    page.insert_text((300, 120), "10LAB20AA101", fontsize=18)
    page.insert_text((130, 156), "PT", fontsize=14)
    pix = page.get_pixmap(dpi=300)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3].copy()


order = sys.argv[1] if len(sys.argv) > 1 else "torch_first"
img = synthetic_image()
out = {"order": order, "python": platform.python_version(), "machine": platform.machine(),
       "versions": {p: md.version(p) for p in ["torch", "torchvision", "rfdetr", "transformers",
                                                "paddlepaddle", "paddleocr", "paddlex", "rapidocr",
                                                "onnxruntime", "opencv-python-headless", "scikit-image",
                                                "skan", "scipy", "numpy", "pymupdf", "pydantic"]},
       "steps": {}}


def step(name, fn):
    t = time.perf_counter()
    try:
        res = fn()
        out["steps"][name] = {"ok": True, "seconds": round(time.perf_counter() - t, 2), **(res or {})}
    except Exception as e:
        out["steps"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
        traceback.print_exc()


def run_torch():
    import torch
    from models import load_rfdetr, load_owlv2
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    det = load_rfdetr(dev)
    d = det.predict(img, threshold=0.3)
    proc, owl = load_owlv2(dev)
    inputs = proc(images=img, query_images=img[100:400, 300:700], return_tensors="pt").to(dev)
    with torch.no_grad():
        owl.image_guided_detection(**inputs)
    return {"device": dev, "rfdetr_detections": int(len(d))}


def run_paddle():
    from models import load_paddleocr
    ocr = load_paddleocr()
    res = ocr.predict(img)
    texts = res[0]["rec_texts"] if res else []
    return {"tokens": len(texts), "synthetic_tag_read": "10LAB20AA101" in "".join(texts).replace(" ", "")}


with PeakRSS() as mem:
    if order == "torch_first":
        step("torch_models", run_torch)
        step("paddle_ocr", run_paddle)
    else:
        step("paddle_ocr", run_paddle)
        step("torch_models", run_torch)
out["peak_rss_gb"] = mem.peak_gb
out["all_ok"] = all(s["ok"] for s in out["steps"].values())
save_result(f"env_check_{order}.json", out)
print({k: v for k, v in out.items() if k != "versions"})
