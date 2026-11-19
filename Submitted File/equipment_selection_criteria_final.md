# Equipment-Selection Criteria for VR Scope (Final)

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Version:** Final, 2026-11-10. Being adjusted to the synthetic drawings from 2026-11-12 (points 1–7 done).
**Status:** The single criteria for this project. It replaces `equipment_selection_criteria.md` (original) and `equipment_selection_criteria_updated.md` (updated draft). Nothing in those files applies unless it is repeated here.

---

## 1. Purpose and Statuses

These criteria decide which items on a P&ID belong in the VR equipment scope. The aim is to select the **physical equipment that matters for process operation, monitoring, control or protection** and to leave out maintenance-only parts, small fittings, drawing information and control-system logic.

Every detected item gets exactly one initial status:

| Status | Meaning |
|---|---|
| **Include** | The item belongs in the VR scope. |
| **Exclude** | The item does not belong in the VR scope. |
| **Review** | The rules cannot decide from what the drawing shows. A person decides. |

The status set by these rules is a suggestion. The user can change any status, and every Review item must be resolved to Include or Exclude before the drawing is approved.

---

## 2. Core Principles

| ID | Principle |
|---|---|
| **P01** | Physical equipment that matters for operation, monitoring, control or protection is Include. Logic, signals, drawing information, maintenance-only parts and small fittings are Exclude. |
| **P02** | If the rules cannot decide, the result is Review. The system never guesses. |
| **P03** | Rare use is never a reason to Exclude. Emergency, startup and standby equipment is judged by the same rules as everything else. |
| **P04** | The system or service an item belongs to (drain system, oil system, cooling, air extraction or another auxiliary system) never decides its status by itself. Each item is judged by its own type and function. |
| **P05** | Supplier or package boundaries (for example "BY STG" or a vendor package outline) never change the decision. Every item inside or outside the boundary follows the normal rules. *Not tested on synthetic drawings.* |
| **P06** | Valve position (normally open, normally closed, open or closed symbol) never changes the decision. |
| **P07** | Every physical item in repeated or parallel arrangements (duty/standby, 2 x 100%, 3 x 50%, A/B/C trains) is judged and listed separately. One tag drawn several times is still one device (rule S11). |
| **P08** | Old annotated drawings are not criteria. A mark, a missing mark or a mark colour on an old drawing never decides an item's status. |
| **P09** | Manual operation alone never makes a valve Exclude. A manual valve is judged by its function. |

---

## 3. How the Equipment Type Is Identified

Most rules depend on the equipment type. The drawings used in this project are synthetic: they have no KKS tags, and their tags are randomly generated. The type is therefore found in this order:

1. **Symbol shape first.** The symbol shape gives the **class**: valve, instrument or fitting (and, on real drawings, major equipment).
2. **Tag prefix next.** The tag prefix gives the **kind inside the class**, from a fixed prefix table (the tables below; in the code, `config/tag_prefixes.csv`):
   - the valve kind, for example a check valve, a relief valve, or a valve with an actuator,
   - the instrument bubble type (a plain circle, a circle with a single or double line, a circle inside a square, a square), which shows where the instrument sits and whether it is a field device or a control-system function.
   On the synthetic drawings each prefix always goes with one shape. On drawing 91 the prefix table was right every time it disagreed with picture matching of the symbol shape.
3. **Review.** If the class from the shape and the class from the prefix disagree (for example a valve symbol with the fitting prefix `OP-`), the item is Review (S26). If the tag has no known prefix, the kind is unknown and the item is Review (S27).

The shape and prefix give the **type only**. It never decides a valve's function (drain, vent, bypass, instrument isolation). Function comes from the drawing.

**Valve shapes on the synthetic drawings** (checked on drawings 91, 9, 431, 66 and 189; each shape kept the same tag prefix):

