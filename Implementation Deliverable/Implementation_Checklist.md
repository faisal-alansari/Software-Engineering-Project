# Implementation Checklist (5 Days)

**Start:** Wednesday 11 November 2026 · **Due:** Sunday 15 November 2026, 11:30 PM
**Base:** `Architecture_Report.md` (starting base, can change) · `equipment_selection_criteria_final.md` · `Implementation_Context.md`

**Model rule for every test:** start with the cheapest model and move up only if it fails the target. Pick the **weakest model that passes**: not overkill, not too weak. Run all tests **through the API**, with the same prompt, tiles and settings the app will use. Record **accuracy, time per page and cost per page** for every run.

---

## Day 1: Wed 11 Nov · Test setup and model ladder (reading)
- [ ] Set up API access (key in an environment variable, never in code) and a small test script.
- [ ] Pick the test drawings: a few synthetic drawings and 2 OPEN100 drawings.
- [ ] Label Include/Exclude on the 2 OPEN100 drawings with the final criteria (my answer key).
- [ ] Set the pass targets **before** testing (symbols found, box accuracy, connections, time and cost per page).
- [ ] Synthetic test (symbols, boxes, connections vs the graph files): run the model ladder from cheapest to strongest. Try tiles and image size.
- [ ] Write down which models pass, with their time and cost. Record the result in `history.md`.

## Day 2: Thu 12 Nov · Decision test, final choices, start building
- [ ] OPEN100 test: the LLM extracts facts, the rules code applies the criteria. Compare with my labels.
- [ ] Test "cheap model first, strong model only for uncertain items" against a single model.
- [ ] Choose the model setup (weakest that passes).
- [ ] Decide: marking around the symbol or the tag; ISA tags instead of KKS; placeholder tags; thermowells.
- [ ] Update the criteria and the architecture base with the adopted changes. List each deviation and its reason. Record in `history.md`.
- [ ] Start the code: project structure, configuration, model adapter, rules engine, first unit tests.
- [ ] Continue labelling the remaining OPEN100 drawings (spread over Days 2–3).

## Day 3: Fri 13 Nov · Build the working system end to end
- [ ] Upload → background processing → LLM pipeline → Include/Exclude/Review statuses.
- [ ] Review screen: change any status, resolve Review, approve the drawing.
- [ ] Export: annotated drawing (Include only) and CSV files.
- [ ] Error handling: invalid or large files, API failure or timeout, bad model output → controlled error or Review. Add logging.
- [ ] Unit and integration tests for the main parts. Commit often with clear messages.

## Day 4: Sat 14 Nov · Testing, evaluation, reproducibility
- [ ] Complete the tests: unit, integration, end-to-end, negative (bad input, API down), performance.
- [ ] Full evaluation: synthetic set (reading) and all labelled OPEN100 drawings (decisions). Measure accuracy, false Excludes, Review rate, time and cost per page.
- [ ] Fix the main bugs found.
- [ ] README: install, configure (API key), run, test, examples, troubleshooting. Add a `.env.example` and locked dependencies (and Docker if time allows).
- [ ] Draw the updated architecture diagram of the system as actually built.

## Day 5: Sun 15 Nov · Report, video, submit
- [ ] Implementation report (8–15 pages, 9 sections): summary, alignment, architecture, implementation, testing, deployment, AI-assisted development, limitations, contributions.
- [ ] Proposal-to-implementation traceability matrix (completed / partial / modified / missing, with reasons).
- [ ] Contribution and AI-usage declaration.
- [ ] Record the demo video (5–10 minutes): upload → review → approve → export, plus one failure case.
- [ ] Final check from a fresh copy: setup works, tests pass, no secrets in the repository.
- [ ] Prepare for the defense: explain the code, model choice and test results.
- [ ] **Submit before 11:30 PM.**

---

### Submission package (rubric)
- [ ] Source code repository
- [ ] Implementation report
- [ ] Updated architecture diagram
- [ ] Proposal-to-implementation matrix
- [ ] README and setup instructions
- [ ] Testing and evaluation evidence
- [ ] Demo video
- [ ] Contribution and AI-usage declaration
