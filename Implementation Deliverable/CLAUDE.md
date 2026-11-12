## Start Here

Before working on the implementation deliverable, read `New_Chat_Instructions.md` first. It says where the project stands now, the newest decisions (synthetic drawings only, from 12 Nov 2026) and the next steps in order.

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
- preparing the drawing for the AI (e.g. tiling, image size),
- calling the AI model(s) and combining their outputs,
- applying `equipment_selection_criteria_final.md` to give each item Include, Exclude or Review,
- sending uncertain items to a stronger model or to Review,
- drawing the marks on the exported P&ID (marking rules K01–K06) and producing the export files.

The goal is that the owner can follow **the decisions step by step**, not every line. Write the core so that:
- it lives in **one separate folder**, with **one file per step**, named after the step;
- **one short main pipeline function** calls the steps in order, so reading it shows the whole flow;
- the **rules code mirrors the criteria file**: each rule carries its ID (S04, S12, S19, K03…), so code and criteria can be read side by side;
- comments explain **why** a decision is made, not what the syntax does;
- settings (model names, tile size, thresholds, prompts) live in one configuration place, not scattered in the code;
- it **never depends on the website code**. It can be run on a drawing without the website (e.g. from a script or the tests);
- a short guide document for the core walks through the steps in order and points to the file for each step. Keep it updated when the core changes.

Prefer simple, readable structure over clever or compact code.

### Recommended folder structure (a guide, not fixed)

Follow this general layout. File and folder names can be changed, added or removed when the work shows a better fit (for example, if tests show a step is not needed). Keep the main ideas: one package, core separate from web, and tests, evaluation, prompts, docs and data in their own folders.

```
Implementation Deliverable/
├── src/
│   └── pid_scope/                 ← the application package
│       ├── core/                  ← the AI pipeline (owner understands this)
│       │   ├── pipeline.py        ← main function: calls the steps in order
│       │   ├── prepare_image.py   ← load image/PDF, PDF pages → images, rotation, tiling
│       │   ├── read_drawing.py    ← model finds items, boxes, tags
│       │   ├── merge_items.py     ← merge duplicates from overlapping tiles
│       │   ├── connections.py     ← local line facts per item
│       │   ├── criteria_rules.py  ← rules S01–S27 → Include/Exclude/Review
│       │   ├── escalate.py        ← uncertain items → stronger model or Review
│       │   ├── marking_export.py  ← marks K01–K06, annotated drawing, CSV
│       │   ├── model_adapter.py   ← one way to call any LLM provider
│       │   └── models.py          ← data shapes (Item, Box, Result)
│       ├── web/                   ← the website; may use core, never the reverse
│       └── config.py              ← settings from .env / config file
├── tests/                         ← automated tests, mirroring the package (core/, web/)
├── evaluation/                    ← model-ladder and accuracy experiments, with results
├── prompts/                       ← prompt texts kept as files
├── docs/                          ← core guide, architecture diagram, report material
├── data/                          ← local drawings and labels (ignored by git)
├── .env.example                   ← setting names without real keys
├── pyproject.toml                 ← dependencies and versions
└── README.md                      ← install, configure, run, test
```

- `tests/` checks that code works (pass/fail). `evaluation/` measures how good the models are (accuracy, time, cost). Keep them apart.
- The app accepts images (PNG, JPG) and PDFs. Each PDF page becomes one image (one drawing). Keep the image-to-page scale and rotation, so export marks land correctly on the original PDF.

### 2. Website part (the owner does not need to understand it in depth)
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
