# Equipment-Selection Criteria for VR Scope (Final)

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Version:** Final, 2026-11-10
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
| **P05** | Supplier or package boundaries (for example "BY STG" or a vendor package outline) never change the decision. Every item inside or outside the boundary follows the normal rules. |
| **P06** | Valve position (normally open, normally closed, open or closed symbol) never changes the decision. |
| **P07** | Every physical item in repeated or parallel arrangements (duty/standby, 2 x 100%, 3 x 50%, A/B/C trains) is judged and listed separately. One tag drawn several times is still one device (rule S11). |
| **P08** | Old annotated drawings are not criteria. A mark, a missing mark or a mark colour on an old drawing never decides an item's status. |
| **P09** | Manual operation alone never makes a valve Exclude. A manual valve is judged by its function. |

---

## 3. How the Equipment Type Is Identified

Most rules depend on the equipment type. The type is found in this order:

1. **KKS tag first.** The equipment-unit code in the KKS tag gives the type (see the table below).
2. **Symbol and bubble letters next.** They give the details that KKS cannot give:
   - whether a valve has an actuator,
   - whether an instrument is a transmitter, gauge, switch, alarm or controller (from the bubble letters, e.g. PT, PI, PS, PA, PIC),
   - where a valve sits (on the main process line, an instrument branch, a drain, vent or bypass).
   If there is no readable KKS tag, the symbol alone gives the type.
3. **Review.** If the KKS code and the symbol point to different types, or the type is still unclear, the item is Review (rule S26 or S27).

KKS gives the **type only**. It never decides a valve's function (drain, vent, bypass, instrument isolation). Function comes from the drawing.

**Common KKS equipment-unit codes:**

| Code | Type |
|---|---|
| AA | Valve (any kind) |
| AC | Heat exchanger, cooler, condenser |
| AN | Compressor, fan |
| AP | Pump |
| AT | Filter, strainer, purification or separation equipment |
| BB | Vessel, tank |
| BN | Ejector, jet pump |
| BP | Flow restrictor (restriction orifice) |
| BS | Silencer |
| CF / CG / CL / CP / CQ / CT | Measurement (flow / position / level / pressure / quality-analysis / temperature). The bubble letters decide whether it is a measuring device, a switch, an alarm or a controller. |
| GA | Junction box, terminal box |

---

## 4. Selection Rules

### 4.1 Not equipment, logic and installation

| ID | Item | Status | Notes |
|---|---|---|---|
| **S01** | Drawing information: title block, notes, legend and legend examples, tables, system headings, line numbers, off-page connectors, continuation arrows and diamonds, package or supplier boundary outlines | **Exclude** | Not equipment. Its text can still be read as context for nearby items. An equipment caption that names a real item (e.g. a tank or heat-exchanger caption) belongs to that item and is not drawing information. |
| **S02** | Control-system logic: DCS/PLC functions, logic blocks, interconnecting-logic symbols, signal lines, voting labels such as "2 out of 3" | **Exclude** | A physical device controlled by the logic is judged separately by its own rule. |
| **S03** | Equipment the drawing states is **not installed, optional, spare, future or removed** | **Exclude** | Applies only when the drawing text says so for that item. "Standby" (an installed duty/standby unit) is not "spare" and does not trigger this rule. |

### 4.2 Major equipment

| ID | Item | Status | Notes |
|---|---|---|---|
| **S04** | Major equipment: pumps (including vacuum, emergency, startup and standby pumps), tanks, expansion tanks, vessels, separators, flash vessels, accumulators, heaters, heat exchangers, coolers, condensers, filters, strainers, purifiers, compressors, fans, ejectors | **Include** | Each unit is a separate item (P07). |
| **S05** | Parts of a parent item: motors and drivers of pumps, fans and compressors; actuators of valves; heaters built into a tank | **Exclude** as a separate item | They are part of their parent. The parent item carries the status. |

### 4.3 Instruments

