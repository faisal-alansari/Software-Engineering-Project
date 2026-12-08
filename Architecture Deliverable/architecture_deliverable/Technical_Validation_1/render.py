"""Canonical rendering (ADR-022): min(native DPI, 300), grayscale, visible page frame."""
import fitz
import numpy as np

CAP_DPI = 300


def native_dpi(page):
    best = None
    for info in page.get_image_info():
        w_pt = info["bbox"][2] - info["bbox"][0]
        if w_pt > 0 and (best is None or info["width"] * info["height"] > best[1]):
            # width in image pixels over the image's extent along the same page axis
            tf = info["transform"]
            extent_pt = max(abs(tf[0]), abs(tf[1]))
            best = (info["width"] / (extent_pt / 72), info["width"] * info["height"])
    return best[0] if best else None


def render_dpi(page):
    nd = native_dpi(page)
    return CAP_DPI if nd is None else min(round(nd), CAP_DPI)


def render_gray(page, dpi, annots=True):
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY, annots=annots)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w).copy()
