# Implementation Phase: Context and Decisions So Far

**Last updated:** 2026-11-10
**Purpose:** A starting point for any new chat about the implementation deliverable. It records what was discussed and decided after `equipment_selection_criteria_final.md` was created.

> **Update (12 Nov 2026):** This file is older background. For the current state and next steps, read `New_Chat_Instructions.md`. The project now depends **only on the synthetic drawings**; the OPEN100 plan in Sections 4.2 and 7 is replaced.

> **Important:** The implementation approach is in a **testing stage**. Nothing below has been tested or proven yet. Only items marked **Decided** are the owner's decisions. Everything marked **Testing**, **Considering** or **Suggestion** is still open.

---

## 1. Where the Project Stands

- The **architecture deliverable is submitted and graded**. It will **not** be changed. All of its material is in `../Architecture Deliverable/`.
- The next and current focus is the **implementation deliverable** (see `Implementation_Deliverable_Rubric.md`, due 15 November 2026).
- The implementation may depart from the submitted architecture where tests justify it. The rubric allows "justified improvements and design changes", and any change from the architecture must be explained in the implementation report.
- `Architecture_Report.md` in this folder is a copy that serves as the **starting base** for the implementation. It is not final: its scope can change when a test passes and the owner decides to adopt it. The submitted version in `../Architecture Deliverable/` stays untouched.
- `project_proposal.md` and `doctor_feedback.md` are reference copies. The implementation is judged against the proposal and the architecture.

## 2. Files in This Folder

