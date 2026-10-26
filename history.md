# Project History

### 2026-10-26 | Manual Add Equipment Added to Scope

**Category:** Scope Change

**Status:** Selected

**Summary:** Users can draw a box to add equipment the detector missed, choose its type and set Include/Exclude. Users can also move/resize any box, mark a false detection as "Not equipment" (kept, undoable), and correct a detected item's type (the rules then suggest a new status).

**Reason:** Professor's feedback point 6: the proposal's review workflow could not correct missed detections, the most important detection error.

**Outcome / Next Direction:** Moves from "future work" in the proposal to the full system. Interfaces defined in Phase 5.

### 2026-10-26 | Manual KKS/Tag Entry and Correction

**Category:** Scope Change

**Status:** Selected

**Summary:** The KKS/tag of any item can be typed or corrected at any time, and the OCR value is kept separately. A missing KKS on an Include item shows a warning at approval but does not block it.

**Reason:** Professor's feedback point 7: equipment identity matters to the VR workflow even when OCR fails.

**Outcome / Next Direction:** Open question: whether the VR team needs only the marked drawing or also a KKS list. Both are supported by the exports (annotated PDF, CSV of all items, CSV of Include items).

### 2026-10-26 | Progressive Three-Stage Equipment Selection

**Category:** Decision

**Status:** Selected

**Summary:** The final system applies type-only rules first, then nearby text/OCR, then a context-aware method, and only for items still in Review. Later stages never overturn an earlier Include/Exclude. Unresolved items stay Review. Separately, all three approaches are evaluated independently on the same held-out drawings.

**Reason:** Professor's feedback point 4: many decisions need process context, and the three approaches must be compared.

**Outcome / Next Direction:** Context-aware method to be chosen in Phase 3. Earlier "optional VLM/topology" idea superseded.

### 2026-10-26 | Equipment-Selection Rule Basis

**Category:** Decision

**Status:** Selected

**Summary:** Use the updated 31-rule criteria draft in simplified form: only rules whose evidence the system can supply are applied, everything else goes to Review. Unknown valve function goes to Review. Actuated valves are Include by type (original baseline rule), pipe fittings are Exclude by type. No GT/ST-specific rules. Each item shows its rule ID and reason. Rules stay labelled as a draft needing engineering validation.

**Reason:** Keeps the GT/ST lessons while staying feasible for one semester and avoiding forced decisions.

**Outcome / Next Direction:** Draft Include/Exclude/Review table recorded in the Phase 1 specification.

### 2026-10-26 | Evaluation Approach and Workflow Study

**Category:** Decision

**Status:** Planned

**Summary:** Reference labels come from the department's existing original/annotated P&ID pairs: marked = Include, unmarked = Exclude, with criteria-supported but unmarked items listed as annotation discrepancies. The 13 pairs used to develop the criteria are excluded from the held-out set. Target: at least 60% correctly assisted, with a false-Exclude cap set after baseline testing. False Excludes are broken down by rule, type and stage. The project owner runs the manual vs AI-assisted study on comparable drawing sets, measuring total time, correction time, missed equipment, false exclusions and output quality.

**Reason:** Professor's feedback point 5, and avoiding labelling from scratch.

**Outcome / Next Direction:** Detailed evaluation and study design in Phase 7.

### 2026-10-26 | Users, Data Handling and Performance Targets

**Category:** Decision

**Status:** Selected

**Summary:** 5–6 users (classmates and project owner) with identical permissions. Classmates take part only in the supervised multi-user demo, not in labelling or accuracy evaluation. Company drawings are allowed for development, evaluation and demo. No access control beyond anonymous sessions. Session data is deleted after 7 days of inactivity, and users can delete their own data. Targets: 95% of non-AI requests under 3 s with 6 users, designed for 10, AI processing at most 3 min per page (provisional), peak AI memory at most 24 GB.

**Reason:** Rubric requires measurable targets; confidentiality of company drawings.

**Outcome / Next Direction:** AI time and parallel job limit confirmed in Phase 4 testing. Phase 1 specification approved; Phase 2 not started.
