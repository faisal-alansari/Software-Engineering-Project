# Architecture Deviations

**Project:** P&ID KKS Tag Review (AI-assisted P&ID equipment scope)
**Written:** 14 November 2026; **rewritten 19 November 2026** for the final system
**Compares:** the previously graded architecture (its ADR/FR IDs are retained as reference labels, with the relevant requirements restated below) with the system as built (`src/pid_scope/`, `training/`, diagram `docs/figures/architecture_as_built.svg`).
**Decision provenance:** the dates below identify owner decisions from the project record. The submission consolidates their relevant content here; the owner retains the full working log separately.

The rubric allows the architecture to change during implementation when a better solution is found, if every significant deviation is documented and justified. This file lists them.

---

## How the Implementation Got Here

1. **Architecture (graded, October 2026):** pretrained local models on the company's real drawings: RF-DETR for valves and instruments, OWLv2 for major equipment, RapidOCR for KKS text, line tracing for valve function, and a three-stage rules engine for Include / Exclude / Review. In Technical Validation 1 the detectors and line tracing failed their gates (RF-DETR 48% recall on marked valves and instruments; OWLv2 precision close to zero; line tracing 1 correct decision in 8).
2. **First implementation (10–15 November):** a large cloud vision model (Gemini 3.8 Flash) on 500 public synthetic drawings, with the criteria adjusted to them. It met every target there (97.4% of symbols found, 81.1% of items correctly assisted) but could not be used on the company's drawings, and stayed below target on real public drawings (OPEN100). This version is kept under the git tag `gemini-final`.
3. **Final implementation (16–19 November):** the owner labelled 50 of the company's GT drawings in Label Studio and **fine-tuned YOLO11s** to find the KKS tag frames; OCR reads the code inside each frame. Everything runs locally again. The criteria were dropped: every found tag starts as Include and the user excludes what is not wanted.

All git tags named here are historical repository provenance outside this package; the zip does not contain those tags or superseded implementations. The tables compare step 3 with the graded architecture. Where step 2 matters, it is mentioned.

---

## 1. Data and Scope

| # | Architecture said | Built | Why | Decision date |
|---|---|---|---|---|
| D1 | Real company P&IDs: 44 GT and 25 ST scanned drawing pairs, confidential, kept on the host (A.8, D.9). | **50 real GT drawings** of the company, labelled by the owner in Label Studio (2,577 KKS tag boxes, 2 classes). **ST drawings are out of scope.** Between 10 and 15 November the project used public synthetic drawings instead (step 2 above). | GT drawings follow one constant annotation standard; the ST annotations of the department do not. Labelling real drawings removed the synthetic-to-real gap that blocked the first implementation. | 2026-11-16, 2026-11-19 |
| D2 | Equipment-selection criteria with KKS codes, rules R01–R31 / S01–S27, three statuses (A.5). | **No selection criteria.** Every found tag starts as **Include**; the user sets Exclude where needed. Only two statuses exist (Include, Exclude). The criteria file is kept in the git tag `gemini-final`. | With two detector classes (valve tag / other tag) the criteria rules cannot be applied reliably: most need the valve's function or the instrument's role, which the system does not see. A person deciding from a complete, colour-coded tag list is simpler and safer than rules that guess. | 2026-11-19 |
| D3 | Equipment found as symbols (valves, instruments, major equipment). | The system finds **KKS tag frames**, not symbols, in two classes: **Control Valve** (equipment code `AA…`, every valve) and **Instrument DCS** (every other tag: instruments and equipment such as pumps `AP`, tanks `BB`, filters `AT`). Untagged items are not found. | A tag frame has a regular shape, so a detector learns it from 50 drawings; the KKS code inside it identifies the item, which is what the VR scope needs. | 2026-11-16 |

## 2. AI Pipeline