| ID | Item | Status | Notes |
|---|---|---|---|
| **S06** | Physical measuring devices: transmitters (PT, PDT, LT, TT, FT, …), local indicators and gauges (PI, TI, LI, FI, …), primary elements (FE, TE, …), analyzers (QE, QIT, …) | **Include** | Each redundant device (A/B/C) and each primary element is a separate item. A flow-measuring element (FE) is Include; a restriction orifice is not a measuring device (S23). |
| **S07** | Sight glasses and visual flow indicators | **Include** | |
| **S08** | Physical field switches: pressure (PS, PDS), level (LS), temperature (TS), flow (FS), position and limit (ZS, ZSO, ZSC) | **Include** | Also applies to a switch whose label carries an alarm letter (e.g. PSA, LSA, TSA) when it is a physical switch in the field. |
| **S09** | Non-physical functions: alarm-only labels (e.g. PA), controllers (PIC, FIC, …), HOS, GS, push buttons, software-only switches and other DCS functions | **Exclude** | These are control-system functions, not field devices. |
| **S10** | A switch where it is unclear whether it is a physical field device or a control-system function | **Review** | |
| **S11** | One tag drawn several times with different bubbles (e.g. DPIT and PA both tagged `10MAJ31CP001`) | One item | Same tag = one physical device. Its status is decided once, from the physical device (here the DPIT, S06 → Include). The other bubbles are linked appearances of that device, not separate items. |

### 4.4 Valves

Valve rules are applied **in the order of the decision sequence in Section 5** (step 5). The function rules (S12–S17) come before the actuated rule (S20). So a drain, vent, bypass or instrument-isolation valve with an actuator is still Exclude.

| ID | Item | Status | Notes |
|---|---|---|---|
| **S12** | Instrument isolation, root, bleed, equalizing and manifold valves: valves that serve only an instrument | **Exclude** | Applies to manual and actuated valves. |
| **S13** | A valve where it is unclear whether it serves only an instrument | **Review** | |
| **S14** | Drain and vent valves | **Exclude** | Default for every drain or vent valve, manual or actuated, unless S15 applies. |
| **S15** | Drain or vent valve with a clearly shown operating role | **Include** | Only when the drawing clearly shows it is used in normal operation (see "clearly shown" below). |
| **S16** | Bypass, recirculation and minimum-flow valves | **Exclude** | Default for every bypass, recirculation or minimum-flow valve, manual or actuated, unless S17 applies. |
| **S17** | Bypass, recirculation or minimum-flow valve that is clearly part of normal operation | **Include** | Only when clearly shown (see below). |
| **S18** | Check valves (non-return valves) | **Exclude** | |
| **S19** | Relief valves, safety valves and spring-loaded pressure devices | **Include** | Applies wherever the device sits, including on a drain or vent line. |
| **S20** | Actuated valves: motorized, pneumatic, hydraulic, solenoid; including the hydraulic valves of a trip unit | **Include** | Only when none of S12–S17 applies. The trip unit's voting label and outline are logic or drawing information (S02, S01). |
| **S21** | Manual valve on the main process path | **Include** | Isolating, routing or operating valves on the main process line. |
| **S22** | Manual valve whose function cannot be seen from the drawing | **Review** | |

**"Clearly shown" (S15, S17)** means the drawing itself shows the operating role, for example:
- text on the drawing names a normal operating use (e.g. "warm-up", "condensate drain to drain tank", "minimum flow"), or
- the line connections show the valve is in a path used in normal operation (e.g. a drain train leading to a drain tank and pumps, or a pump minimum-flow line).

These are **not** enough by themselves: an actuator, valve size, the tag number, or a mark on an old annotated drawing.

### 4.5 Small items and boxes

| ID | Item | Status | Notes |
|---|---|---|---|
| **S23** | Small items and fittings: reducers, flanges, blinds, spectacle blinds, steam traps, restriction orifices, sample points, silencers, expansion joints and other pipe fittings | **Exclude** | |
| **S24** | Terminal boxes, junction boxes and other electrical boxes | **Exclude** | |

### 4.6 Tags and fallback

| ID | Item | Status | Notes |
|---|---|---|---|
| **S25** | An item that would be **Include** but has no readable KKS tag | **Review** | The user checks or adds the tag. Items that would be Exclude stay Exclude without a tag. |
| **S26** | The KKS code and the symbol point to different types | **Review** | |
| **S27** | Unknown type, or no rule applies | **Review** | |

---

## 5. Decision Sequence

Apply steps 1–9 in this order and stop at the first step that gives a status. Then apply step 10 to every Include result. Step 11 applies only if steps 1–9 gave no status.