| Shape | Tag prefix | Valve kind |
|---|---|---|
| Z-shape with a dot | `KL-` | Check valve (S18) |
| Bowtie with a half-circle (diaphragm) on the stem | `CV-` | Valve with an actuator (S20) |
| Circle with an X; filled circle between two bars | `ERV-`; `RV-` | Treated as relief valves (S19). This comes from the tag prefix only; the shapes are not the standard relief symbol. |
| All other valve shapes (open, ball, globe, filled, half-filled and other bowties) | `GH-`, `IJ-`, `AV-`, `EF-`, `CD-`, `UV-`, `WX-`, `DV-`, `ST-`, `MN-`, `QR-`, `AB-` | Manual valves of various kinds (S21). The exact kind does not change the status. |

---

## 4. Selection Rules

Rules marked *Not tested on synthetic drawings* stay part of the policy and are checked by unit tests with made-up items, but the synthetic drawings contain nothing they apply to (no major equipment, motors, boxes, sight glasses, supplier boundaries, "not installed" items or repeated tags), or, for the valve function rules S12–S17 and S22, no valve function that the random layout can show. Their accuracy on drawings is therefore not measured.

### 4.1 Not equipment, logic and installation

| ID | Item | Status | Notes |
|---|---|---|---|
| **S01** | Drawing information: title block, notes, legend and legend examples, tables, system headings, line numbers, off-page connectors, continuation arrows and diamonds, package or supplier boundary outlines | **Exclude** | Not equipment. Its text can still be read as context for nearby items. An equipment caption that names a real item (e.g. a tank or heat-exchanger caption) belongs to that item and is not drawing information. |
| **S02** | Control-system logic: DCS/PLC functions, logic blocks, interconnecting-logic symbols, signal lines, voting labels such as "2 out of 3" | **Exclude** | A physical device controlled by the logic is judged separately by its own rule. |
| **S03** | Equipment the drawing states is **not installed, optional, spare, future or removed** | **Exclude** | Applies only when the drawing text says so for that item. "Standby" (an installed duty/standby unit) is not "spare" and does not trigger this rule. *Not tested on synthetic drawings.* |

### 4.2 Major equipment

| ID | Item | Status | Notes |
|---|---|---|---|
| **S04** | Major equipment: pumps (including vacuum, emergency, startup and standby pumps), tanks, expansion tanks, vessels, separators, flash vessels, accumulators, heaters, heat exchangers, coolers, condensers, filters, strainers, purifiers, compressors, fans, ejectors | **Include** | Each unit is a separate item (P07). *Not tested on synthetic drawings.* |
| **S05** | Parts of a parent item: motors and drivers of pumps, fans and compressors; actuators of valves; heaters built into a tank | **Exclude** as a separate item | They are part of their parent. The parent item carries the status. *Not tested on synthetic drawings.* |

### 4.3 Instruments

**On the synthetic drawings, instruments are decided by bubble type.** The bubble letters there are mostly fixed by the drawing generator, so they carry little meaning. The bubble type follows the ISA convention for where the instrument sits: a field device is Include, a control-room, panel or DCS function is Exclude. Letters are used only where they have a real ISA meaning (Section 3).

| Bubble type | Tags seen | Meaning | Status |
|---|---|---|---|
| Plain circle | GI, GRI, GLR | Field-mounted instrument | **Include** (S06) |
| Plain circle | RO-10 | Restriction orifice (ISA "RO"), not a measuring device | **Exclude** (S23) |
| Circle with a single line | SDL | Shown in the control room | **Exclude** (S09) |
| Circle with a double line | DDL | Shown on an auxiliary or local panel | **Exclude** (S09) |
| Circle inside a square | ZLC, ZLO | DCS shared display (position lights) | **Exclude** (S09) |
| Plain square | STA | Unclear; not a standard ISA bubble | **Review** (S27) |
| Box with "LG-10" and two numbers | LG-10 | Unclear; LG means level gauge, but the box shape is not a standard bubble | **Review** (S27) |

No physical field switches appear on the synthetic drawings.

