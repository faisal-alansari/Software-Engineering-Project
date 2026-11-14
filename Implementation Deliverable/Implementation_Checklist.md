# Implementation Checklist (5 Days)

**Start:** Wednesday 11 November 2026 · **Due:** Sunday 15 November 2026, 11:30 PM
**Base:** `Architecture_Report.md` (starting base; not updated, decided 12 Nov) · `equipment_selection_criteria_final.md` · `New_Chat_Instructions.md`
**Status (end of 14 Nov):** Days 1–4 done (one Day 4 item left open on purpose, see below); Day 3 export done early. Changes since the plan: synthetic drawings only (OPEN100 dropped, 12 Nov); no connections; no strong-model escalation. Ticks mark completed items; ⛔ marks dropped items.

**Model rule for every test:** start with the cheapest model and move up only if it fails the target. Pick the **weakest model that passes**: not overkill, not too weak. Run all tests **through the API**, with the same prompt, tiles and settings the app will use. Record **accuracy, time per page and cost per page** for every run.

---

## Day 1: Wed 11 Nov · Test setup and model ladder (reading)
- [x] Set up API access (key in an environment variable, never in code) and a small test script.
- [x] Pick the test drawings: a few synthetic drawings and 2 OPEN100 drawings. *(OPEN100 later dropped.)*
- [ ] ⛔ Label Include/Exclude on the 2 OPEN100 drawings with the final criteria (my answer key). *Replaced by synthetic truth labels for drawings 91, 111, 412 (owner to confirm the check sheets).*
- [x] Set the pass targets **before** testing (symbols found, box accuracy, connections, time and cost per page). *(Connection targets removed 12 Nov.)*
- [x] Synthetic test (symbols, boxes, connections vs the graph files): run the model ladder from cheapest to strongest. Try tiles and image size.
- [x] Write down which models pass, with their time and cost. Record the result in `history.md`.

## Day 2: Thu 12 Nov · Decision test, final choices, start building
- [x] OPEN100 test: the LLM extracts facts, the rules code applies the criteria. Compare with my labels. *(Done on synthetic drawings 91, 111, 412 instead.)*
- [ ] ⛔ Test "cheap model first, strong model only for uncertain items" against a single model. *(Dropped 12 Nov: uncertain items go to Review.)*
- [x] Choose the model setup (weakest that passes). *(Gemini 3.8 Flash; prompt without connections.)*
- [x] Decide: marking around the symbol or the tag; ISA tags instead of KKS; placeholder tags; thermowells. *(Symbol; tag-prefix table. Placeholder tags and thermowells do not occur on the synthetic drawings.)*
- [x] Update the criteria and the architecture base with the adopted changes. List each deviation and its reason. Record in `history.md`. *(Criteria and history updated; the architecture report is not updated, by decision.)*
- [x] Start the code: project structure, configuration, model adapter, rules engine, first unit tests.
- [ ] ⛔ Continue labelling the remaining OPEN100 drawings (spread over Days 2–3). *(OPEN100 out of scope.)*

## Day 3: Fri 13 Nov · Build the working system end to end
- [x] Upload → background processing → LLM pipeline → Include/Exclude/Review statuses. *(Website done 13 Nov; one live run on drawing 111: 27 s, $0.069.)*
- [x] Review screen: change any status, resolve Review, approve the drawing. *(Plus wheel/pinch zoom and centring of the selected item.)*
- [x] Export: annotated drawing (Include only) and CSV file. *(Core 12 Nov; called by the website 13 Nov; one CSV of all items.)*
- [x] Error handling: invalid or large files, API failure or timeout, bad model output → controlled error or Review. Add logging.
- [x] Unit and integration tests for the main parts. Commit often with clear messages. *(81 tests, all passing.)*

## Day 4: Sat 14 Nov · Testing, evaluation, reproducibility
- [x] Complete the tests: unit, integration, end-to-end, negative (bad input, API down), performance. *(84 tests; 6 users p95 0.28 s.)*
- [x] Full evaluation: synthetic set (reading) and all labelled OPEN100 drawings (decisions). Measure accuracy, false Excludes, Review rate, time and cost per page. *(Done on 5 unseen synthetic drawings; cap set at ≤ 5% first. Correctly assisted 81.1%, false Exclude 0.7%.)*
- [ ] Fix the main bugs found. *(No new bugs found. Known weakness kept: untagged LG boxes / OP triangles read as other classes become Exclude instead of Review.)*
- [x] README: install, configure (API key), run, test, examples, troubleshooting. Add a `.env.example` and locked dependencies (and Docker if time allows). *(Fresh copy installs and passes all tests.)*
- [x] Draw the updated architecture diagram of the system as actually built. *(`docs/figures/architecture_as_built.svg`)*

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
