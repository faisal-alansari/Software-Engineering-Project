# New Chat Instructions: Where We Are and What Comes Next

**Written:** Thursday 19 November 2026
**Read this file first.** It replaces the 14 November version (Gemini on synthetic drawings). Full details of every decision and test are in `history.md`.

---

## 1. The Project Now

**Goal:** on the company's gas-turbine (GT) P&ID drawings, find every KKS tag frame, read its KKS code, show the tags to an engineer for review, and export the approved result (annotated PDF + CSV) for the VR scope.

**How:**
1. A **fine-tuned YOLO11s** model finds the KKS tag frames and gives each one a class: **Control Valve** (code `AA…`, blue) or **Instrument DCS** (every other tag, pink).
2. **OCR** (RapidOCR, PP-OCRv5 mobile) reads the KKS code inside each frame.
3. **Every found tag starts as Include.** There are no selection criteria; the user excludes what is not wanted, types missing codes, marks false boxes as "not a tag", approves and exports.
4. Everything runs **locally on the owner's Mac**: FastAPI website, one background worker thread, PostgreSQL as a local service. No cloud services; the drawings never leave the Mac.

**Scope:** GT drawings only. ST drawings are out of scope (the ST annotations have no constant standard).

## 2. Owner Decisions of 18–19 November (all in `history.md`)

- The YOLO model **replaces Gemini completely**. The Gemini code, the synthetic evaluation and the criteria rules are kept under the git tag `gemini-final` and removed from the code. Their results stay in the report as the earlier tested approach.
- Back to the **real company GT drawings**; this reverses "pretrained models only", "fine-tuned detector rejected" and "synthetic drawings only".
- **No criteria**: only Include / Exclude, Review is dropped; marks around the tag frame, coloured by class.
- **OCR kept**: the short test showed it is straightforward.
- **Local run without containers**; Railway, Supabase and Docker removed.
- The YOLO project was **merged** into `training/` with its full history; one `history.md`.

## 3. Results for the Report

**Detector (test set, 7 drawings, 406 tags, used once on 18 Nov):** precision 0.862, recall 0.892, mAP50 0.881, mAP50-95 0.723. Every tag was found; the losses are drawing 39 (labels cover 2 of 3 frame rows) and drawing 45 (≈45 px tags, a third with the wrong class). With the old reading-test definitions (box match regardless of class): 96.8% of tags found, 93.6% of boxes real, 92.1% correct class. Validation: precision 0.995, recall 1.000.

**OCR (8 validation drawings, 404 tags):** 399 read as a full KKS code (98.8%); a random sample of 40 checked by eye was correct; 2 valve codes misread ("AA" read as "AR").

**Speed and cost:** about 5–6 s per drawing on the Mac (detection about 1 s, OCR the rest); $0 per drawing; training cost about $1.97 on RunPod.

**System checks (19 Nov):** the core finds exactly the same tags as the scored training run; uploading the company PDFs gives the same tags as the training images (419 of 420 boxes); a 3-page company PDF went through the website with local PostgreSQL. 54 automated tests pass; with 6 users on A1 drawings while another drawing is processing, 95% of actions answer within 0.7 s.

**Earlier approach (for the report):** Gemini 3.8 Flash on 5 unseen synthetic drawings: 97.4% of symbols found, 90.4% precision, 94.0% correct class, 81.1% correctly assisted, $0.07 per drawing.

## 4. Rules for Working With the Owner

- **Discuss before writing.** For any report or document change, agree on the content in chat first.
- **Never edit `../Architecture Deliverable/`.**
- **`history.md`:** record decisions, experiments and results (rules in `CLAUDE.md`); training steps use the YOLO entry format.
- **Never put the company drawings or the model file in git** (the repository has a GitHub remote).
- **Commit, merge or push only when the owner asks.** Ask before any paid run.
- Short, plain English.

## 5. Git

- Branch **`roboflow-tests`** holds the merge (commits from "before merge" on). Not merged into `main`, nothing pushed.
- Tags: `gemini-final` (last Gemini state), `experiments-final` (experiment code before the 12 Nov cleanup).
- The old `PID_GT_dataset` folder (with its own `.git`) is backed up at `../../PID_GT_dataset_backup_2026-11-19` (outside the repository).

## 6. Next Steps

1. Agree and update `Architecture_Deviations.md` (data, model, fine-tuning, criteria removed, OCR, local run, marks).
2. Update `Implementation_Report.md`: summary, alignment and traceability, architecture and diagram (`docs/figures/architecture_as_built.svg` still shows Gemini and Railway), model choice, evaluation, deployment, AI-assisted development (Label Studio pre-annotation, label checking), limitations.
3. Final fresh-copy check (tests pass without the drawings; no drawings, model file or secrets in git); owner decides merge and push.
4. Submit.

## 7. Commands

```bash
uv run pytest                                                   # all tests
uv run pytest -s tests/performance                              # with measured times
uv run uvicorn pid_scope.web.app:create_app --factory           # website on http://localhost:8000
cd training && uv run python -m pid_kks --help                  # the training steps
```
