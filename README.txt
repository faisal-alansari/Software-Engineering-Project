P&ID GT KKS-tag detection dataset (Label Studio project 2 "P&ID training", tasks 1-50, M11-GT sheets only)
Exported: 2026-11-16 from Label Studio (local, http://127.0.0.1:8080)

Contents
- images/            50 original GT drawings (PNG, as uploaded to Label Studio; file names carry Label Studio's 8-char upload prefix)
- labels/            50 YOLO label files (one per image, same stem). Format per line: class x_center y_center width height (normalised 0-1)
- classes.txt        35 class names exported by Label Studio (alphabetical). ONLY TWO ARE USED:
                       4  = Control Valve   (1318 boxes)  -> KKS tags whose equipment code starts with "AA"
                       15 = Instrument DCS  (1257 boxes)  -> all other KKS tag frames (instruments CT/CP/CF/CL/CG/CY/CS/CQ..., and equipment AP/AT/AH/AN/AC/BB/BP/GH...)
                     Remap 4->0 and 15->1 for a clean 2-class dataset.
- notes.json         Label Studio YOLO export metadata
- annotations_full.json  Full Label Studio JSON export of the 50 submitted annotations (backup; box coords in % of image, original_width/height included)
- task_to_image.tsv  Label Studio task id -> image file name

Totals: 50 images, 2575 boxes. All 50 tasks submitted (reviewed by the user). ST sheets (tasks 51-75, M10-CEST) are NOT included and not annotated yet.
What a box covers: the whole KKS tag frame (function row if present, system code row e.g. 11MBL10, equipment code row e.g. AA421 with side letter cell, location row e.g. UMB). Pipe tags (BRxxx, text on a line without closed frame) are intentionally NOT boxed.
Image sizes vary a lot (about 3,500 px up to 19,000 px wide); tiling is needed for training. Tasks 32 and 37 are portrait/rotated sheets.
Related pages that must stay in the same split: 4-6 (hydraulic oil for fuel oil p1-3), 7-12 (fuel oil system p1-6), 15-16, 18-19, 20-22, 23-24, 33-34, 35-36, 42-43 (air intake p1-2), 49-50 (wet compression BL1/BL2).