| # | Architecture said | Built | Why | Decision date |
|---|---|---|---|---|
| A1 | Pretrained models only, **no fine-tuning** (ADR-015); RF-DETR detector (ADR-016); OWLv2 one-shot detection for major equipment (ADR-017). | **One fine-tuned detector: YOLO11s** (Ultralytics, from COCO weights), trained on the 50 labelled GT drawings (35 train, 8 validation, 7 test, split by drawing so related pages never cross sets). Test set used once: precision 0.862, recall 0.892, mAP50 0.881; class-independent recall 96.8% at IoU ≥ 0.5. Visual inspection subsequently reported every tag present; this does not replace the measured recall. | The pretrained detectors failed their gates on these drawings (Technical Validation 1). The 26 Oct reason for no fine-tuning (too few labelled drawings) no longer held once the owner labelled 50 drawings with help from a pre-annotation script. | 2026-11-16, 2026-11-18 |
| A2 | No external services; all processing on the host (NFR-07, A.8). | **Kept for the running system:** detection and OCR run on the owner's Mac. **One exception:** training ran on a rented RunPod A100 GPU (about 13 minutes per run, about $2 in total), with the owner's permission to upload the drawings; the pods are stopped. | Training on the Mac would have taken 1.5–3.5 hours per run; the GPU was needed only for training, not for use. | 2026-11-18 |
| A3 | Progressive selection in three stages (FR-06) with rule IDs and reasons (FR-07). | **Not built** (see D2). Each item shows its class and the detector's confidence instead of rule IDs. | Follows from D2. | 2026-11-19 |
| A4 | Stage 3 by geometric line tracing for valve function (ADR-021). | **Not used.** Line tracing was built and tested during the synthetic phase (84% of connections found, 89% correct) and is kept in the git tag `experiments-final`. | No rule uses connections once the criteria are dropped. | 2026-11-12, 2026-11-19 |
| A5 | Pages rendered at native resolution up to 300 DPI; 1,280 px tiles (ADR-022). | PDF pages at **300 DPI** (long side capped at 20,000 px); for the detector each page is greyscale and shrunk so its **short side is 3,508 px**; **1,024 px tiles with at least 256 px overlap**. These rules are shared with training, and a test checks the system and the training code cut the same pixels. | The drawings were scanned at very different resolutions (tags from 45 to 500 px); a fixed short side brings tags to a similar size. The overlap is larger than the largest tag (207 px), so every tag is whole in one tile. | 2026-11-16, 2026-11-19 |
| A6 | KKS from the PDF text layer, else RapidOCR on the page (ADR-019); tags matched to symbols by distance (ADR-020). | **RapidOCR (PP-OCRv5 mobile) on each found tag frame**; the lines are given roles by pattern (system code, equipment code) and letters/digits are corrected by position. **No tag matching** is needed: the text is read inside the detected frame. The PDF text layer is not used: many company PDFs are scans, and reading inside the frame works for scans and vector PDFs alike. | Reading inside the frame avoids the association step that failed in validation. On the 8 validation drawings, 399 of 404 tags (98.8%) were read as a full code; a sample of 40 checked by eye was correct. | 2026-11-19 |
| A7 | Marks around the item's tag block, one colour, colour without meaning (FR-20, K02–K05). | Marks **around the tag frame** (as K03), but **coloured by class**: blue for valve tags, pink for instrument tags, the department's GT annotation colours. The review screen uses the same colours. | The department's annotated GT drawings use these two colours, so the export looks like their own work. (During the synthetic phase marks went around the symbol.) | 2026-11-19 |
| A8 | Detection and OCR confidence per item (FR-04, FR-05). | **Detector confidence** stored and shown per item. No separate OCR confidence: a tag the OCR cannot read completely stays empty. | An empty tag is clearer for the user than a low-confidence guess. | 2026-11-19 |

## 3. Website and Functions

| # | Architecture said | Built | Why | Decision date |
|---|---|---|---|---|
| W1 | React + TypeScript single-page app with react-konva (ADR-006). | **Server-made pages** (Jinja) and one plain JavaScript file for the review screen. | Enough for upload, review and export; nothing to build or bundle; easy to explain. | 2026-11-13 |
| W2 | Procrastinate job queue (ADR-004), separate worker processes (ADR-001, ADR-005), supervisord (ADR-023). | **One background worker thread** with a queue, inside the web app; one process. A failure marks the drawing Failed with a message; a drawing interrupted by a restart is marked Failed at start-up. | Processing takes about 5 s per drawing, and the six-user web benchmark recorded 95% of actions within 0.64 s using SQLite and a blocked processing stand-in (not concurrent real-model inference). Fewer moving parts. | 2026-11-13 |
| W3 | Upload PDF only, exactly one page, at most 20 MB (FR-01, ADR-010). | **PDF, PNG or JPG**, at most 20 MB; a PDF may have **up to 10 pages**, each page becomes one drawing (FR-02). One upload at a time per user. | The company's GT drawings exist both as PDFs and as page images; multi-page PDFs follow from FR-02. | 2026-11-13 |
| W4 | Manual Add Equipment (FR-10); move or resize boxes (FR-11). | **Not built.** | Dropped to finish the website in time. The approval gate asks for a missed-tag check; it cannot correct a missing box. Official test recall is 96.8% at IoU ≥ 0.5. | 2026-11-13 |
| W5 | Change an item's type (FR-13). | **Not built.** | Planned only if time allowed. The class comes from the detector; the KKS code shows the real type. | 2026-11-13 |
| W6 | Retry or manual-only review of a failed drawing (FR-21). | **Retry only.** | Manual-only review needs Manual Add (W4). | 2026-11-13 |
| W7 | Counters per drawing, session and rule, Review and correction rates (FR-24). | **Counts per drawing:** Include, Exclude, "not a tag", excluded by the user. | Simplified; there are no rules or Review status to count. | 2026-11-13, 2026-11-19 |
| W8 | Annotated PDF, CSV of all items, CSV of Include items (FR-20). | Annotated PDF and **one CSV** of all items: file name, page, type, KKS tag, status. | The owner asked for one simple CSV; Include items are found by filtering the status column. | 2026-11-13 |
| W9 | "Not equipment" (FR-12). | Renamed **"Not a tag"**: marks a false detection, hidden from counts and export, undoable. | The system finds tags, not equipment. | 2026-11-19 |

