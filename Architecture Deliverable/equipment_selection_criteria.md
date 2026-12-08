## P&ID Equipment Selection Criteria for VR Scope

### Purpose

The purpose of these criteria is to determine which equipment shown on a P&ID should be selected for inclusion in the VR-related project scope.

The main principle is to include **physical equipment that is relevant to the main process, operation, monitoring, control, or protection**, while excluding secondary items that mainly support maintenance, isolation, draining, or control-system logic.

This reduces unnecessary equipment markings on the P&ID and prevents the VR scope from becoming overcrowded.

---

## 1. General Selection Principle

An item should generally be **included** when:

- It physically exists in the plant.
- It has a meaningful role in the main process.
- Operators or engineers may need to identify or interact with it in the field.
- It is used for process monitoring, control, operation, or an important process function.

An item should generally be **excluded** when:

- It only supports another piece of equipment.
- It is mainly used for maintenance or isolation.
- It is used only for occasional draining, venting, bypassing, or similar secondary purposes.
- It represents control-system logic rather than physical field equipment.
- Including it would add unnecessary detail without meaningful value to the VR user.

---

## 2. Main Process Equipment — INCLUDE

Major physical process equipment should normally be included.

Examples include:

- Pumps
- Tanks
- Expansion tanks
- Heaters
- Other major process vessels or physical equipment
- Other primary equipment that forms part of the normal process flow

For example, a physical pump shown on the P&ID should be included because it exists in the field and performs a direct process function.

---

## 3. Instruments and Sensors — INCLUDE

Physical instrumentation should generally be included.

Examples include:

- Pressure transmitters
- Level transmitters
- Temperature transmitters
- Flow transmitters
- Indicators
- Other field instruments or sensors

Even if an instrument appears to have a relatively minor monitoring role, it may still be included because it is a physical field device associated with the process.

### Important distinction

The **instrument itself is included**, but small supporting valves associated only with that instrument are normally excluded.

Example:

**Pressure Transmitter → INCLUDE**

**Isolation valves installed around the Pressure Transmitter → EXCLUDE**

The isolation valves exist mainly so maintenance personnel can isolate the transmitter when servicing or replacing it. They are therefore considered supporting equipment rather than primary equipment for the VR scope.

---

## 4. Instrument Isolation Valves — EXCLUDE

Valves whose main purpose is to isolate an instrument or sensor should normally not be selected.

Examples include isolation valves around:

- Pressure transmitters
- Level transmitters
- Flow instruments
- Other sensors or instruments

These valves are considered secondary/supporting items because their main purpose is maintenance of the instrument rather than operation of the main process.

---

## 5. Main Process Valves — INCLUDE

Valves that directly affect the main process should normally be included.

Examples may include:

- Main process isolation valves
- Important flow-path valves
- Motorized valves
- Actuated valves
- Valves used as part of normal plant operation
- Valves that significantly change or control the process flow

A **motorized or actuated valve** should generally be included because it is a physical field device and normally has an operational role in the process.

---

## 6. Manual Valves — DECIDE BASED ON FUNCTION

A valve should **not** be included or excluded simply because it is manual.

The important criterion is the **function of the valve**.

A manual valve may be included if it:

- Is part of the main process flow.
- Has an important operational function.
- Is regularly required by operators.

A manual valve may be excluded if it:

- Is only an instrument isolation valve.
- Is used mainly for maintenance.
- Is part of a minor drain, vent, or bypass arrangement.
- Has little or no role during normal process operation.

Therefore:

**Manual vs. motorized is not the primary selection criterion. Process importance and function are.**

---

## 7. Drain and Similar Service Valves — GENERALLY EXCLUDE

Drain valves should generally be excluded when their main purpose is simply to empty or depressurize a line during maintenance or occasional operations.

Although drains technically interact with the process, they are usually not part of:

- Normal process control
- Normal process monitoring
- Normal process protection
- Primary operating activities

Therefore, most simple drain arrangements are considered secondary equipment.

However, if a drain performs an important operational function in a particular system, it may need to be included.

---

## 8. Bypass / Rarely Used / Maintenance Valves — GENERALLY EXCLUDE

Valves used mainly for:

- Maintenance bypass
- Equipment servicing
- Emergency or exceptional situations
- Temporary routing
- Rarely used process arrangements

should generally be excluded when they do not have an important role in normal process operation.

The decision should be based on the actual process function rather than simply the symbol or valve type.

---

## 9. DCS / Logic / Control-System Elements — EXCLUDE

Items that represent software logic, control logic, or DCS-related signals are outside the equipment-selection scope.

Examples include:

- Logic blocks
- DCS functions
- PLC/control-system logic
- Logic boxes shown on the P&ID
- Electrical/control signal representations
- HOS or similar signal/logic references
- Non-physical control-system objects

These items are excluded because the project is intended to associate the VR environment with **physical field equipment**, not with internal DCS or control-system logic.

A physical device controlled by the DCS may still be included.

For example:

**Motorized valve → INCLUDE**

**Control logic / signal controlling the motorized valve → EXCLUDE**

---

## 10. Physical Equipment vs. Logic

A useful general rule is:

> **If the item physically exists in the plant and has a meaningful process or operational role, it is a candidate for inclusion. If it exists only as control logic, software, or a signal representation, it should be excluded.**

---

## 11. Secondary Supporting Components — GENERALLY EXCLUDE

Small components whose only purpose is to support another included item should normally not be individually selected.

Examples include:

- Instrument isolation valves
- Minor drain valves
- Minor vent valves
- Maintenance bypass valves
- Small auxiliary fittings
- Other components with little relevance to normal process operation

The objective is to avoid marking every small P&ID component and instead focus on equipment that provides meaningful value when represented in VR.

---

## 12. Equipment Requiring Case-by-Case Review

Not every symbol can be classified using a universal rule.

Some equipment may depend on:

- The specific process system
- The role of the equipment
- How frequently operators use it
- Whether it has operational importance
- Company practices
- The intended VR use case

Examples may include certain:

- Relief valves
- Bypass arrangements
- Special drains
- Auxiliary equipment
- Emergency-use equipment

These items should not automatically be included or excluded solely based on equipment type. Their actual process role should be considered.

---

## 13. Practical Decision Sequence

For every detected P&ID item, the following decision process can be used:

**Step 1 — Is it a physical field item?**

- No → **Exclude**
- Yes → Continue

**Step 2 — Is it a major process equipment item?**

Examples: pump, tank, heater.

- Yes → **Include**
- No → Continue

**Step 3 — Is it a physical instrument or sensor?**

- Yes → **Include**
- No → Continue

**Step 4 — Is it a valve?**

Determine its function:

- Main process / operational / actuated valve → **Include**
- Instrument isolation valve → **Exclude**
- Drain / vent / maintenance / minor bypass valve → **Generally Exclude**
- Function unclear or system-specific → **Review**

**Step 5 — Is it DCS, PLC, logic, or a signal-only item?**

- Yes → **Exclude**

**Step 6 — Is its importance unclear?**

- Yes → **Review by a Domain Expert**

---

## Summary Rule

The equipment-selection policy can be summarized as:

> **Include physical equipment that is meaningful to the main process, operation, monitoring, or control. Exclude supporting maintenance components, minor drain/bypass arrangements, instrument isolation valves, and non-physical DCS or logic elements. When the importance of an item depends on the specific process context, send it for engineering review rather than applying a universal rule.**