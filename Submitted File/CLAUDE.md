## Start Here

Before working on the implementation deliverable, read `New_Chat_Instructions.md` first. It says where the project stands now, the newest decisions (fine-tuned YOLO on the company GT drawings, no criteria, local run, from 19 Nov 2026) and the next steps in order.

`Implementation_Context.md` is older background from the end of the architecture phase (final criteria, public P&ID datasets, early ideas). Where the two differ, `New_Chat_Instructions.md` wins.

## Status of the Architecture Report

- `Architecture_Report.md` in this folder is the **starting base** for the implementation deliverable. It is **not a final version** for this phase.
- Its scope and design can change. Nothing about the implementation scope is certain yet.
- Changes come from the tests run in this folder. If a test passes and I decide to adopt it, the scope is changed. Until I decide, the report's existing design remains the base.
- Never treat a test idea as a scope change until I have decided it. Record scope changes in `history.md`.
- The submitted and graded architecture is in `../Architecture Deliverable/` and must not be edited. Only the copy in this folder may change.
- The "Architecture Deliverable Documentation" rules below describe how the architecture deliverable was produced. They do not set the process for the implementation deliverable.

## Code Structure Rules

The code has two separate parts. Follow these rules whenever writing or changing code.

### 1. Core part (the owner must understand it)
Everything that makes the system smart:
- preparing the drawing for the model (image size, rescaling, tiling) exactly as in training,
- running the fine-tuned YOLO tag detector and merging its tile results,
- reading the KKS code inside each found tag (OCR),
- drawing the marks on the exported P&ID (around the tag frame, coloured by class) and producing the export files.

Every found tag starts as Include; there are no selection criteria (decided 19 Nov 2026). The user excludes what is not wanted.

The goal is that the owner can follow **the decisions step by step**, not every line. Write the core so that:
- it lives in **one separate folder**, with **one file per step**, named after the step;
- **one short main pipeline function** calls the steps in order, so reading it shows the whole flow;
- the core prepares drawings **exactly as the training code does** (`training/pid_kks`); a test checks they stay identical;
- comments explain **why** a decision is made, not what the syntax does;
- settings (model file, tile size, thresholds, OCR, mark colours) live in one configuration place (`config/settings.toml`), not scattered in the code;
- it **never depends on the website code**. It can be run on a drawing without the website (e.g. from a script or the tests);
- a short guide document for the core walks through the steps in order and points to the file for each step. Keep it updated when the core changes.

Prefer simple, readable structure over clever or compact code.

### Recommended folder structure (a guide, not fixed)

Follow this general layout. File and folder names can be changed, added or removed when the work shows a better fit. Keep the main ideas: one package, core separate from web, the model's training in `training/`, and tests, docs and data in their own folders.

```
Implementation Deliverable/
├── src/
│   └── pid_scope/                 ← the application package
│       ├── core/                  ← the AI pipeline (owner understands this)
│       │   ├── pipeline.py        ← main function: calls the steps in order
│       │   ├── prepare_image.py   ← load image/PDF, PDF pages → images, rescale, tile positions
│       │   ├── detect_tags.py     ← YOLO finds the KKS tag frames, merges tile results
│       │   ├── read_tags.py       ← OCR reads the KKS code in each frame
│       │   ├── marking_export.py  ← marks around tag frames, annotated PDF, CSV
│       │   └── models.py          ← data shapes (Item, Box, Result)
│       ├── web/                   ← the website; may use core, never the reverse
│       └── config.py              ← settings from .env / config file
├── training/                      ← how the YOLO model was made (pid_kks package, labels, runs)
├── tests/                         ← automated tests, mirroring the package (core/, web/)
├── evaluation/                    ← measured results (numbers only) and the scripts that repeat them
├── docs/                          ← core guide, architecture diagram, report material
├── config/                        ← settings.toml
├── data/                          ← local website data (ignored by git)
├── .env.example                   ← setting names without real keys
├── pyproject.toml                 ← dependencies and versions
└── README.md                      ← install, configure, run, test
```

- `tests/` checks that code works (pass/fail). `evaluation/` holds how good the system is (precision, recall, mAP, KKS reading, speed), numbers only. Keep them apart. The test set was used once (18 Nov 2026); never tune on it.
- The company drawings (`P&ID to Photos/`, `training/images/`) and the model file (`training/runs/`) are confidential or large and never go into git.
- The app accepts images (PNG, JPG) and PDFs. Each PDF page becomes one image (one drawing). Keep the image-to-page scale and rotation, so export marks land correctly on the original PDF.

### 2. Training part (`training/`, the YOLO model)

How the model was made: data checks, labels, tiling, split, training, threshold, test. The owner learned and decided every step. When working in `training/`:

