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