Kept as specified: change any status with the first status kept (FR-09), tag entry and correction with the system's reading kept (FR-14), change log (FR-15), approval gate (FR-18), reopen (FR-19), "delete my data" (FR-22), 7-day clean-up (FR-23), versions per result (FR-25: model file and settings fingerprints), anonymous sessions with isolation (ADR-008).

## 4. Deployment and Operations

| # | Architecture said | Built | Why | Decision date |
|---|---|---|---|---|
| P1 | One MacBook on the local network, no cloud; PostgreSQL from Homebrew, no containers (ADR-024); plain HTTP in supervised sessions (ADR-025). | **As the architecture:** the owner's Mac, PostgreSQL 18 from Homebrew, no containers, plain HTTP on the local network; classmates connect from their browsers. Default listener: localhost. The launcher requires a **shared access code** and session secret for explicit LAN mode; browsers then receive previews/exports over the LAN. (Between 13 and 18 November the synthetic version was hosted on Railway with Supabase; that deployment is no longer used.) | The drawings are confidential again. Docker on a Mac cannot use the Mac's GPU, so containers would make processing slower. | 2026-11-19 |
| P2 | Python 3.13 (ADR-013); Alembic migrations (ADR-014). | Python ≥ 3.12 (historical run 3.14, submission verification 3.12); tables created at start-up, no Alembic. | The database starts empty; migrations were not needed. | – (technical) |
| P3 | GitHub Actions CI (ADR-028); JSON logs, metrics sampler, operator command (ADR-027); release gate with tag rollback (ADR-029). | Tests run locally with one command (55 cases; 53 pass and 2 need excluded private inputs). Plain text logs. Git tags mark earlier versions (`experiments-final`, `gemini-final`). | Not set up within the time available. | – |
| P4 | Not in the architecture. | **Model file kept out of git** (`training/runs/fixed/weights/best.pt`, 18 MB). The company drawings are never in git. | The model is made from company data; it stays outside this submission and is supplied separately only if sharing is authorised. | 2026-11-19 |

## 5. Evaluation

| # | Architecture said | Built | Why | Decision date |
|---|---|---|---|---|
| E1 | 40–50 held-out real drawing pairs, scored against the department's marks; ≥ 60% correctly assisted; false-Exclude cap (A.7, OQ8). | **Detection evaluation on 7 held-out GT drawings** (406 tags), hand-labelled and checked without the model, used once: precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723. Threshold chosen on 8 validation drawings only. The 60% decision target and the false-Exclude cap **no longer apply** (no criteria, D2). | The system no longer makes Include/Exclude decisions; what can be measured is how well it finds and classifies tags and reads their codes. | 2026-11-18, 2026-11-19 |
| E2 | Three-approach comparison (G.4.3). | **Not done.** | There are no separate selection approaches left to compare (D2, A3). The synthetic phase compared five vision models instead (model ladder). | 2026-11-11, 2026-11-19 |
| E3 | Manual vs AI-assisted review study (G.4.4). | **Not done.** | Not enough time after the move to real drawings. The expected benefit (manual work about 10 minutes per drawing) is stated as an expectation, not a result. | 2026-11-14, 2026-11-19 |
| E4 | Performance on the owner's MacBook with local models (NFR-02, NFR-03, NFR-12). | Measured: about 5 s per drawing (detection + OCR) on the Mac GPU; six simulated users, 95% of actions within 0.64 s with a blocked processing stand-in and SQLite; this is not a PostgreSQL/concurrent-model benchmark. | Same targets, new models. | 2026-11-19 |
