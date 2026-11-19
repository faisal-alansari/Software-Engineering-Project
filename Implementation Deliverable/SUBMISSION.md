# Submission Index — Implementation Deliverable

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System (final form: KKS tag review for GT P&IDs)
**Student:** Faisal Alansari (26021259), individual project
**Course:** *[course code and name — to be added]* · **Instructor:** *[instructor name — to be added]*

Where each item of the required submission package is (rubric, Section 4):

| # | Required item | Where in this folder |
|---|---|---|
| 1 | Complete source code repository (source, configuration, dependencies, tests, deployment scripts) | `src/pid_scope/` (core and website), `training/` (how the model was made), `tests/`, `evaluation/`, `config/settings.toml`, `pyproject.toml` + `uv.lock`, `.env.example`, `run_local.sh` (starts the system locally) |
| 2 | Implementation report | `Implementation_Report.md` |
| 3 | Updated architecture diagram | `docs/figures/architecture_as_built.svg` (Figure 1 of the report) |
| 4 | Proposal-to-implementation matrix | `Implementation_Report.md`, Section 2.4; every deviation in `Architecture_Deviations.md` |
| 5 | README and setup instructions | `README.md` (installation, configuration, running, tests, troubleshooting); `training/README.md`; `evaluation/README.md`; `docs/core_guide.md` |
| 6 | Testing and evaluation evidence | `tests/` (54 automated tests); `evaluation/results/` (test run, performance run, YOLO results on validation and test, OCR check, time and memory); report Section 5 |
| 7 | Demonstration video | **Not included: cancelled by the instructor in class (14 November 2026).** |
| 8 | Contribution and AI usage declaration | `Implementation_Report.md`, Section 7 (AI-assisted development) and Section 9 (individual contributions) |

**Not included, on purpose.** The company's P&ID drawings are confidential and are not in this package or in git. The trained model file (`training/runs/fixed/weights/best.pt`, 18 MB) is made from them and is provided separately only if sharing is allowed; without it, everything installs and the tests pass (the tests that need the drawings or the model are skipped), but drawings cannot be processed. Secrets (`.env`) are not included.

**Background and working documents** (kept for traceability, not part of the checklist): `history.md` (dated log of every decision and experiment, including the YOLO training log), `project_proposal.md`, `doctor_feedback.md`, `Architecture_Report.md` (base copy of the graded architecture), `Implementation_Deliverable_Rubric.md`, `Comparison_Gemini_vs_YOLO.md`, `equipment_selection_criteria_final.md` and `criteria_final_change_list.md` (criteria of the earlier phase), `Implementation_Context.md`, `Implementation_Checklist.md` and `New_Chat_Instructions.md` (working notes), `CLAUDE.md` and `AGENTS.md` (instructions for the AI coding assistant).

**Version.** Made from git branch `roboflow-tests`; the commit is given in `VERSION.txt` inside the zip.
