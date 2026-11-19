# Submission Index — Implementation Deliverable

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System (final form: KKS tag review for GT P&IDs)  
**Student:** Faisal Alansari (26021259), individual project  
**Course:** *[course code and name — owner to fill]*  
**Instructor:** *[instructor name — owner to fill]*

| Required item | Location |
|---|---|
| Source, configuration, dependencies and tests | `src/pid_scope/`, `training/`, `tests/`, `evaluation/`, `config/settings.toml`, `pyproject.toml`, `uv.lock`, `.env.example`, `run_local.sh` |
| Implementation report | [Implementation_Report.md](Implementation_Report.md) |
| Updated architecture diagram | [docs/figures/architecture_as_built.svg](docs/figures/architecture_as_built.svg), report Section 3 |
| Proposal-to-implementation matrix | Report Section 2.4; [Architecture_Deviations.md](Architecture_Deviations.md) |
| Setup and guides | [README.md](README.md), [training/README.md](training/README.md), [evaluation/README.md](evaluation/README.md), [docs/core_guide.md](docs/core_guide.md) |
| Testing and evaluation evidence | `tests/`, `evaluation/results/`; current [verification record](evaluation/results/submission_verification.txt) |
| Demonstration video | Waived by the instructor in class on 14 November 2026, as recorded by the owner. |
| Contribution and AI usage declaration | Report Sections 7 and 9 |

**Excluded inputs.** Company drawing images/PDFs, generated tiles, all model weights, secrets, local databases, environments and caches are excluded. Without separately authorised private detector weights, the app starts but cannot process drawings. The tests that require those inputs explicitly skip. OCR may download its pretrained models on first use; inference remains local.

**Included numerical evidence.** Numeric annotations, labels and saved predictions are retained so the model evaluation can be checked without images. They include company drawing filenames/document identifiers as lookup keys. Personal annotator and draft metadata has been removed from the two Label Studio JSON exports; task IDs, image mappings and annotation result arrays are unchanged. Measured results are unchanged.

**Scope and provenance.** The report includes prior approaches only as historical experiments and discloses unimplemented features. Earlier proposal/architecture documents and git tags are historical sources outside this package; all requirements needed for traceability are restated in the report and deviations. Working notes, the owner's backed-up decision log and agent instructions have been removed. [VERSION.txt](VERSION.txt) identifies the source baseline and subsequent uncommitted cleanup. The owner creates the zip.
