"""Per-tile OCR speed on a synthetic 1280 px tile: PaddleOCR server/mobile, thread counts, RapidOCR."""
import sys
import time

import fitz
import numpy as np

from common import save_result


def tile():
    doc = fitz.open()
    p = doc.new_page(width=307, height=307)   # 1280 px at 300 DPI
    rng = np.random.default_rng(1)
    for i in range(40):
        x, y = rng.uniform(5, 250), rng.uniform(10, 300)
        p.insert_text((x, y), f"10LAB{i:02d}AA{i:03d}" if i % 2 else "PT", fontsize=6, rotate=0)
    for i in range(30):
        p.draw_line((rng.uniform(0, 307), rng.uniform(0, 307)), (rng.uniform(0, 307), rng.uniform(0, 307)))
    pix = p.get_pixmap(dpi=300, colorspace=fitz.csGRAY)
    g = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w)
    return np.dstack([g] * 3)


img = tile()
res = {}
which = sys.argv[1]
if which.startswith("paddle"):
    from paddleocr import PaddleOCR
    _, size, threads = which.split("_")
    ocr = PaddleOCR(text_detection_model_name=f"PP-OCRv5_{size}_det", text_recognition_model_name=f"PP-OCRv5_{size}_rec",
                    use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=True,
                    device="cpu", cpu_threads=int(threads))
    ocr.predict(img)
    t = time.perf_counter()
    for _ in range(3):
        out = ocr.predict(img)
    res = {"s_per_tile": round((time.perf_counter() - t) / 3, 2), "tokens": len(out[0]["rec_texts"])}
elif which.startswith("rapidocr"):
    from rapidocr import ModelType, OCRVersion, RapidOCR
    _, ver, size = which.split("_")
    v = {"v5": OCRVersion.PPOCRV5, "v6": OCRVersion.PPOCRV6}[ver]
    m = {"server": ModelType.SERVER, "mobile": ModelType.MOBILE, "small": ModelType.SMALL}[size]
    ocr = RapidOCR(params={"Det.ocr_version": v, "Det.model_type": m, "Rec.ocr_version": v, "Rec.model_type": m})
    ocr(img)
    t = time.perf_counter()
    for _ in range(3):
        out = ocr(img)
    res = {"s_per_tile": round((time.perf_counter() - t) / 3, 2), "tokens": len(out.txts or [])}
print(which, res)