1. **Drawing information?** → Exclude (S01).
2. **Control-system logic or signal?** → Exclude (S02).
3. **Drawing says not installed, optional, spare, future or removed?** → Exclude (S03).
4. **Identify the type** (Section 3). KKS and symbol disagree → Review (S26). Type unknown → Review (S27).
5. **Valve?** Check these in order:
   1. Relief, safety or spring-loaded device → Include (S19).
   2. Check valve → Exclude (S18).
   3. Serves only an instrument → Exclude (S12). Unclear whether it serves only an instrument → Review (S13).
   4. Drain or vent valve → Include if an operating role is clearly shown (S15); otherwise Exclude (S14).
   5. Bypass, recirculation or minimum-flow valve → Include if clearly part of normal operation (S17); otherwise Exclude (S16).
   6. Actuated → Include (S20).
   7. Manual, on the main process path → Include (S21).
   8. Otherwise → Review (S22).
6. **Instrument?**
   1. Several bubbles share one tag → treat them as one item (S11). Decide its status from the physical device among the bubbles (a measuring device or a field switch), using the steps below. The other bubbles are linked appearances. The order in which the bubbles are found does not matter.
   2. Measuring device → Include (S06). Sight glass or flow indicator → Include (S07).
   3. Switch: physical field switch → Include (S08); non-physical → Exclude (S09); unclear → Review (S10).
   4. Alarm-only, controller, HOS, GS, push button or other DCS function → Exclude (S09).
7. **Part of a parent** (motor, driver, actuator, built-in heater)? → Exclude as a separate item (S05).
8. **Major equipment?** → Include (S04).
9. **Small item, fitting or electrical box?** → Exclude (S23, S24).
10. **Missing tag check.** If the result so far is Include and the item has no readable KKS tag → Review (S25).
11. **Nothing applied** → Review (S27).

---

## 6. Marking Rules

These rules apply only to the exported, annotated P&ID.

| ID | Rule |
|---|---|
| **K01** | Only items whose final, user-confirmed status is Include are marked. Exclude items are never marked. Review cannot appear in the exported drawing, because every Review item is resolved before approval. |
| **K02** | All marks use one single colour. |
| **K03** | The mark goes around the item's **tag block only**, without covering any of the tag text. |
| **K04** | If an Include item has no tag block on the drawing, the mark goes around the equipment symbol instead. |
| **K05** | Colour has no meaning. Colours used on old annotated drawings (e.g. green and blue) are ignored. |
| **K06** | A device drawn with several bubbles under one tag (S11) is marked once, on the tag block of the physical device (e.g. the DPIT, not the PA bubble). |

---

## 7. Worked Examples (Regression Cases)

Each case shows the status the rules give. The tags come from the department's GT and ST drawings and are examples only.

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
| E33 | Pump with no readable KKS tag | Review | S25 |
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
| E46 | KKS code says pump (AP) but the symbol is a valve | Review | S26 |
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
| **KKS** | The power-plant identification system used for tags (e.g. `10MAJ31CP001`). |
| **Equipment-unit code** | The two letters in a KKS tag that give the equipment type (e.g. AA valve, AP pump, CP pressure measurement). |
| **Bubble letters** | The letters in an instrument bubble that give its function (e.g. PT transmitter, PI gauge, PS switch, PA alarm, PIC controller). |
| **Main process path** | The line that carries the system's main flow (e.g. pump suction and discharge lines, the main steam or oil line), as opposed to instrument, drain, vent or bypass branches. |
| **Instrument isolation valve** | A small valve (root, isolation, bleed, equalizing or manifold valve) that exists only to isolate or service an instrument. |
| **Operating drain / vent** | A drain or vent valve that is used in normal operation, not only for maintenance (S15). |
| **Primary element** | The part of a measurement that sits in the process (e.g. a flow orifice FE or a temperature element TE). |
| **Restriction orifice** | A plate that limits flow. It does not measure anything (S23). |
| **Physical field switch** | A real switch installed in the plant that changes state at a set value or position (S08). |
| **Linked appearance** | Another bubble on the drawing with the same tag as a device that has already been counted (S11). |
| **Tag block** | The text box or bubble that holds an item's KKS tag on the drawing. |
