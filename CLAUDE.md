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
