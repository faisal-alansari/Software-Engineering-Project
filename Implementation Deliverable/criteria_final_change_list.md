# Change List: Moving the Project to the Final Criteria

**Date:** 2026-11-10
**New criteria:** `equipment_selection_criteria_final.md`
**Replaces:** `equipment_selection_criteria.md` (original, "A") and `equipment_selection_criteria_updated.md` (updated draft, rules R01–R31 and M01–M05)

This file only lists what has to change in the rest of the project. Nothing listed here has been edited yet.

---

## 1. Old Rule IDs → New Rule IDs

| Old ID | Old rule | New ID | Change |
|---|---|---|---|
| R01 | Nonphysical control/logic → Exclude | S02, S09 | Same meaning; non-physical instrument functions are now listed explicitly in S09. |
| R02 | Major equipment → Include | S04 | List extended: separators, flash vessels, accumulators, condensers, compressors, fans, ejectors, filters/strainers/purifiers. |
| R03 | Physical instruments → Include | S06, S07, S08 | Split into measuring devices, sight glasses, physical switches. |
| R04 | Main process manual valves → Include | S21 | Same. |
| R05 | Actuated valve → Include if role established, else Review | S20 | **Changed:** actuated → Include by type, unless a function rule (S12–S17) applies first. |
| R06 | Instrument-only isolation → Exclude; GT marked cases → Review | S12, S13 | **Changed:** always Exclude; Review only if it's unclear whether the valve serves only the instrument. No GT exception. |
| R07 | Minor maintenance drain/vent → Exclude | S14 | **Changed:** every drain/vent valve is Exclude by default (unclear role is no longer Review), including actuated ones. |
| R08 | Operating drain → Include, unclear → Review | S15 | **Changed:** Include only when clearly shown; otherwise Exclude (S14). |
| R09 | Maintenance bypass → Exclude | S16 | **Changed:** every bypass/recirculation/minimum-flow valve is Exclude by default, including actuated ones. |
| R10 | Operating bypass → Include, unclear → Review | S17 | **Changed:** Include only when clearly part of normal operation; otherwise Exclude (S16). |
| R11 | Relief/emergency/special → Review | S19, P03 | **Changed:** relief/safety/spring-loaded → Include. Emergency use is handled by P03 (rare use is no reason to Exclude). |
| R12 | Minor fittings → Exclude | S23 | List extended: steam traps, restriction orifices, sample points, silencers, expansion joints. |
| R13 | Auxiliary-service neutrality | P04 | Now a principle. |
| R14 | Repeated distinct equipment | P07 | Now a principle. |
| R15 | Package internals | P05 | Merged into the boundary principle. |
| R16 | Reference-only interfaces → Exclude | S01 | Merged. |
| R17 | Drawing information → Exclude | S01 | Merged. |
| R18 | Boundary neutrality | P05 | Now a principle. |
| R19 | Operating-position neutrality | P06 | Now a principle. |
| R20 | Optional/not installed → Exclude/Review | S03 | **Changed:** not installed, optional, spare, future and removed → all Exclude. |
| R21 | Missing tag → status follows type | S25 | **Changed:** missing tag on a would-be Include item → Review. |
| R22 | Insufficient context → Review | S27 | Same. |
| R23 | Policy/evidence conflict → Review | Retired; S26 | Old annotations are no longer evidence (P08). The only remaining conflict rule is KKS vs symbol → Review (S26). |
| R24 | Ambiguous field/control label → Review | S08, S09, S10 | **Changed:** physical field switch → Include; alarm/controller/HOS/GS/DCS → Exclude; unclear switch → Review. |
| R25 | Terminal/junction boxes → Review | S24 | **Changed:** → Exclude. |
| R26 | Operating filters/strainers → Include | S04 | Merged into major equipment. |
| R27 | Check valves → Review | S18 | **Changed:** → Exclude. |
| R28 | Drivers/embedded parts → Review | S05 | **Changed:** part of the parent; not a separate item. |
| R29 | Repeated tag representations → Review | S11 | **Changed:** same tag = one device, counted once. |
| R30 | Hydraulic trip devices | S20, S02 | Physical trip valves → Include; voting label → Exclude. |
| R31 | Notes and installation qualifiers | S01, S03 | Merged. |
| M01 | Mark the identity block, body allowed | K03, K04 | **Changed:** tag block only; symbol only when there is no tag block. |
| M02 | Grouped marks → Review membership | Retired | Each item is marked on its own (K03). |
| M03 | Colour semantics unknown | K02, K05 | **Changed:** one colour; colour has no meaning. |
| M04 | Readability/completeness check | K01, K03 | Merged. |
| M05 | Page/coordinate fidelity | Retired from criteria | An implementation requirement; stays in the architecture documents. |
| – | (new) | Section 3 | KKS equipment-unit code first for type, then symbol/bubble letters, disagreement → Review (S26). |
| – | (new) | S07 | Sight glasses / flow indicators → Include. |

Every section of the original criteria (A1–A13) is covered: A1/A10/A11 → P01, S23; A2 → S04; A3 → S06; A4 → S12; A5 → S20, S21; A6 → P09, S21, S22; A7 → S14, S15; A8 → S16, S17, P03; A9 → S02, S09; A12 → S19, S13, S22, S27; A13 → Section 5.

---

## 2. Main Policy Changes Against the Current Project Rules

