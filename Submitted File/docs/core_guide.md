# Core Guide

How the core turns a drawing into results, step by step. Each step is one file in `src/pid_scope/core/`. Start with `pipeline.py`: `process_page()` processes an already rendered page (prepare for detection → find tags → read tags). `process_file()` first loads an image or renders PDF pages; the web upload path also calls `load_pages()` before the worker.

**Current stage (19 Nov 2026):** a fine-tuned YOLO11s model finds the KKS tag frames on GT drawings, OCR reads the code in each one, every tag starts as Include, and the user excludes what is not wanted before export. There are no selection criteria. How the model was trained: `training/README.md`.

## The steps

| # | Step | File | What it decides, and why |
|---|---|---|---|
| 1 | Prepare the page | `prepare_image.py` | Turns an image or each PDF page into a picture (PDF at 300 DPI, long side capped at 20,000 px for the few huge pages). For the detector, the page is made greyscale and shrunk so its short side is 3,508 px (A3 at 300 DPI), never enlarged: the drawings were scanned at very different resolutions, and this brings tags to a similar size. Tile positions are evenly spaced 1,024 px tiles with at least 256 px overlap, so every tag (at most 207 px) is whole in at least one tile. **These rules repeat the training code exactly**; `tests/core/test_same_as_training.py` checks it. |
| 2 | Find the tag frames | `detect_tags.py` | Ultralytics is imported in offline mode (no connectivity check, telemetry or automatic dependency installation). The local YOLO model finds tags in every tile. On one spot it keeps only the strongest box, whatever its class, so one tag does not get two boxes. Boxes are moved back to page pixels. Overlapping tiles see a tag near their shared strip 2–4 times; whole boxes win over boxes cut by a tile edge, then the more confident one, and a box mostly inside a kept box is dropped. Boxes are collected down to confidence 0.01, merged, and only then cut at 0.25: training scored the model this way. 0.25 was chosen from the validation tile analysis because a missed tag is worse than an extra box the user can exclude. Each item has a class (Control Valve = KKS code `AA…`, Instrument DCS = every other tag) and a confidence. |
| 3 | Read the KKS code | `read_tags.py` | Cuts each tag out with a small margin, brings it to 48–160 px height, and reads its text lines with RapidOCR (PP-OCRv5 mobile). Lines get roles by pattern: system code (`MBV21`, `11MBL10`) then equipment code (`AA421`, `CP503`); letters and digits OCR confuses (O/0, I/1, S/5, B/8) are corrected by position. The tag is "system equipment". If a part is missing, the tag stays empty for the user to type. Sideways tags are read again turned by 90°. The text does not change the class. |
| 4 | Mark and export (after the user approves) | `marking_export.py` | Called by the website after approval. Writes a copy of the original page as PDF with one mark around the **tag frame** of every Include item, blue for valve tags and pink for instrument tags (colours in `[export]` of `config/settings.toml`), plus one CSV of all items (file name, page, type, tag, final status). Pixel boxes are turned into PDF points by comparing the page image's width with the page's width, and the page's stored rotation is respected, so marks land on the right place. A PNG/JPG upload becomes a one-page PDF of the same size. The uploaded file is never changed. |

Every found tag starts as **Include** (`INITIAL_STATUS` in `pipeline.py`). The user can set Exclude, type or correct the tag, or mark a box as "not a tag" (a false detection).

## Supporting files

| File | Role |
|---|---|
| `models.py` | The data shapes all steps share: `Box`, `Item`, `FinalItem`, `Settings`, `ReadResult`. |
| `src/pid_scope/config.py` | Loads `config/settings.toml` and the website's environment values from `.env`. |

## Settings that change behaviour

All in `config/settings.toml`: `pdf_dpi`, `max_page_px` (step 1); `[detector]` model file, `confidence`, `collect_confidence`, `agnostic_nms`, `target_short_side`, `tile_size`, `tile_overlap`, `merge_overlap`, `edge_px`, `batch_size` (steps 1–2; the size and tile values must match the training settings); `[ocr]` `enabled`, `padding`, `min_height_px`, `max_height_px` (step 3); `[export]` colours, line width, padding (step 4).

## History

The core first read synthetic drawings with Gemini 3.8 Flash and applied the equipment-selection criteria (Include / Exclude / Review). That version is kept under the git tag `gemini-final`; earlier experiments (connections, line tracing, model ladder) under `experiments-final`. Earlier tags are repository provenance outside this package. The relevant decisions and results are summarised in `Implementation_Report.md` and `Architecture_Deviations.md`. File references in this guide are relative to the package root unless the step table identifies a file under `src/pid_scope/core/`.