| ID | Item | Status | Notes |
|---|---|---|---|
| **S06** | Physical measuring devices: transmitters (PT, PDT, LT, TT, FT, …), local indicators and gauges (PI, TI, LI, FI, …), primary elements (FE, TE, …), analyzers (QE, QIT, …) | **Include** | Each redundant device (A/B/C) and each primary element is a separate item. A flow-measuring element (FE) is Include; a restriction orifice is not a measuring device (S23). |
| **S07** | Sight glasses and visual flow indicators | **Include** | *Not tested on synthetic drawings.* |
| **S08** | Physical field switches: pressure (PS, PDS), level (LS), temperature (TS), flow (FS), position and limit (ZS, ZSO, ZSC) | **Include** | Also applies to a switch whose label carries an alarm letter (e.g. PSA, LSA, TSA) when it is a physical switch in the field. *Not tested on synthetic drawings.* |
| **S09** | Non-physical functions: alarm-only labels (e.g. PA), controllers (PIC, FIC, …), HOS, GS, push buttons, software-only switches and other DCS functions | **Exclude** | These are control-system functions, not field devices. |
| **S10** | A switch where it is unclear whether it is a physical field device or a control-system function | **Review** | *Not tested on synthetic drawings.* |
| **S11** | One tag drawn several times with different bubbles (e.g. DPIT and PA both tagged `10MAJ31CP001`) | One item | Same tag = one physical device. Its status is decided once, from the physical device (here the DPIT, S06 → Include). The other bubbles are linked appearances of that device, not separate items. *Not tested on synthetic drawings.* |

### 4.4 Valves

Valve rules are applied **in the order of the decision sequence in Section 5** (step 5). The function rules (S12–S17) come before the actuated rule (S20). So a drain, vent, bypass or instrument-isolation valve with an actuator is still Exclude.

**On the synthetic drawings, valves are decided by shape only.** Their layout is randomly generated, so no valve has a function the drawing can show (no real main path, drain, vent, bypass or instrument-only branch). The function rules S12–S17 and S22 are therefore not applied, and every valve on these drawings counts as on the main process path. The result: relief valve → Include (S19), check valve → Exclude (S18), actuated valve → Include (S20), every other valve → Include (S21).

| ID | Item | Status | Notes |
|---|---|---|---|
| **S12** | Instrument isolation, root, bleed, equalizing and manifold valves: valves that serve only an instrument | **Exclude** | Applies to manual and actuated valves. *Not tested on synthetic drawings.* |
| **S13** | A valve where it is unclear whether it serves only an instrument | **Review** | *Not tested on synthetic drawings.* |
| **S14** | Drain and vent valves | **Exclude** | Default for every drain or vent valve, manual or actuated, unless S15 applies. *Not tested on synthetic drawings.* |
| **S15** | Drain or vent valve with a clearly shown operating role | **Include** | Only when the drawing clearly shows it is used in normal operation (see "clearly shown" below). *Not tested on synthetic drawings.* |
| **S16** | Bypass, recirculation and minimum-flow valves | **Exclude** | Default for every bypass, recirculation or minimum-flow valve, manual or actuated, unless S17 applies. *Not tested on synthetic drawings.* |
| **S17** | Bypass, recirculation or minimum-flow valve that is clearly part of normal operation | **Include** | Only when clearly shown (see below). *Not tested on synthetic drawings.* |
| **S18** | Check valves (non-return valves) | **Exclude** | |
| **S19** | Relief valves, safety valves and spring-loaded pressure devices | **Include** | Applies wherever the device sits, including on a drain or vent line. |
| **S20** | Actuated valves: motorized, pneumatic, hydraulic, solenoid; including the hydraulic valves of a trip unit | **Include** | Only when none of S12–S17 applies. The trip unit's voting label and outline are logic or drawing information (S02, S01). |
| **S21** | Manual valve on the main process path | **Include** | Isolating, routing or operating valves on the main process line. |
| **S22** | Manual valve whose function cannot be seen from the drawing | **Review** | *Not tested on synthetic drawings.* |

**"Clearly shown" (S15, S17)** means the drawing itself shows the operating role, for example:
- text on the drawing names a normal operating use (e.g. "warm-up", "condensate drain to drain tank", "minimum flow"), or
- the line connections show the valve is in a path used in normal operation (e.g. a drain train leading to a drain tank and pumps, or a pump minimum-flow line).

These are **not** enough by themselves: an actuator, valve size, the tag number, or a mark on an old annotated drawing.

### 4.5 Small items and boxes