1. Missing/unreadable tag on a would-be Include item → **Review** (was: status follows the type).
2. Physical field switches → **Include**; alarms, controllers, HOS, GS → **Exclude**; unclear switch → **Review** (was: all Review).
3. Relief/safety valves → **Include** (was: Review).
4. Check valves → **Exclude** (was: Review).
5. Terminal/junction boxes → **Exclude** (was: Review).
6. Motors, drivers, built-in heaters → part of the parent (was: Review).
7. Hydraulic trip valves → **Include** (was: Review).
8. Drain/vent/bypass valves → **Exclude** by default, even when actuated (was: Review when unclear; actuated → Include).
9. Instrument isolation valves → **Exclude**, no GT exception (was: Review for the marked GT cases).
10. Sight glasses → **Include** (was: no rule → Review).
11. Not installed / optional / spare / future / removed → **Exclude** (was: partly Review).
12. Marking: one colour, **tag block only**, symbol if there is no tag block (was: one colour around the item and its tag).
13. Type identification: **KKS first**, then symbol; disagreement → Review (new).
14. The criteria are now final project policy, decided by the project owner (were: a draft needing department validation).

---

## 3. Places to Update Later

| File | What to change |
|---|---|
| `architecture_deliverable/Architecture_Report.md` | A.5 rule table and wording ("simplified version of the updated criteria", "draft"); FR-20 marking (tag block only); D.6 rule details; the traceability row for the criteria; terminology table; any R-IDs. |
| `Phase1_Requirements_and_Scope.md` | §5 rule table and decisions D8, D9, D16, D17, D39. |
| `Phase3_AI_ML_Architecture.md` | Class-to-rule mapping (e.g. `Sight_glass` now Include, S07); R-IDs; the KKS-first type step. |
| `Phase5_Interfaces_Workflow_and_Data.md` | `rule_ids` examples, the `other` type list and rule-set codes. |
| `Phase7_Testing_and_Evaluation.md` | Rule test cases; use the worked examples E01–E53. |
| `Memory.md` §6 | Points to `equipment_selection.md`; change it to the final file and update the summary. |
| `project_proposal.md` | Wording "provided by the department and validated by domain experts". Decide whether to keep it (the proposal is already submitted). |
| `architecture_deliverable/Technical_Validation_1/` (`stage3.py`, `inventory.py`, README) | Old R-IDs. The measured results were produced under the old rules and stay as recorded. |
| `architecture_deliverable/Technical_Validation_2/tv2app/jobs.py` | Old R-IDs. |

---

## 4. Adjustments to the Synthetic Drawings (from 2026-11-12)

The project now uses only the synthetic drawings (no KKS, random tags). The final criteria are being adjusted point by point, after each point is agreed with the owner.

| Date | Point | What changed in the criteria |
|---|---|---|
| 2026-11-12 | 1. Type identification | Section 3: symbol shape first, tag prefix second (as a check only), Review if they disagree. The KKS code table was removed. S25 and step 10 now say "readable tag" instead of "readable KKS tag". S26 is now "symbol shape and tag prefix disagree". E33 and E46 reworded. Glossary: KKS and equipment-unit code replaced by tag prefix and bubble type. Item 13 in Section 2 above is superseded. |
| 2026-11-12 | 2. Rules that cannot be tested on synthetic drawings | Kept as policy and marked *Not tested on synthetic drawings*: S03, S04, S05, S07, S11, S24 and P05. A note at the start of Section 4 explains the mark (checked by unit tests with made-up items only). Section 7 says worked examples that use these rules are unit-test cases only. |
| 2026-11-12 | 3. Valve rules | Option A selected: on synthetic drawings valves are decided by shape only. New table in Section 3 lists the valve shapes and tag prefixes. Section 4.4 says S12–S17 and S22 are not applied there and every valve counts as on the main process path, so relief → Include (S19), check → Exclude (S18), actuated → Include (S20), all other valves → Include (S21). S12–S17 and S22 marked *Not tested on synthetic drawings*. Decision step 5 notes the skipped sub-steps. |
| 2026-11-12 | 4. Instrument rules | Section 4.3: on synthetic drawings instruments are decided by bubble type. Plain circle (GI, GRI, GLR) → Include (S06); plain circle RO-10 → Exclude (S23, restriction orifice); single-line (SDL), double-line (DDL) and circle-in-square (ZLC, ZLO) → Exclude (S09); plain square (STA) and LG-10 box → Review (S27). S08 and S10 marked *Not tested on synthetic drawings* (no physical field switches). Decision step 6 points to the table. The idea of using dashed lines as signal lines was dropped (drawing note 24: dashed lines are alternate lines). |
| 2026-11-12 | 5. General items | Section 4.5: table of the synthetic "general" items. Untagged fittings (end caps, flanges, drain/vent/sample connections, reducers, insulated sections) → Exclude (S23); tagged `OP-` triangles and `CS-` zigzag boxes → Review (S27); flow arrows → Exclude (S01). Pipe-size text is not a tag. Background areas are drawing information (S01). |
| 2026-11-12 | 6. Random tags | S25 kept as it is (Include item with no readable tag → Review). Note added: on synthetic drawings a tag is only the item's name, with no register or format check; its only other use is the prefix check (S26). |
| 2026-11-12 | 1 (revised). Type identification | Section 3: the symbol shape gives the class; the tag prefix gives the kind inside the class from a fixed prefix table (`config/tag_prefixes.csv`). S26 is now "class from shape and class from prefix disagree"; an unknown prefix → S27. Replaces "tag as a check only". |
| 2026-11-12 | 7. Marking | Section 6: on synthetic drawings the mark goes around the item's symbol (as K04). K03 and K06 marked *Not tested on synthetic drawings*. |
| 2026-11-12 | S26 extended | S26 also covers a symbol the model read as two classes when the tag prefix cannot tell which is right (found on drawing 91: an LG box read both as an off-page connector and as a fitting). |