- **The main goal is that Faisal learns and understands every step. A working model is the second goal.**
- **Never build everything at once.** Work one small step at a time; each step does one clear thing. After each step, stop and wait for Faisal.
- **Explain concepts, not syntax.** Say what the step does and why, with examples from our drawings, our two classes and our tags. Explain a new ML term (overfitting, IoU, mAP, augmentation, data leakage…) briefly the first time.
- **The routine for every step:** (1) what and why; (2) assumptions, numbered; (3) how each assumption is checked (a count, a plot, a sample image, a metric); (4) Faisal's input on any real choice, with options and a recommendation; (5) run only the small piece of code needed; (6) check each assumption: held or not, and what that means; (7) recap in one or two lines and pause.
- **Stages:** understand the data → prepare (class remap 4→0 Control Valve, 15→1 Instrument DCS; tiling) → split by drawing (related pages stay in the same split) → train → validate (tune on validation only) → test once at the end → evaluate (per class, per tier, real mistakes on the drawings).
- **Rules:** ask when something is unclear; stop and discuss surprising results; code lives in the `pid_kks/` package (settings in `config.py`, one module per concern, one command per step in `__main__.py`, run from `training/` with `uv run python -m pid_kks <command>`); run `uv run ruff format training/pid_kks && uv run ruff check training/pid_kks` before committing; commit after each finished stage or before a risky change; **never touch the test set before the final test step** (it was used once on 18 Nov 2026; never tune on it).
- **History:** training steps go into the main `history.md`, in the YOLO entry format used there (heading `### YYYY-MM-DD | YOLO — Stage N: <step>`, then what we did, why, assumptions → result, decisions by Faisal, results / files, what we learned, next step). Append only.
- Original data (`images/`, `labels/`, `annotations_full.json`) is never modified; box classes come from `annotations_v2.json`. Status, environment and cloud GPU notes: `training/README.md`.
- If the core's image preparation must change, change the training code the same way and keep `tests/core/test_same_as_training.py` passing; otherwise the model no longer sees drawings as it was trained.

### 3. Website part (the owner does not need to understand it in depth)
Pages, upload and review screens, server routes, job handling and storage. It calls the core and shows its results. It must still be clean, organized, tested and meet the rubric's quality standards, because all code is graded and can be asked about in the defense.

## Project History Rules

Maintain the existing `history.md` file in the project folder. Update it automatically whenever a meaningful project decision, proposal, experiment, result, or change of direction occurs.

- Record high-level decisions, including AI model choices, planned experiments, successful or failed experiments, reasons, outcomes, and changes in approach.
- Clearly distinguish between proposed, planned, selected, rejected, and tested approaches. Never present assumptions or untested ideas as confirmed results.
- Never automatically record low-level technical details such as code, programming, dependencies, `uv`, commands, configurations, APIs, debugging, or implementation details.
- Only include technical details when I explicitly request their addition to `history.md`.
- Record my decisions, not unaccepted AI suggestions.
- Keep entries short, dated, chronological, and written in clear language.
- Preserve previous decisions and failed experiments. Add new entries when decisions change instead of overwriting history.
- Avoid duplicate entries, routine activities, and unnecessary details.
- Update the file silently when appropriate, without asking for confirmation.

### History Entry Format

Use the following format for every new entry:

### YYYY-MM-DD | Short Descriptive Title

**Category:** Decision / Proposal / Experiment / Result / Scope Change

**Status:** Proposed / Planned / In Progress / Successful / Failed / Inconclusive / Selected / Rejected / Postponed / Superseded

**Summary:** What was proposed, decided, tested, or learned.

**Reason:** Why this decision or approach was considered.

**Outcome / Next Direction:** What happened and what comes next, if known.

Only include relevant fields. Never invent missing results or decisions.

**Core rule:** `history.md` tracks project decisions and lessons learned, not technical implementation.

## Architecture Deliverable Documentation

These rules apply to all phases and all future sessions.

### 1. Independent Phase Documentation

- Follow the 8 phases in `New Architecture Checklist.md`.
- Keep a separate, detailed working document for each phase (e.g., `Phase1_Requirements_and_Scope.md`), with requirements, decisions, explanations, findings, technical details and unresolved questions.
- Store phase documents outside `architecture_deliverable/`.
- Do not start the next phase without my explicit approval.

### 2. Master Architecture Report

Create and continuously maintain `architecture_deliverable/Architecture_Report.md`.

- Structure it by the official Architecture Deliverable Rubric, sections A–I.
- After a phase is approved, integrate its confirmed content into the matching report sections. Update sections in place; never paste whole phase documents.
- Avoid repetition, contradictions and inconsistent terminology.
- Add architecture decisions, ADRs, interfaces, data schemas, diagrams, technical validation evidence and the Proposal-to-Architecture Traceability Table as they become available.
- Clearly mark incomplete sections and unresolved decisions.
- Never invent results, measurements, approvals or technical decisions.
- Keep it one coherent, implementation-ready document in a professional submission format.

### 3. Submission Directory

```
architecture_deliverable/
├── Architecture_Report.md
├── Technical_Validation_1/
│   ├── README.md
│   ├── experiment code
│   └── actual results and measurements
├── Technical_Validation_2/
│   ├── README.md
│   ├── experiment code
│   └── actual results and measurements
└── figures/
    └── required architecture diagrams
```

- This directory holds final submission materials only. Phase documents, checklists, `history.md`, temporary and unrelated files stay outside it.
- Add validation artifacts only after the experiments are actually performed.
- Cover all seven required diagram perspectives in the report, with supporting files in `figures/` where needed.
- Do not generate PDF or DOCX versions unless I explicitly request them.

### 4. After Each Approved Phase

1. Finalize its detailed phase document.
2. Update the relevant sections of `Architecture_Report.md`.
3. Check consistency with previous decisions and other report sections.
4. Record significant decisions in `history.md` (following the Project History Rules above).
5. Tick checklist items only for completed requirements.

### 5. Phase 8: Final Preparation

- Verify all rubric sections A–I against the full 100-point grading criteria.
- Confirm all seven required diagram perspectives are covered.
- Confirm at least two reproducible technical experiments with actual measured results.
- Complete the Proposal-to-Architecture Traceability Table.
- Remove duplication and resolve inconsistencies.
- Keep the final report in Markdown only, complete, consistent and ready for submission.