| File / folder | What it is |
|---|---|
| `equipment_selection_criteria_final.md` | **Decided.** The single equipment-selection criteria (rules S01–S27, principles P01–P09, marking rules K01–K06, 53 worked examples). It replaces both older criteria files, which are now in the architecture folder. |
| `criteria_final_change_list.md` | How the final criteria differ from the old rules (old R-IDs → new S-IDs). It also lists the architecture documents that used the old rules (for reference only, since the architecture won't be edited). |
| `Public P&ID/` | Public P&ID datasets (3.1 GB, ignored by git). See Section 4. |
| `history.md` | The project's decision log. Keep updating it (rules in `CLAUDE.md`). |
| `Implementation_Deliverable_Rubric.md` | The grading rubric for this phase. |
| `Implementation_Checklist.md` | The 5-day plan (11–15 Nov 2026), including the model ladder: test from the cheapest model upward and pick the weakest one that passes. |
| `Architecture_Report.md` | The starting base for the implementation; can change after tests and the owner's decisions. |
| `project_proposal.md`, `doctor_feedback.md` | Reference copies. |
| `CLAUDE.md`, `AGENTS.md` | Instructions for AI tools. Note: `CLAUDE.md` still contains the architecture-phase documentation rules (phases, `architecture_deliverable/`). Those applied to the architecture deliverable and are not the plan for this phase. |

## 3. Final Criteria (Decided)

`equipment_selection_criteria_final.md` is the only criteria. Main points:
- The project owner decided every conflict between the two old versions. The file is final project policy, not a draft.
- One general rule set; no GT/ST-specific rules.
- **Include:** major equipment (pumps, tanks, vessels, heat exchangers, filters, compressors, fans, ejectors and similar), physical measuring instruments and gauges, physical field switches, sight glasses, relief/safety valves, actuated valves, and manual valves on the main process path.
- **Exclude:** drawing information, control-system logic, alarms/controllers/HOS, check valves, instrument isolation valves, drain/vent/bypass valves (unless an operating role is clearly shown, even when actuated), small fittings, steam traps, restriction orifices, electrical/terminal boxes, and not-installed, optional or spare items. Motors and built-in heaters are part of their parent item.
- **Review:** an unclear switch, an unclear instrument-only valve, a manual valve with unclear function, a would-be Include item with no readable tag, a type conflict, or an unknown item.
- Type is identified from the KKS code first, then from the symbol.
- Marking is one colour, around the tag block only.

**Do not edit the criteria file for now.** The owner wants to run tests first.

**Known gaps for the public drawings (noted, not applied):**
1. The public drawings have **no KKS**. OPEN100 uses ISA-style tags (`PT 1009A`, `TE 14084A`, `TCV 1402`, `PSV 1404`, `RCS-PU-102A`). The "KKS first" step (Section 3 of the criteria) would need to become "tag letters first". ISA letters are actually more useful than KKS here: PSV → relief → Include, TCV → actuated → Include.
2. Many small valves have placeholder tags (`V-1-100X`, `XXX`). If those count as "missing tag", rule S25 would send many items to Review.
3. Thermowells (`TW101`) are not covered by any rule. The suggestion is to treat them as part of their temperature element.

## 4. Public P&ID Datasets

### 4.1 What they contain
| Folder | Content | Fit |
|---|---|---|
| `Public P&ID/PID2Graph OPEN100/` | 12 drawings (`0.png`–`11.png`) of the OPEN100 nuclear power-plant design: main steam, reactor coolant, etc. Clean CAD, about 2600–3200 px wide. They contain pumps, tanks, vessels, steam generators, control valves, relief valves, instruments, drains and bypasses. | Good fit for the criteria. |
| `Public P&ID/Dataset PID/` | 500 synthetic drawings, about 7000 px wide. Tags are random (e.g. `AV-22738`, `ZLC 618`); the drawing notes say all data is randomly generated. **No pumps and no tanks in any of the 500 drawings** (checked in the graph files). | Not usable for the criteria. Useful for symbol finding, boxes and connections. |

Each PNG has a matching `.graphml` file. It is the **answer key**: a box (xmin, ymin, xmax, ymax) and a class for every symbol, plus the connections (edges) between symbols. The classes are coarse: `valve`, `instrumentation`, `pump`, `tank`, `general`, `inlet/outlet`, `arrow`, `connector`, `crossing`, `background`. "valve" is not split into manual/actuated/relief/check, and there are **no Include/Exclude labels**.

OPEN100 totals (12 drawings, from the graph files): about 257 valves, 350 instruments, 35 tanks, 16 pumps and 234 "general" items.

### 4.2 How they will be used (Decided)
- **Synthetic (500):** used only to test whether an LLM can **find the symbols, place their boxes and read the connections**, checked against the graph files.
- **OPEN100 (12):** used to measure the actual **Include/Exclude decisions** made with the final criteria. The owner must create the Include/Exclude labels for these drawings using the criteria, because the graph files don't have them.

### 4.3 Open checks
- The **licence** of the PID2Graph / OPEN100 data has not been checked yet. The OPEN100 drawings say "information only, not for construction".

## 5. LLM-Heavy Approach (Testing; Not Decided)

- **Considering:** use an LLM (vision-capable) for the whole task: read the drawing, find the equipment, read tags, follow connections, and apply the final criteria. All of this would sit inside the software described in the architecture (upload → processing → review → approval → export).
- **Why:** in the architecture phase, OCR plus separate symbol detectors did not perform well (see the Phase 4 and per-model test entries in `history.md`; instruments were the main weakness of the detector).
- **LLM not chosen yet.**
- **Status:** the owner will run tests first. Nothing about LLM accuracy or speed has been measured.

### 5.1 Marking around the equipment (Considering)
- The owner is considering marking around the **equipment symbol** instead of around the tag, because the public drawings have no KKS.
- Points raised: on OPEN100, equipment captions are often far from the symbol (e.g. `MSS-XSS-140`); for instruments the bubble already is the tag; and the graph-file boxes are around the **symbols**, so symbol marking can be checked directly against the answer key.
- The criteria still say tag-block marking (K03) until the owner decides.

### 5.2 Speed and optimization ideas (Suggestions, not decided)
Ranked by expected impact:
1. **LLM extracts facts, code applies the criteria.** The LLM returns short structured facts per item (type, tag, actuator yes/no, line role). A rules program applies the final criteria instantly and consistently. This keeps the architecture's "deterministic rules" idea.
2. **Tiles in parallel.** Cut each page into about 4–9 overlapping tiles and send them at the same time; merge duplicates in the overlaps. Small text is also read better on tiles.
3. **Fast model first, strong model only for uncertain items** (with a close-up crop).
4. **Short output.** Fixed JSON output and low reasoning effort for reading; longer reasoning only for hard items.
5. **Ask for local connections only** (what's on each side of a valve, instrument-only branch, ends at a drain/vent, in a bypass loop) instead of tracing the whole graph.
6. **Find the smallest image size that still works**, measured on the synthetic set.
7. **App-side:** show results as tiles finish, cache the fixed prompt (instructions + criteria), and skip re-processing a drawing that was already processed.
- **Avoid:** majority voting on every item, batch APIs (too slow for a waiting user), and long reasoning for every symbol.
- **Measure time per page next to accuracy** in every test. The architecture target was ≤ 3 minutes per page (NFR-03).

### 5.3 How the software would call the LLM (Suggestion, not decided)
- **Cloud API** (e.g. Anthropic, OpenAI, Google), called from the app's backend with the key kept on the server. The user only uploads drawings. This is the recommended option.
- **Local open model** (e.g. a Qwen-VL model via Ollama or vLLM): data stays local, but it is likely weaker and slower on dense drawings.
- **Model adapter:** build one small layer so the model can be swapped (cloud now, local or private later). Recommended alongside the cloud API.
- A chat subscription (ChatGPT/Claude.ai) cannot power the software; an API key is needed.
- **Architecture difference to explain if adopted:** the architecture required no external AI services and no drawing leaving the host (NFR-07), because it used company drawings. Public drawings would allow a cloud API.
- **Testing note:** the same model gives the same core ability through chat or the API, but chat adds hidden instructions, tools, human hints and automatic image downscaling. **All tests should go through the API** with the exact prompt, tiles and settings the software will use.

## 6. Folder Organization (Done)
- The project is split into `Architecture Deliverable/` (everything from the architecture phase, unchanged) and `Implementation Deliverable/` (this folder).
- Future chats should be opened in `Implementation Deliverable/`.

## 7. Next Steps (Owner)
1. Choose the LLM(s) to test.
2. Test LLM symbol finding, boxes and connections on synthetic drawings, against the graph files.
3. Label Include/Exclude on OPEN100 drawings with the final criteria, then test LLM decisions against those labels.
4. Decide on symbol vs tag marking and the ISA/placeholder-tag adjustments to the criteria, based on the test results.
5. Check the dataset licence.