**On the synthetic drawings,** the answer key groups small items as "general". Untagged ones are pipe fittings; the two tagged kinds have no clear meaning.

| Item | What it looks like | Tag | Status |
|---|---|---|---|
| End caps and blind ends | One or two short bars across a line end | None | **Exclude** (S23) |
| Flanges | A pair of bars across a line | None | **Exclude** (S23) |
| Drain, vent or sample connection | Flange with open or filled circles, often with a size (e.g. 13") | None | **Exclude** (S23) |
| Reducers | Trapezoid with sizes (e.g. 3"x1") | None | **Exclude** (S23) |
| Insulated pipe sections | Long box marked "INS (…°C)" | None | **Exclude** (S23) |
| Triangle with a bar | Looks like a diode; could be an orifice plate or something else | `OP-` | **Review** (S27) |
| Zigzag in a box | Could be an electric heater (S04) or heat tracing (S23) | `CS-` | **Review** (S27) |
| Flow-direction arrows | Filled triangle on a line | None | **Exclude** (S01) |

In short: a general item **with a tag → Review**, a general item **without a tag → Exclude** (S23). Pipe-size text next to an item (e.g. `3"x1"`, `13"`) is not a tag. The page margins and the notes/title-block area (the answer key's "background") are drawing information (S01), not items.

| ID | Item | Status | Notes |
|---|---|---|---|
| **S23** | Small items and fittings: reducers, flanges, blinds, spectacle blinds, steam traps, restriction orifices, sample points, silencers, expansion joints and other pipe fittings | **Exclude** | |
| **S24** | Terminal boxes, junction boxes and other electrical boxes | **Exclude** | *Not tested on synthetic drawings.* |

### 4.6 Tags and fallback

| ID | Item | Status | Notes |
|---|---|---|---|
| **S25** | An item that would be **Include** but has no readable tag | **Review** | The user checks or adds the tag. Items that would be Exclude stay Exclude without a tag. On the synthetic drawings the tags are random: a tag is only the item's name, so it is not checked against a tag register or a format. Its only other use is the prefix check (S26). |
| **S26** | The class from the symbol shape and the class from the tag prefix disagree | **Review** | Example: a valve symbol with the fitting prefix `OP-`. Also applies when the same symbol was read as two classes and the tag prefix cannot tell which is right. |
| **S27** | Unknown type, or no rule applies | **Review** | |

---

## 5. Decision Sequence

Apply steps 1–9 in this order and stop at the first step that gives a status. Then apply step 10 to every Include result. Step 11 applies only if steps 1–9 gave no status.

1. **Drawing information?** → Exclude (S01).
2. **Control-system logic or signal?** → Exclude (S02).
3. **Drawing says not installed, optional, spare, future or removed?** → Exclude (S03).
4. **Identify the type** (Section 3). Shape and tag prefix disagree → Review (S26). Type unknown → Review (S27).
5. **Valve?** Check these in order. On the synthetic drawings, sub-steps 3, 4, 5 and 8 are skipped, and every valve that reaches sub-step 7 counts as on the main process path (Section 4.4).
   1. Relief, safety or spring-loaded device → Include (S19).
   2. Check valve → Exclude (S18).
   3. Serves only an instrument → Exclude (S12). Unclear whether it serves only an instrument → Review (S13).
   4. Drain or vent valve → Include if an operating role is clearly shown (S15); otherwise Exclude (S14).
   5. Bypass, recirculation or minimum-flow valve → Include if clearly part of normal operation (S17); otherwise Exclude (S16).
   6. Actuated → Include (S20).
   7. Manual, on the main process path → Include (S21).
   8. Otherwise → Review (S22).
6. **Instrument?** On the synthetic drawings, the bubble-type table in Section 4.3 gives the status.
   1. Several bubbles share one tag → treat them as one item (S11). Decide its status from the physical device among the bubbles (a measuring device or a field switch), using the steps below. The other bubbles are linked appearances. The order in which the bubbles are found does not matter.
   2. Measuring device → Include (S06). Sight glass or flow indicator → Include (S07).
   3. Switch: physical field switch → Include (S08); non-physical → Exclude (S09); unclear → Review (S10).
   4. Alarm-only, controller, HOS, GS, push button or other DCS function → Exclude (S09).
7. **Part of a parent** (motor, driver, actuator, built-in heater)? → Exclude as a separate item (S05).
8. **Major equipment?** → Include (S04).
9. **Small item, fitting or electrical box?** → Exclude (S23, S24).
10. **Missing tag check.** If the result so far is Include and the item has no readable tag → Review (S25).
11. **Nothing applied** → Review (S27).

---

## 6. Marking Rules

**On the synthetic drawings, the mark goes around the item's symbol** (as in K04), not around the tag block. The reading step gives a box around each symbol but not around its tag, and the answer keys contain symbol boxes, so symbol marks can be checked. For an instrument the bubble holds its own tag, so the bubble is marked.

These rules apply only to the exported, annotated P&ID.

| ID | Rule |
|---|---|
| **K01** | Only items whose final, user-confirmed status is Include are marked. Exclude items are never marked. Review cannot appear in the exported drawing, because every Review item is resolved before approval. |
| **K02** | All marks use one single colour. |
| **K03** | The mark goes around the item's **tag block only**, without covering any of the tag text. *Not tested on synthetic drawings.* |
| **K04** | If an Include item has no tag block on the drawing, the mark goes around the equipment symbol instead. |
| **K05** | Colour has no meaning. Colours used on old annotated drawings (e.g. green and blue) are ignored. |
| **K06** | A device drawn with several bubbles under one tag (S11) is marked once, on the tag block of the physical device (e.g. the DPIT, not the PA bubble). *Not tested on synthetic drawings.* |

---

## 7. Worked Examples (Regression Cases)

Each case shows the status the rules give. The tags come from the department's GT and ST drawings and are examples only. Cases that use a rule marked *Not tested on synthetic drawings* are checked by unit tests only.

| Case | Item | Status | Rule |
|---|---|---|---|
| E01 | Drainage vessel `MBP40 BB001` | Include | S04 |
| E02 | Spring-loaded pressure device `MBP40 AA191` on the vessel branch | Include | S19 |
| E03 | Valve `MBN41 AA403` on a branch that serves only a pressure gauge (old GT drawing marks it) | Exclude | S12, P08 |
| E04 | Gauge-branch valve `MBN44 AA304` where it is unclear whether the branch serves only the gauge | Review | S13 |
| E05 | Off-page reference diamond `665 A` | Exclude | S01 |
| E06 | Motorized steam-admission valve `MAA11 AA051` on the main steam path | Include | S20 |
| E07 | Admission bypass valve, actuated, with no operating role shown on the drawing | Exclude | S16 |
| E08 | Same bypass valve, with the drawing clearly showing it is used in normal operation | Include | S17 |
| E09 | `HOS MAC80AA101` label | Exclude | S09 |
| E10 | Emergency oil pump | Include | S04, P03 |
| E11 | Hydraulic trip valve `MAX43 AA171` inside the "2 out of 3 tripping unit" | Include | S20 |
| E12 | The "2 out of 3" voting label and the outline around the trip unit | Exclude | S02, S01 |
| E13 | Oil filters `MAX13 AT001` and `MAX13 AT002` (2 x 100%) | Include, each | S04, P07 |
| E14 | Drain tank `MAV91 BB001` and its drain pump in the purification unit | Include, each | S04, P04 |
| E15 | Clean drain pumps `10LCM21AP001` and `10LCM22AP001` | Include, each | S04, P07 |
| E16 | Clean drain tank `10LCM20BB001`, not marked on the old annotated drawing | Include | S04, P08 |
| E17 | Root valve below a level transmitter | Exclude | S12 |
| E18 | Condensate pumps A, B and C (3 x 50%) | Include, each | S04, P07 |
| E19 | Emergency makeup valve, actuated, on the makeup line | Include | S20, P03 |
| E20 | Flow element `11LCA61CF001` FE and its transmitters FIT A, B and C | Include, 4 items | S06 |
| E21 | FIC controller block for the same flow loop | Exclude | S09 |
| E22 | DPIT and PA bubbles both tagged `10MAJ31CP001` | One item, Include (the DPIT); the PA bubble is a linked appearance | S11, S06, K06 |
| E23 | Terminal box `10MAJ31GA003` | Exclude | S24 |
| E24 | Heat exchanger `10MAJ31AC001` | Include | S04 |
| E25 | "Inter connecting logic" diamond, or its legend example | Exclude | S02, S01 |
| E26 | Flow indicator (FI) on the ejector vent line | Include | S06 |
| E27 | Manual vent valve next to that FI | Exclude | S14 |
| E28 | Note saying a strainer cannot be installed, with no strainer symbol drawn | No item | S01 |
| E29 | Strainer symbol labelled "not installed" | Exclude | S03 |
| E30 | Clean and dirty oil tanks `10MAV93BB001` and `10MAV94BB001` | Include, each | S04 |
| E31 | Heater built into a tank | Exclude as a separate item (the tank is Include) | S05, S04 |
| E32 | Electric motor drawn next to a pump | Exclude as a separate item (the pump is Include) | S05, S04 |
| E33 | Pump with no readable tag | Review | S25 |
| E34 | Pipe reducer with no tag | Exclude | S23 |
| E35 | Physical level switch on a vessel | Include | S08 |
| E36 | `PSA MBP40 CP101` on the drainage vessel, a physical pressure switch in the field | Include | S08 |
| E37 | The same kind of PSA label, where it is unclear whether it is a field switch or a DCS alarm | Review | S10 |
| E38 | ZSO/ZSC limit switches on a valve, physical | Include | S08 |
| E39 | Software-only position status label | Exclude | S09 |
| E40 | Check valve on a pump discharge | Exclude | S18 |
| E41 | Motorized drain valve, no operating role shown | Exclude | S14 |
| E42 | Actuated valve that serves only an instrument | Exclude | S12 |
| E43 | Relief valve that discharges into a drain line | Include | S19 |
| E44 | Pump inside a "BY STG" supplier boundary | Include | S04, P05 |
| E45 | The "BY STG" boundary outline and its caption | Exclude | S01 |
| E46 | Tag prefix says control valve (`CV-`) but the symbol is a check valve | Review | S26 |
| E47 | Normally closed manual valve on the main process path | Include | S21, P06 |
| E48 | Manual valve whose function cannot be seen | Review | S22 |
| E49 | Sight glass on a tank | Include | S07 |
| E50 | Steam trap on a drain line | Exclude | S23 |
| E51 | Restriction orifice (`BP` code) | Exclude | S23 |
| E52 | Pump labelled "spare" (not installed) | Exclude | S03 |
| E53 | Standby pump of a duty/standby pair (installed) | Include | S04, P03 |

---

## 8. Glossary

| Term | Meaning |
|---|---|
| **Tag prefix** | The letters before the number in a tag (e.g. `CV` in `CV-29218`). On the synthetic drawings it gives the kind inside the class (valve kind, bubble type) from the prefix table. |
| **Bubble type** | The outline of an instrument bubble (plain circle, circle with a single or double line, circle inside a square, square). It follows the ISA convention for where the instrument sits. |
| **Bubble letters** | The letters in an instrument bubble that give its function (e.g. PT transmitter, PI gauge, PS switch, PA alarm, PIC controller). |
| **Main process path** | The line that carries the system's main flow (e.g. pump suction and discharge lines, the main steam or oil line), as opposed to instrument, drain, vent or bypass branches. |
| **Instrument isolation valve** | A small valve (root, isolation, bleed, equalizing or manifold valve) that exists only to isolate or service an instrument. |
| **Operating drain / vent** | A drain or vent valve that is used in normal operation, not only for maintenance (S15). |
| **Primary element** | The part of a measurement that sits in the process (e.g. a flow orifice FE or a temperature element TE). |
| **Restriction orifice** | A plate that limits flow. It does not measure anything (S23). |
| **Physical field switch** | A real switch installed in the plant that changes state at a set value or position (S08). |
| **Linked appearance** | Another bubble on the drawing with the same tag as a device that has already been counted (S11). |
| **Tag block** | The text box or bubble that holds an item's tag on the drawing. |
