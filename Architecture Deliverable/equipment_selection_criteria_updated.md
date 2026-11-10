# Updated Equipment-Selection Criteria for GT and ST P&IDs

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System  
**Document status:** Consolidated implementation-oriented draft requiring company engineering validation  
**Analysis date:** 26 October 2026  
**Successfully compared:** 3 GT drawing-sheet pairs and 10 ST drawing pairs; 26 source PDF versions  
**Policy ownership:** The responsible company engineers retain authority over equipment scope and final labels.

## 1. Purpose, Scope, and Policy Status

This document consolidates equipment-selection criteria for connecting meaningful physical plant equipment on P&IDs to the project's VR equipment scope. It preserves the original policy's emphasis on process operation, monitoring, control and protection, while limiting secondary maintenance detail and nonphysical control-system objects. It covers gas turbine (GT) and steam turbine (ST) examples actually inspected in this review.

This is a proposed revision, not formally approved company policy, an operating procedure, a plant safety assessment, or an instruction to change plant equipment. Written baseline requirements, observed annotations, engineering interpretations and new proposals have different authority and are identified separately. No equipment class becomes an approved company requirement merely because this document proposes a deterministic implementation.

The three initial statuses are:

| Initial status | Meaning |
| --- | --- |
| **Include** | Available evidence satisfies an applicable equipment-selection criterion. It remains a system suggestion until verified by the responsible reviewer. |
| **Exclude** | Available evidence establishes an applicable omission criterion. It is not inferred merely from the absence of a circle. |
| **Review** | Physical identity, installation, process role, rule applicability, or conflicting evidence prevents a supported decision. No Include or Exclude label is implied. |

The project proposal requires human-editable initial statuses, separate final user-confirmed statuses and verified output markings. It also treats OCR/KKS extraction as optional for the minimum prototype. Consequently, selection, identity resolution, and marking readiness must be recorded separately; a missing OCR tag alone does not negate an otherwise clear pump's scope relevance.

**Evidence limits:** These samples establish local examples, not archive-wide selection accuracy. Two GT samples are different sheets of the same six-sheet fuel-oil document. They are distinct P&ID sheets with distinct BL4/BL5 identifiers, but are not independent GT subsystem replications. ST was deliberately selected for complexity and diversity and is not statistically representative. No approved annotation-color legend, annotation-completeness declaration, company KKS dictionary, instrument index, equipment register or operating-procedure set was supplied or located in the reviewed sources.

## 2. Source Documents and Analysis Method

### 2.1 Sources and provenance

| Ref. | Source and location | Use and authority |
| --- | --- | --- |
| A | [equipment_selection - Original Criteria (Markdown Copy)](https://docs.google.com/document/d/1wHA52EnLvvAPi0WVCkrXYJJcJfRW6l59nPdyeuSASUQ/edit) | Fully read; original policy baseline, numbered sections 1-13 and Summary Rule. |
| A-local | `C:/Users/dxbki/Documents/GitHub/Software-Engineering-Project/equipment_selection.md` | Direct project source fully read. Its content equals A after whitespace normalization. The repository file was not edited. |
| B | [GT SLDs Selection Criteria .md](https://drive.google.com/file/d/1u_sQ765HgleoT_GUtmWJaXjb8rLgfzPI/view) | Fully read, including sections 1-8 and Appendices A-B. Candidate Copilot refinements; its self-described evidence strengths were not adopted as independent validation. The drawings are P&IDs despite the filename. |
| C | [GT.zip](https://drive.google.com/file/d/13myrxm2yjfMjM1u_Yc8kBAZPz3submhI/view) | Original and annotated GT PDFs; archive paths are given below. |
| D | [ST.zip](https://drive.google.com/file/d/1AtjhbucFEEUJmaHRP2_y87mQl1d9fmyh/view) | Original and annotated ST PDFs; archive paths are given below. |
| P | `C:/Users/dxbki/Documents/GitHub/Software-Engineering-Project/project_proposal.md` | Relevant project context reviewed, especially objectives, status/annotation workflow, deterministic rules, confidentiality and scope. Supports human oversight and separates optional tag extraction from scope classification. |

All source and intermediate data stayed in this authorized local working environment and the user's connected Drive. No drawings were published, committed to a repository or submitted to another analysis service. No source file was overwritten. Native PDF text extraction and PDF annotation metadata assisted navigation and counting; many originals contain no extractable text. Actual rendered pages, enlarged original/annotated comparisons and title blocks provided the substantive drawing evidence. No external engineering standard was substituted for the project's baseline.

### 2.2 Archive inventory and pairing

**GT:** 89 PDFs: 44 in `GT/` and 45 in `GT Annontated/`; 103 PDF pages in total. Most filenames match exactly across these two folders. The three `05681-HYDRULIC OIL FOR FUEL OIL-Page1-3`, `Page2-3` and `Page3-3` original files correspond to pages 1, 2 and 3 of the combined annotated `M11-GT-CNE-001-2006-B-09-M-R-05681-HYDRULIC OIL FOR FUEL OIL.pdf`. The following three annotated-only files have no corresponding original in this archive and were not sampling candidates:

- `M11-GT-CNE-001-2006-B-32-M-R-05735-GEN FORCED COOLING SYSTEM-PAGE1-3.pdf`
- `M11-GT-CNE-001-2006-B-32-M-R-05736 GEN FORCED COOLING SYSTEM-PAGE2-3.pdf`
- `M11-GT-CNE-001-2006-B-32-M-R-05737-GEN FORCED COOLING SYSTEM-PAGE3-3.pdf`

The structural inventory yielded 44 original/annotated candidate identifiers after the split-page mapping. Four lacked visible added PDF annotation rendering at the mapped sheet and were screened out before the finalized random sample: hydraulic-oil `05681` pages 2/3 and 3/3, `05825-AIR INTAKE SYSTEM-PAGE1-2`, and `05826-AIR INTAKE-EVAPORATIVE COOLER`. The final eligible list contains **40 identifiers**. This is a file/sheet identifier inventory; a multi-page file remains a file-level candidate, while originals supplied as separate sheets retain their sheet identifiers. All selected GT files happen to contain one PDF page each.

**ST:** 50 PDFs, 25 exact-filename pairs in `ST/` and `ST Annontated/`, all one PDF page. Sixteen annotated files contain added annotation objects and visible markings in the overview survey; nine do not. An unmarked nominally annotated file was not treated as an all-Exclude example. All 25 pairs were inventoried and surveyed for sample selection; only the selected ten received the detailed paired analysis reported as completed here.

### 2.3 Reproducible GT selection

The final eligible identifiers were sorted lexicographically using Python string order. The sample was drawn with Python's `random.Random(20261026).sample(eligible, 3)`, without manual preference, diversity adjustment or replacement after final eligibility screening. Selected one-based positions in the sorted list were **8, 15 and 9**, in sample order:

1. **G1:** `M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE4-6`
2. **G2:** `M11-GT-CNE-001-2006-B-21-M-R-05673-DRAINAGE SYSTEM`
3. **G3:** `M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE5-6`

The sorted eligible list is included in Section 11 so the random selection can be repeated without access to local intermediate files. No selected pair was corrupt, unreadable or mismatched. G1 and G3 are separate drawing sheets, not two versions of one sheet; their shared parent document is explicitly accounted for when assessing evidence strength.

### 2.4 ST complexity ranking and diversity selection

The annotated overview of every ST candidate was visually surveyed. Three ordinal axes were used: **D** = actual marking density and distribution across functional regions; **F** = flow-path, equipment, control and protection complexity; **E** = ambiguity/exception-learning value. Each axis ranges from 0 (absent) to 3 (high). These are review-selection scores, not classification confidence thresholds. Annotation-object counts are corroborating measurements, not equipment counts: one rectangle can cover an assembly and one item can have several function labels.

The portfolio selection favored high D/F/E scores while requiring ten different document identifiers and several subsystems. It deliberately retains some lower-count drawings with unusual contexts. Thus it is a documented diversity-constrained selection, not a claim that the ten largest annotation counts are universally the most complex drawings.

| ST candidate suffix or short identifier | Added annotation objects | D/F/E | Selection or reason not selected |
| --- | ---: | --- | --- |
| `40602-H-AB-Model ST Condenser and Auxiliary Seawater Supply System` | 28 | 2/3/2 | Repetitive seawater arrangements; less additional exception value than selected condensate/vacuum examples. |
| `07538 Steam & Drain System-Page1-5` | 53 | 3/3/3 | Strong alternative; page 2 chosen to avoid duplicate parent document and emphasize mixed instrumentation/drain exceptions. |
| `07538 ...-Page2-5` | 67 | 3/3/3 | **S1**: dense steam admission, turbine monitoring and operational drain trains. |
| `07538 ...-Page3-5` | 12 | 1/2/2 | Sparser repeated drain arrangements; covered more richly by S1. |
| `07538 ...-Page4-5` | 13 | 1/2/2 | Same parent system and lower spread of marked items. |
| `07538 ...-Page5-5` | 0 | 0/2/1 | No visible added selection markings in overview. |
| `07539 Lube Oil System` | 89 | 3/3/3 | **S2**: highest object count; bearings, oil pumps, emergency supply, jacking, coolers, filters, heaters and tank. |
| `07540 Governing and Control Oil System-Page1-2` | 64 | 3/3/3 | **S3**: hydraulic protection, 2-out-of-3 trip unit, filters and accumulator. |
| `07540 ...-Page2-2` | 0 | 0/3/1 | Complex drawing but no added selection markings in overview. |
| `07541 Lube Oil Purification Unit` | 42 | 2/3/3 | **S4**: purification package internals, cooling, drain tank/pump and mixed auxiliary valves. |
| `07542 Turbine Supervisory TSI` | 0 | 0/2/1 | No marked learning comparison. No inferred sensor exclusion. |
| `10175-MAIN STEAM & BYPASS SYSTEM` | 0 | 0/3/2 | Important subject, but no added markings; cannot validate bypass selection from it. |
| `10281 Clean Drain Flash Vessel` | 6 | 1/2/2 | Many branches but sparse marked examples; S5 offers broader drain-system comparison. |
| `10282 Clean Drain Tank and Pumps` | 26 | 2/3/3 | **S5**: operating drain collection/recovery, redundant pumps, field/logic distinction. |
| `10311 Condnenser and Cooling Water Line with CTCS` | 0 | 0/3/1 | No added markings in overview. Source spelling retained. |
| `10314 CIRCULATING WATER SYSTEM` | 0 | 0/2/1 | No marked comparison. |
| `10251 Condenser and CEP` | 74 | 3/3/3 | **S6**: three pump trains, hotwell sensors, normal/emergency makeup and spray paths. |
| `10252 Air Extraction System` | 58 | 3/3/3 | **S7**: ejectors, recirculation/rejection, redundant measurements and different valve outcomes. |
| `10253 Condensate System - Valve Sea` | 0 | 0/2/1 | No added markings in overview; filename retained exactly. |
| `10265 CONDENSATE SYSTEM` | 8 | 1/2/2 | Lower density and incremental learning value. |
| `18201 Online Tube Cleaning System CTCS` | 0 | 0/3/2 | Complex package but no marked learning comparison. |
| `18301 Condenser Vacuum Pump` | 51 | 3/3/3 | **S8**: two startup/recirculation trains, instrument boxes, repeated tag functions and marked terminal boxes. |
| `18351 Waterbox` | 0 | 0/3/1 | No added markings in overview. |
| `18401 Steam Jet Air Ejector` | 18 | 2/3/3 | **S9**: local symbol legend, maintenance/protection notes, vent measurement and train asymmetry. |
| `10146 Clean and Dirty Oil System` | 21 | 2/3/3 | **S10**: transfer/storage, mobile drain pump, marked tanks and unmarked heaters. |

Selected ST files contain **510 PDF annotation objects**, not 510 verified equipment selections. Exactly ten ST pairs were analyzed in depth; no claim of detailed analysis is made for the remaining fifteen.

### 2.5 Pair verification and viewing method

Each selected pair was opened and reviewed as a complete page, followed by enlarged original/annotated views of crowded equipment, instrument and valve regions and the title block. The GT stage was completed before ST interpretation. Rendered PDFs, not extracted text alone, were used to read markings. The annotation objects are principally green/blue ellipses; ST also has rectangles and broad grouped outlines. Their placement supports an observation of a marked target. The supplied task identifies the annotated versions as equipment-selection outputs. **No observed legend establishes green versus blue as different engineering outcomes.** The safe recorded annotation status is therefore `Marked(color observed)` or `Unmarked`, with color semantics unresolved. No color is mapped to Include, Exclude or Review.

GT underlying page renders with annotations disabled were identical within each selected pair at the comparison resolution, as were page dimensions and extracted text. All are single-page pairs. Title identifiers, revisions, layout and inspected tags matched. ST originals were generally 1191.02 x 842.09 PDF points; several annotated PDFs use 842 x 1191 media boxes and different rotation metadata, or approximately 1191 x 842 displayed pages. Renderings were normalized for display only; source PDFs were not changed. S2/S3 annotated views required a +90-degree display adjustment, S5/S6/S7 +270 degrees, and the other selected ST views no additional adjustment. Repackaging/resampling and, for S4, a different PDF text representation prevent a byte-identical claim. Matching drawing numbers, revisions, sheet counts, layouts and inspected equipment arrangements support their use as pairs; no substantive engineering revision difference was detected in the reviewed regions.

| Ref. | Printed drawing identity and title | Visible revision; sheet | PDF pages O/A | Verification |
| --- | --- | --- | --- | --- |
| G1 | `CNE/001/2006-B-09-M-R-05685`; manufacturer `800617-MBN9A-001-A01 BL4`; Fuel Oil (4/6) | A; 4/6 | 1/1 | Same base render and layout, matching instrument/changeover arrangements. |
| G2 | `CNE/001/2006-B-21-M-R-05673`; manufacturer `800617-MBP9B-001-A01`; Draining Fuel Gas System | Contractor title-block rev. 0; manufacturer index 00; 1/1 | 1/1 | Same base render, tank, branches and tags. |
| G3 | `CNE/001/2006-B-09-M-R-05685`; manufacturer `800617-MBN9A-001-A01 BL5`; Fuel Oil (5/6) | A; 5/6 | 1/1 | Same base render, burner arrangement and gauge branches. |
| S1 | `CNE/001/2006-C-15-M-R-07538`; Steam and Drain System Turbine; `GMD1 686 467` | 2; 2/5 | 1/1 | Matching steam admission, instrumentation, drain trains and title. |
| S2 | `CNE/001/2006-C-15-M-R-07539`; Lube Oil System; `GMD3 681 453` | 1; 1/1 | 1/1 | Matched after orientation normalization. |
| S3 | `CNE/001/2006-C-15-M-R-07540`; Governing and Control Oil System; `GMD3 681 451` | 2; 1/2 | 1/1 | Matched after orientation normalization, including all three trip channels. |
| S4 | `CNE/001/2006-C-15-M-R-07541`; Lube Oil Purification Unit; `GMD3 681 455` | 2; 1/1 | 1/1 | Same equipment layout and revision; reproduction/text-layer differences noted. |
| S5 | `CNE/001/2006-D-00-M-R-10282`; Clean Drain Collecting System (2/2), Drain Condensate Tank with Pumps | 0; 1/1 | 1/1 | Matched after orientation normalization. |
| S6 | `CNE/001/2006-D-16-M-R-10251`; Condensate System (1/2), Condenser and CEP | 0; 1/1 | 1/1 | Matched after orientation normalization; pale source linework enlarged. |
| S7 | `CNE/001/2006-D-16-M-R-10252`; Condensate System (2/2), Air Extraction System | 0; 1/1 | 1/1 | Matched after orientation normalization; pale source linework enlarged. |
| S8 | `CNE/001/2006-D-17-M-R-18301`; Condenser Vacuum Pump | 0; 1/1 | 1/1 | Matching trains, instrument boxes, legend and tags. |
| S9 | `CNE/001/2006-D-17-M-R-18401`; Steam Jet Air Ejector | 0; 1/1 | 1/1 | Matching equipment, notes, legend and revision. |
| S10 | `CNE/001/2006-E-09-M-R-10146`; Clean and Dirty Oil System | 0; 1/1 | 1/1 | Matching storage, transfer pumps, heater and drain arrangements. |

The supplier revision letters on some ST lower title blocks coexist with the contractor revision number. They must not be collapsed into a single interchangeable revision field. All evidence page references below mean **PDF page 1**; engineering sheet numbers such as 2/5 or 4/6 are separate metadata.

### 2.6 Evidence vocabulary

- **Written baseline:** A's explicit criteria; retained even where a sample is unmarked.
- **Direct observation:** A visible mark, absence of a mark, printed note, symbol or connection. This does not establish an engineer's motive.
- **Contextual interpretation:** A role inferred from shown connections and text, with uncertainty stated.
- **Proposal:** New or modified wording requiring domain validation.
- **Repeated support:** Supporting observations in different drawing pairs; repeated devices on one sheet are one drawing's support, not several independent examples. G1/G3 share one parent document.
- **Local support:** One drawing, even if several trains repeat the pattern.
- **Unresolved:** Contradictory evidence, uncertain identity or unestablished semantics. No numeric confidence threshold is introduced.

## 3. Selection Principles

1. Select physical equipment meaningful to process operation, monitoring, control or protection. Physical existence is necessary but is not sufficient to include every fitting.
2. Establish function before using a valve-type decision. Manual, actuated, normally closed, auxiliary, emergency and drain are contextual attributes, not universal status labels.
3. Preserve the distinction between main process isolation and maintenance-only instrument isolation. The baseline permits the first and normally omits the second. GT instrument-support markings create a specific unresolved conflict, not permission to delete the distinction.
4. A selected device does not automatically bring every connected support component into scope. Equally, an auxiliary system can contain major pumps, tanks, heaters, filters, instruments and protection equipment.
5. Evaluate all distinct physical items in repeated trains and packages. Distinguish repeated equipment from repeated representations or functions of the same tagged device.
6. Recognized reference arrows, line identifiers, package boundaries, logic and drawing metadata are not independent equipment. A real tank's identification caption is different from a general system heading.
7. No mark means no observed selection mark. It does not mean a deliberate engineering Exclude label. Positive markings also require association and semantic checks before becoming training labels.
8. Preserve disagreements. A marked item apparently excluded by A is an unresolved policy/evidence conflict. A qualifying unmarked pump is an annotation-completeness question; absence of a mark alone does not overturn its baseline Include criterion.
9. Unknown or contradictory context leads to Review, with the missing evidence named. Review is resolved by an engineer, not by an arbitrary default or invented confidence score.
10. Keep initial scope status, final user-confirmed status, annotation observation, identity status and marking readiness separate.

## 4. Consolidated Equipment Selection Criteria

The master rules in Section 13 are the authoritative rule definitions for this draft. This section explains their application and preserves the complete baseline categories. All proposed expansions remain subject to Section 15.

### 4.1 Major physical equipment

Under **R02**, include clearly identified pumps, tanks, expansion tanks, heaters, major vessels and other primary physical process equipment. ST evidence explicitly extends the examples to oil tanks, condensate pumps, vacuum and recirculation pumps, heat exchangers/coolers, purification equipment and a hydraulic accumulator where identity and role are established. Do not invent missing equipment or infer the actual plant installation solely from a schematic package title.

Duty/standby, 2 x 100%, 3 x 50%, emergency and startup descriptions do not remove otherwise qualifying equipment. S2's emergency oil pump and S8's startup vacuum pumps are concrete evidence against use frequency as the sole exclusion test. They do not establish a universal Include rule for every emergency accessory. Pumps that condition another pump's oil, separate motors, and embedded heater elements can raise scope-granularity questions; **R11/R28** require Review where the independent VR item boundary is unresolved.

A visible major vessel can remain a baseline Include candidate despite being unmarked: S5's clean drain tank, S6's condenser/flash box and S8's separators are important annotation discrepancies. Their lack of marking must be recorded, not converted into a new tank/vessel exclusion. S10's unmarked tank heaters versus S2/S3's marked heater banks likewise require confirmation of installed configuration and separate-item granularity before changing heater policy.

### 4.2 Field instrumentation

Under **R03**, physical pressure, level, temperature and flow transmitters, indicators, sensors and other process field devices are normally Include. This remains valid for relatively minor process monitoring and for instruments on auxiliary or drain systems. Relevant examples include the drain tank's level/temperature devices, vacuum-system gauges and condensate flow measurements. Primary measuring elements and redundant A/B/C transmitters need separate identity checks; do not merge a real flow element into its transmitters merely because they share a measurement loop.

A bubble labelled with an alarm, controller, contact or status function is not automatically a distinct physical instrument. Apply **R01/R24/R29** to distinguish field hardware, controller/software functions and multiple labels for one device. An instrument's inclusion does not authorize automatic inclusion of all its root, bleed, equalizing or manifold valves.

### 4.3 Valves and functional equipment

Under **R04-R11**, select operational valves by actual process role and handle maintenance-only components according to the baseline. Small valves can be operationally significant, while a large symbol or an actuator alone does not establish an approved independent VR target. Detailed conditions appear in Section 5.

Under **R26**, a clearly identified operating filter/strainer in a functioning oil or process train is a candidate Include under the baseline's primary-equipment principle. S3's two filter units and S4's purification/cooling arrangements support explicit coverage. Do not convert every inline symbol, temporary screen or minor fitting into an included filter. Use the drawing's legend and local text, including installation limitations. G1's `AT` blocks alone do not establish a general KKS code definition.

### 4.4 Secondary items, references and nonphysical objects

Preserve A's general exclusions: instrument-maintenance isolation, minor drains and vents, maintenance bypasses, small auxiliary fittings, and nonphysical DCS/PLC/logic or signal representations (**R01/R06/R07/R09/R12**). The word "supporting" must mean the component's only role is minor maintenance/support; it must not remove an entire oil supply, cooling, air extraction or protection system.

Exclude reference-only continuation arrows/diamonds, line tags, drawing links, notes, tables, legends and title-block information as equipment records (**R16/R17**). Still retain their information as context for nearby candidates. A note or scope boundary may explain equipment, although it is not itself selected. Exact plant/drawing legends take precedence over guessed global symbol or KKS meanings.

### 4.5 Scope boundaries and installation

Evaluate applicable package internals and both sides of supplier/responsibility boundaries (**R15/R18**). A contractual boundary alone is not proof of a VR exclusion. If an explicit, approved project scope boundary or installed-equipment record is later provided, honor it and record its authority. Do not infer such authority from "BY STG," a package outline, optional status or line continuation alone.

Optional, spare, future, removed and not-installed descriptions require **R20/R31**. No sample establishes a universal label for all such cases. Confirm actual installation and unit applicability where it affects scope. The ST unit-prefix note for units 1/2/3 is metadata; do not manufacture unshown copies of equipment for other units.

## 5. Valve Selection Criteria

| Valve function | Selection condition and initial status | Evidence needed; exceptions |
| --- | --- | --- |
| Main process isolation, routing or operating valve | **Include**, R04, when its actual role directly controls an important operating path. | Follow the process connection; do not confuse main process isolation with an instrument root valve. G1 changeover paths and ST steam admission are relevant contexts. |
| Manual valve | Apply R04, R06, R07 or R09 by function; **Review** if the role is unclear. | Manual operation is neutral. Apparent regular use must come from operating evidence, not a handwheel symbol. |
| Motorized, pneumatic, hydraulic or solenoid valve | **Include**, R05, where an identified physical device has an established operating/control/protection role and no unresolved scope conflict. Otherwise **Review**. | Retains A's general inclusion while preventing actuator-only decisions. S3 trip valves and S6 makeup valves qualify contextually; S5/S7 differing markings show why symbols alone cannot reproduce annotations. |
| Instrument root/isolation/equalizing/bleed/manifold valve | Normally **Exclude**, R06, when solely for instrument maintenance. **Review** for the disputed GT instrument-support contexts or another substantiated policy conflict. | Establish the instrument-only connection and maintenance role. G1/G3 mark many such valves; ST S5-S9 commonly mark devices without separately marking their small isolation valves. Unmarked ST valves are not explicit ground truth exclusions. |
| Minor maintenance drain or vent | Normally **Exclude**, R07, where emptying/depressurizing for occasional servicing is the only established role. | A branch termination or "drain" word alone does not establish maintenance-only purpose. |
| Operating drain, condensate removal or drain-train valve | **Include**, R08, only when actual operational/control/protection function is established. If ambiguous, **Review**. | G2, S1 and S5 show selected equipment in drain systems. The condition concerns function, not universal inclusion of all drain valves. |
| Maintenance bypass/temporary routing | Normally **Exclude**, R09, if only a minor servicing arrangement with no important operating role. | Preserve A8's qualification. Unknown frequency alone is not exclusion evidence. |
| Operating bypass/minimum-flow/recirculation path | **Include**, R10, when a physical valve's essential operating function is established; otherwise **Review**. | S1 selected admission bypasses support the exception. S7's unmarked minimum-recirculation valve requires completeness/role confirmation; no blanket bypass policy is inferred. |
| Relief, spring-loaded pressure device or special protection valve | **Review**, R11, until identity, protective function and applicable VR granularity/scope are confirmed. Use the applicable operating/protection inclusion after resolution. | Preserves A12. G2 `MBP40 AA191` and S3 `MAX15 AA091` are marked spring-symbol devices, but their exact duty and company inclusion boundary are not established by their symbols alone. |
| Check/nonreturn valve | **Review**, R27, if the VR significance is unclear; Include through R04/R26 only when a qualifying independent process role is established, or Exclude under R12 if proven minor support only. | S4's marked inlet check-like `MAV91 AA012` contrasts with unmarked pump-train check symbols in S5/S6. Symbol legend and role are needed before generalizing. |
| Auxiliary-service valve | No service-only exclusion; apply the relevant function rule, R13. | Oil, air, cooling, purification and drainage contain both qualifying devices and small omitted support parts. |
| Emergency/startup valve or device | Do not exclude solely for infrequent use. Apply R05/R11 and confirm independent physical scope. | Emergency makeup in S6 and oil emergency supply in S2 demonstrate relevance; every emergency accessory does not automatically qualify. |
| Valve identified only by NO/NC or open/closed state | Apply functional rules; **Review** if that state is the only available evidence, R19. | G1 marks several NC valves; S9's legend defines open/closed symbol fill, not VR selection. |

**Critical distinction:** "Main process isolation" in A5 is not the same rule as "maintenance isolation" in A1/A4. Copilot B2's inclusion of "isolation" among relevant functions must be read with this distinction. Likewise, protective relevance is not restricted to continuously flowing equipment: emergency pumps and hydraulic tripping hardware can be important even though they act only under particular operating conditions.

## 6. Instruments, Sensors, and Control-Related Equipment

### 6.1 Physical versus functional representation

Physical field devices generally remain Include under R03. Confirm physicality from the plant legend, connection to a measurement element, local description or engineering index where necessary. TCS/TPS/DCS notation and alarm/controller letters describe system association or function; they do not alone establish the location or physical identity of a separate item.

Confirmed software/logic, signal-only connections, DCS/PLC functions and HOS-like signal references remain Exclude under R01. If an HOS, PIC, PA, GS, CG, ZSC/ZSO, PP or other label could represent field hardware or a functional representation, use R24 and Review. Do not apply a universal acronym blacklist. S1 marks `HOS MAC80AA101` while a nearby HOS is unmarked; it also marks PIC labels. This conflicts with a naive reading of the baseline's HOS example, but does not prove that software should be included. S7 marks field FIT/FE devices while FIC blocks remain unmarked. S8 marks both DPIT and PA function labels with the same base tag. These are reasons to establish semantics, not to redefine every controller as hardware.

### 6.2 Measuring elements and redundant instruments

S7 shows FE plus A/B/C FIT labels marked in the same measurement arrangement. S5/S6 show multiple level and pressure instruments. Evaluate separate physical transmitters/elements independently under R03/R14. Retain a relationship such as `measures`, `shares_primary_element` or `belongs_to_loop`; do not manufacture separate devices from every alarm function attached to a measurement.

S9's local legend explicitly depicts a pressure transmitter with five-valve manifold and a pressure gauge with block-and-bleed manifold. The instrument label can be marked without separately selecting each manifold valve. This supports precise device/valve association. GT G1/G3 provide conflicting instrument-support selection patterns requiring engineering resolution under R06/R23.

### 6.3 Contacts, switches, boxes and repeated tags

If a local push button or physical position/level switch is independently identified as field hardware, apply the baseline instrument principle. S2's local trip push-button labels and S6's marked level switch are relevant observed contexts. If its physical implementation is not established, Review under R24.

S8's `CG` and `ZSC/ZSO` labels repeat the same tag identifiers, and PA/DPIT also share a measurement identifier. These can be several representations of one device. Under R29, preserve every drawing occurrence but do not count each occurrence as distinct plant equipment until identity relationships are resolved.

S8 marks terminal box A-3 (`10MAJ31GA003`) and the corresponding B-3 box. Other nearby terminal boxes are unmarked. **R25 is a local proposal for Review**, not universal inclusion of terminal boxes or universal exclusion of all electrical hardware. A physical box is different from control logic, but its independent VR relevance still needs confirmation.

## 7. GT-Specific Criteria and Exceptions

The general principles apply to GT. The sampled drawings support three narrowly stated refinements:

- **Instrument-support dispute:** G1 and G3 mark manual valves in pressure/gauge arrangements, and G2 marks valves on instrument branches. This is unresolved against A4 and the instrument-support distinction in A3. Retain R06's baseline exclusion for proven maintenance-only functions but route these sampled contexts and materially equivalent disputed configurations to Review. Do not create an "all tagged GT valves Include" exception.
- **Drainage is a system context:** G2 marks a drainage vessel, its pressure/temperature/level devices and several outlet/vent/branch valves. Apply R02/R03/R08/R11 individually. This corroborates Copilot's auxiliary neutrality and A7's operational-drain exception without validating all drains.
- **Burner/manifold granularity:** G3 marks fuel-oil instruments and many branch valves while the burner graphics and `MBM12 AV...` labels remain unmarked. Confirm whether those burner references denote separate equipment records, package context or scope recorded on another drawing. Do not infer burner exclusion or invent additional burner tags. G1/G3 share one parent document, so their similar instrumentation pattern is limited GT evidence.

No independent conclusion is made here about GT air-intake, generator-cooling, wet-compression, ignition or NOx-package selection beyond retaining valid written criteria. They were inventory candidates or Copilot background, not members of the final detailed GT sample.

## 8. ST-Specific Criteria and Exceptions

These are applications or bounded proposals, not reasons to duplicate general rules for ST:

1. **Hydraulic protection is physical:** S3's printed "2 out of 3 tripping unit" contains individually marked hydraulic valve devices across three channels. R30 requires device-level assessment of physical protection hardware. A physical hydraulic voting arrangement is not excluded merely because its protective function resembles logic. The voting function as software or a drawing label is still not a separate field item. This is one independently reviewed drawing with repeated channels.
2. **Operating drains and recovery:** S1's marked drain-train devices and S5's selected drain pumps/instruments support R08. S4's marked drain tank and drain pump support the same principle in purification. Neither "drain" nor "auxiliary" removes those devices automatically. Small vent/drain/isolation valves around them still need separate evaluation.
3. **Emergency and startup duties:** S2's emergency oil supply, S6's emergency makeup and S8's startup vacuum pumps show that importance can arise outside steady-state operation. Apply R02/R05/R11; do not extend the observation to every infrequently used accessory.
4. **Field measurement chains:** S6/S7 support separate assessment of redundant field transmitters, indicators and primary elements. Different functional labels, software blocks and duplicated device representations require R24/R29.
5. **Filtration, purification, accumulator and cooling:** S3/S4/S8 support explicit coverage of operating filters, purification internals, accumulator and heat-exchanger equipment. Exact hydraulic regulator/relief functions and pump-driver granularity remain Review where ambiguous.
6. **Notes affect physical interpretation:** S9's notes distinguish a required maintenance isolation valve, a bypass connection constraint and a location where strainer installation is unavailable. These notes do not directly state VR scope. They are contextual inputs under R31, not generic selection instructions.
7. **Marking geometry differs:** S3 uses an outline around a trip assembly and a grouped heater bank; S8 marks pump graphics and heat-exchanger captions. Copilot's identification-block-only marking must therefore be a preferred output convention with exceptions, not a presumed universal source annotation grammar.
8. **Unmarked major equipment remains unresolved annotation evidence:** S5's tank, S6's condenser/flash box, S8's separators and S10's heaters demonstrate that an annotation set cannot be presumed exhaustive without confirmation. Maintain the baseline criteria and separately investigate these omissions.

The ST sample provides no validated universal rule for the unselected main-steam/bypass, circulating-water, waterbox, tube-cleaning or turbine-supervisory sheets. Their unmarked archived versions do not justify excluding their physical equipment.

## 9. Context-Dependent and Ambiguous Equipment

| Required context | Typical trigger | Required response when missing |
| --- | --- | --- |
| Nearby OCR/text | "Emergency," "startup," "drain," "purifier," "temporary screen," note callouts or installation qualifiers. | Review the affected function/installation question. Never guess an operating frequency or equipment type from an unreadable caption. |
| KKS/tag and identity association | Duplicate labels, split tags, suffix A/B/C, same code under PA/DPIT or CG/ZSC. | Preserve raw text and occurrences; Review identity if unresolved. Do not infer a global code dictionary from these samples. |
| Neighboring symbols | Instrument manifold versus operating branch; actuator attached to a valve versus a signal. | Review if association is ambiguous. A shared bounding box is insufficient. |
| Piping connectivity | Instrument-only root branch, admission bypass, recirculation, relief return, vent or operating drain. | Review role; a symbol-only classifier cannot safely decide it. |
| Broader process context | Startup protection, emergency oil supply, minimum flow, purification and hydraulic tripping. | Obtain system description or engineer judgment. No automatic rare-use exclusion. |
| Engineering metadata | Installed option, unit applicability, field versus control-room function, separate motor/box scope. | Review the affected decision; seek equipment/instrument index, plant configuration or scope owner. |
| Annotation semantics/completeness | Green/blue difference, broad rectangle, selected label repeated twice, important unmarked equipment. | Record observation separately. Do not turn an unknown convention into an equipment rule. |

**Type-only deterministic decisions are narrow:** a positively identified major physical pump/tank/heater can use R02; positively identified field transmitter can use R03; positively identified nonphysical logic/reference can use R01/R16/R17. Even these require reliable detection and identity/physicality evidence. Valves, relief devices, package accessories, optional equipment and ambiguous control labels generally require context. Automatic connectivity extraction is not a prerequisite for the prototype; if the needed context is unavailable, Review is a valid result.

## 10. Rule Precedence and Practical Decision Sequence

### 10.1 Required record

For each detected candidate retain: source archive/file and PDF page; printed drawing/sheet/revision; original coordinates plus any display transform; detected class; raw and normalized tag if available; identity association; physicality and installation evidence; process role and connections used; annotation observation/color/target geometry; applicable rule IDs and rule-set version; initial status and reason; unresolved questions; final reviewer status and rationale; and final marking readiness. Do not fabricate null tags. Store drawing occurrences separately from resolved plant equipment identities.

### 10.2 Evaluation sequence

1. **Establish the source and candidate.** Verify page identity and source quality. Do not treat legend samples, line names, repeated title text or a package caption as additional plant equipment. Failed reading/detection becomes a controlled error or Review, not Exclude.
2. **Apply known installation/scope facts.** Use explicit, applicable engineering metadata. Clearly absent/non-installed equipment is outside physical VR scope; contradictory optional/installation evidence goes to Review under R20/R31. A supplier boundary alone is not an explicit VR scope exclusion.
3. **Resolve physicality.** Confirmed logic/signal-only item -> Exclude (R01). Confirmed reference/drawing information -> Exclude (R16/R17). Ambiguous function/physicality -> Review (R22/R24). A physical valve controlled by DCS remains a physical valve candidate.
4. **Resolve identity sufficiently for the decision.** Link symbols, tags and occurrences. Repeated function labels do not create new assets (R29). If a missing tag does not affect a clear physical/functional classification, retain a local page/bounding-box ID and the supported scope result (R21); Review identity/marking separately. If the ambiguity affects what equipment is being classified, scope -> Review.
5. **Check substantiated conflicts before applying a broad rule.** A sample-marked instrument-support valve against A4, a contradictory installation note or incompatible authoritative function records -> Review (R23). Preserve both pieces of evidence. A merely unmarked item does not by itself trigger a policy veto or reverse a qualifying rule.
6. **Apply the most specific established functional condition.** Instrument-only maintenance isolation -> R06; minor maintenance drain/vent -> R07; maintenance bypass -> R09; independent operational drain/bypass -> R08/R10; operating/protection valve -> R04/R05/R30. Unresolved relief/check/accessory scope -> R11/R27/R28. Resolve specificity by function, not by software rule order or symbol size.
7. **Apply positive major-equipment and field-device rules.** R02/R03/R26 cover established physical process equipment, field devices and qualifying operating filters. An uncertain alarm/controller/box representation cannot bypass physicality checks merely because its OCR resembles an instrument code.
8. **Apply proven secondary-support exclusion.** R12 only when the sole minor support/maintenance function is established and no specific operating/protection rule applies. "Inside an auxiliary package" is not enough.
9. **Check repeated trains and package internals.** Apply R13-R15/R18/R19 as evaluation constraints. Independently evaluate each distinct physical item. Do not clone a selected label onto a neighboring similar valve without its context, or expand a shown unit to unshown units.
10. **Fallback.** If no applicable rule with required evidence remains, initial status -> Review (R22). Save the missing evidence and conflicting rule IDs. Do not substitute a numeric confidence threshold or majority vote across unrelated examples.
11. **Separate review and marking.** The engineer can change any initial status. Only final verified Include items are exported as selections. Apply M01-M05 to marking geometry, readable identity, duplicate handling and coordinates. A Review item is not silently marked as Include.

### 10.3 Conflict resolution

Use validated item-specific engineering facts before broad category assumptions. Explicit company scope decisions, when supplied and applicable to this revision/unit, must be recorded with their authority. The original criteria are the policy baseline; B and this draft are proposals until accepted. Observed annotation differences can challenge application of a rule but cannot silently amend it. Conflicting supported roles or unresolved written-policy/positive-marking conflicts lead to Review. Missing evidence is unknown, never false. Ordinary maintenance-only isolation remains Exclude; the GT disputes prevent overgeneralization of that rule to an unresolved marked context.

The conditional rules below can be implemented without an AI inventing engineering knowledge: a rule fires only when its required facts are explicitly available. Where topology, OCR or metadata is missing, return Review and identify the needed fact. Evaluation constraints such as repetition and boundary neutrality do not themselves assign Include; they cause the applicable terminal rule to be evaluated for each affected item.

## 11. GT Validation Findings

### 11.1 Exact source locator convention

For each GT filename below, the original is `GT.zip::GT/<filename>` and the annotated version is `GT.zip::GT Annontated/<filename>`. All observations use PDF page 1 in both versions. The exact same filename occurs in both directories. Evidence identifiers such as **G1.2** resolve to that filename, page and the stated equipment/location. Full printed drawing identifiers and revision checks are in Section 2.5.

| Ref. | Exact PDF filename | Annotation objects |
| --- | --- | ---: |
| G1 | `M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE4-6.pdf` | 60 |
| G2 | `M11-GT-CNE-001-2006-B-21-M-R-05673-DRAINAGE SYSTEM.pdf` | 14 |
| G3 | `M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE5-6.pdf` | 35 |

These counts describe PDF objects, not a validated selected-equipment census. The archived PDFs contain no approved selection-color legend. Marked means a colored outline is visibly associated with the stated target; it is not a formally approved training label.

### 11.2 G1: Fuel Oil System, sheet 4/6

The full page contains premix and diffusion paths with paired in-line components, changeover arrangements, differential-pressure monitoring and associated manual valves. Original and annotated layouts, manufacturer sheet BL4, revision A and contractor drawing number match.

| Evidence | Direct observation and identifiable location | Interpretation and rule consequence | Strength and validation |
| --- | --- | --- | --- |
| G1.1 | Both upper `MBN41` and lower `MBN31` groups have individually circled `AT001` and `AT002` blocks, several changeover/path valve identifiers and FI blocks. Boundaries and off-page references are not circled. | Supports B3.5/B3.6 repeated/package evaluation and B3.8 reference exclusion. The exact type of an AT/BP code must come from a legend; no global KKS decoding is established. R14-R16/R26. | Direct marked observations; local functional interpretation; type confirmation required. |
| G1.2 | Left-center upper pressure arrangements: `PDI MBN41 CP501` and `PDSA+ MBN41 CP101` are circled. So are the adjacent valve identifiers `AA343`, `AA373`, `AA405`, `AA406`, `AA341`, `AA371`, `AA403`, `AA404` and equalizing-looking `AA254`/`AA253` connections. Enlarged comparison shows these in the small instrument branch arrangements. | Positive marks challenge automatic application of A3/A4's supporting-valve exclusion. Instrument maintenance/isolation function is strongly suggested by topology, but exact reason for marking is unknown. R06/R23 -> Review for these disputed cases; do not silently remove A4. | Clear marks and topology; two pressure arrangements on one sheet, not two independent drawings. Engineer must resolve intended exception or annotation issue. |
| G1.3 | Upper FI bypass/measurement region includes circled normally-closed valve identifiers `MBN41 AA501`, `AA502` and `AA252`. Colors differ among other nearby selected identifiers. | Supports B3.11 operating-position neutrality, not an all-NC inclusion rule. Small size and location near a measurement do not alone resolve function. R19, with R04/R06/R22 as applicable. | Direct marked NC examples; operation/maintenance purpose needs confirmation. |
| G1.4 | `MBN41 AA251` and the corresponding lower `MBN31 AA251` are circled at changeover arrangements on the main depicted paths; related path valves are also marked. | Consistent with operationally important manual/path-valve inclusion in A5/A6 and B3.4, conditional on actual operating function. R04. | Marked physical arrangement is clear; actual operating sequence/frequency not provided. |
| G1.5 | Green and blue ellipses generally target identifier blocks rather than whole piping arrangements. Title block, notes and continuation triangles remain unmarked. | Supports B3.1-B3.3 and B3.8-B3.9 as local marking/identification patterns. No color-outcome mapping can be inferred. M01/M03, R16/R17. | Repeated local geometric support, not an approved marking standard. |

**Proposed change:** Retain operational manual valves, repeated-item checks and full-identity marking. Add a specific policy-conflict path for marked instrument-support arrangements. No verified evidence supports deleting the original distinction between an instrument and its supporting valves.

### 11.3 G2: Draining Fuel Gas System

The drawing contains vessel `MBP40 BB001`, premix/pilot-connected incoming branches, vessel monitoring, a spring-symbol branch and outlet/vent arrangements. Both versions match contractor revision 0 and the manufacturer drawing/layout.

| Evidence | Direct observation and identifiable location | Interpretation and rule consequence | Strength and validation |
| --- | --- | --- | --- |
| G2.1 | The vessel identification `MBP40 BB001` is green-circled. The adjacent `P MBP40 CP501`, `PSA MBP40 CP101`, `TSA MBP40 CT101` and `LSA MBP40 CL101` blocks are also circled. | Supports A2/A3 and B3.10: a drainage system contains relevant major equipment and physical monitoring candidates. R02/R03/R13. Alarm-bearing label alone still does not prove a separate hardware item per function. | Direct local support; confirm field-function identity where needed. |
| G2.2 | Bottom vessel outlet `MBP40 AA401`, incoming branch valves `MBP32 AA401` and `MBP33 AA401`, and upper `MBP40 AA501` are circled. The AA501 circle is blue. | Supports functional assessment of drainage and auxiliary valves, A7 exception and B3.12. Does not establish every outlet as maintenance-only or every drain valve as included. R08/R11/R19. | One drainage drawing; actual operating duty of each valve remains unconfirmed. |
| G2.3 | Spring-symbol `MBP40 AA191` on the upper vessel branch is circled, while reference diamonds such as `665 A` are not. | Selected physical protection/pressure-device candidate; exact relief/regulating duty is not proven by the symbol or tag alone. Preserve A12 Review, R11; R16 excludes the reference marker as equipment. | Direct mark; equipment-duty and company scope validation required. |
| G2.4 | Pressure-instrument branch valves `MBP40 AA301`, `AA302`, `AA303` and `AA304` are separately circled near CP501/CP101. | Another local instrument-support conflict with A4. Together with G1/G3, it warrants explicit Review rather than a blanket support-valve decision. R06/R23. | A second GT parent document supports existence of the conflict; motive still unknown. |

**Proposed change:** Clarify that drainage service does not exclude its vessel, monitoring devices or operational components. Keep relief/spring-device decisions conditional and retain the disputed-valve Review path.

### 11.4 G3: Fuel Oil System, sheet 5/6

The drawing shows premix/diffusion feed and return routing, burner references, multiple gauge branches and associated manual valves. Both versions match manufacturer BL5 and revision A.

| Evidence | Direct observation and identifiable location | Interpretation and rule consequence | Strength and validation |
| --- | --- | --- | --- |
| G3.1 | Lower gauge branches `MBN44` and `MBN34` contain circled PI identifiers `CP101`/`CP502` and separately circled valve identifiers `AA304`, `AA305`, `AA309`, `AA307`, `AA308`, `AA310`. The same pattern is visible in the center `MBN36` gauge branches. | Strong topology-based appearance of instrument isolation/bleed support, yet positively marked. Conflicts with a simple A4 implementation. R06/R23 -> Review. No marking color exception explains it: these are green. | Multiple arrangements on this sheet; correlated with G1 through the same parent document. Company explanation required. |
| G3.2 | Branch valve identifiers `MBN36 AA201`, `AA224`, `AA212` and `AA213` are circled near the burner feed/return arrangement. | Manual/branch valves cannot be rejected by actuator absence. Actual branch function is needed to choose R04 versus a support rule. | Direct marked examples; not proof of operator frequency or balancing duty. |
| G3.3 | FI blocks on the left feed/return paths are individually circled. The associated continuation arrows/diamonds and piping-scope captions remain unmarked. | Supports A3, B3.5/B3.7-B3.9. R03/R14/R16/R17/R18. | Local support; no contractual VR boundary rule established. |
| G3.4 | Burner graphics and `MBM12 AV...` references at the left/right burner groups are unmarked while nearby valves and pressure branches are marked. | An unmarked major/schematic object is not proof of intentional exclusion. Clarify identity and scope recorded elsewhere under R15/R21/R23/R28. | Negative marking observation only; no exclusion label or completeness assurance. |

**Proposed change:** Preserve the baseline and clarify identity/marking granularity. The sample supports function-based evaluation but does not justify selecting every visible tag.

### 11.5 Copilot rule-by-rule GT validation

| B rule | GT result | Consolidation decision |
| --- | --- | --- |
| 3.1 Complete identification block | Supported geometrically by G1-G3; does not prove every tag is selected. | Retain as preferred identity target, M01. ST exceptions restrict a mandatory-only interpretation. |
| 3.2 Annotation boundary | Supported locally by GT tag ellipses. | Clarify after ST: source marks can cover bodies/captions/groups. M01/M02. |
| 3.3 Shape-independent identification | Both rectangular valve blocks and rounded instrument blocks are marked. | Retain; physical/function evidence still required, R03/R24/M01. |
| 3.4 Physical and functional relevance | Broadly consistent, but marked instrument-support valves challenge a broad reading of supporting-function inclusion. | Restrict "isolation/essential support" to established operational relevance; retain A4 and Review conflict, R04/R06/R13/R23. |
| 3.5 Repeated equipment | Supported by G1/G3 mirrored measurement/path arrangements. | Retain evaluate-each requirement; do not equate repeated function labels with new devices, R14/R29. |
| 3.6 Package decomposition | Supported by individually marked items inside grouped arrangements. | Retain R15; an aggregate mark does not certify every internal item. |
| 3.7 Boundary neutrality | Marked items and unmarked scope captions coexist on G3. | Retain provisionally R18; explicit approved VR boundaries would still govern. |
| 3.8 Interface exclusion | Supported by unmarked reference-only arrows/diamonds and their visible reference role. | Retain R16 on positive identification as reference, not because unmarked. |
| 3.9 System/area labels | General headings, tables and title blocks unmarked; real equipment captions must remain distinguishable. | Retain with equipment-caption exception, R17. |
| 3.10 Auxiliary neutrality | Supported by G2 drainage equipment and selected associated devices. | Retain R13; no all-auxiliary inclusion. |
| 3.11 Operating-position neutrality | Selected NC valves on G1. | Retain R19; state alone remains insufficient. |
| 3.12 Drain/vent/bypass | Supported with condition by G2; specific purposes remain unconfirmed. | Preserve A7/A8 defaults plus operational exceptions; do not require a tag to prove process relevance or include all support, R07-R10/R21. |
| 3.13 Optional equipment | No decisive installed-option case in the three GT samples. | Retain as unvalidated installation safeguard, R20. |
| 3.14 Untagged symbol | GT does not establish a universal tag prerequisite. P explicitly allows classification before OCR. | Restrict mandatory scope-Review due solely to absent tag. Separate scope from identity/marking, R21. |
| 3.15 Uncertain-item escalation | Consistent with A12/A13 and the unresolved GT cases. | Merge into R22-R24; use exact status name Review. |

### 11.6 Frozen sorted GT eligibility list

Identifiers exclude `.pdf` below. Prefixes and spelling are preserved. For the split `05681` identifier, the original page file maps to annotated combined page 1 as specified in Section 2.2. The list has 40 entries; the random sample positions are 8, 15, 9.

```text
M11-GT-800592-MBA9B-001-A01-SYSTEM PLAN GAS TURBINE
M11-GT-CNE-001-2006-B-04-11-R-57101-Exhaust Gas System Diffuser
M11-GT-CNE-001-2006-B-08-M-R-05670-NATURAL GAS-ERD GAS
M11-GT-CNE-001-2006-B-09-M-R-05681-HYDRULIC OIL FOR FUEL OIL-Page1-3
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE1-6
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE2-6
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE3-6
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE4-6
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE5-6
M11-GT-CNE-001-2006-B-09-M-R-05685-FUEL OIL SYSTEM-PAGE6-6
M11-GT-CNE-001-2006-B-21-G-M-05708-Compressor Wash Skid
M11-GT-CNE-001-2006-B-21-M-R-005756-GAS TURBINE NOISE ENCLOSURE
M11-GT-CNE-001-2006-B-21-M-R-05669-IGNITION GAS SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05671-HYDRAULIC OIL FOR NATURAL GAS
M11-GT-CNE-001-2006-B-21-M-R-05673-DRAINAGE SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05690-PURGE WATER SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05692-NOX WATER PACKAGE
M11-GT-CNE-001-2006-B-21-M-R-05696-HYDRAULIC OIL FOR NOX WATER
M11-GT-CNE-001-2006-B-21-M-R-05706-SEAL AIR FOR BURNER
M11-GT-CNE-001-2006-B-21-M-R-05709-BLOW OFF SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05710-GAS TURBINE INSTRUMENTATION
M11-GT-CNE-001-2006-B-21-M-R-05711-DRAINAGE
M11-GT-CNE-001-2006-B-21-M-R-05712-GAS TURBINE COOLING
M11-GT-CNE-001-2006-B-21-M-R-05713-GAS TURBINE COMBUSTION CHAMBER
M11-GT-CNE-001-2006-B-21-M-R-05714-PNEUMATIC FOR BLOW OFF SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05715-HYDRAULIC SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05716-HYDRAULIC GAP OPTIMIZATION
M11-GT-CNE-001-2006-B-21-M-R-05723-LUBE OIL SYSTEM-PAGE1-2
M11-GT-CNE-001-2006-B-21-M-R-05723-LUBE OIL SYSTEM-PAGE2-2
M11-GT-CNE-001-2006-B-21-M-R-05727-PNEUMATIC SYSTEM
M11-GT-CNE-001-2006-B-21-M-R-05730-HYDRAULIC OIL FOR IGV
M11-GT-CNE-001-2006-B-21-M-R-30102-AIR INTAKE SYSTEM
M11-GT-CNE-001-2006-B-21M-R-05829-DEHUMIDIFIER MLT 800
M11-GT-CNE-001-2006-B-22-M-R-05825-AIR INTAKE SYSTEM-PAGE2-2
M11-GT-CNE-001-2006-B-32-M-R-05746-LUBE OIL COOLER
M11-GT-CNE-001-2006-B-46-E-R-22008-GENERATOR AUXILIARY
M11-GT-DPPPG-70004727-PURGE AIR FOR BURNER
M11-GT-DPPPG-70004728-SEAL AIR FOR BURNER
M11-GT-DPPPG-700073808-BL1-WET COMPRESSION
M11-GT-DPPPG-700073808-BL2-WET COMPRESSION
```

## 12. ST Analysis Findings

### 12.1 Exact source locators

For each exact filename below, the original is `ST.zip::ST/<filename>` and the annotated version is `ST.zip::ST Annontated/<filename>`. Every evidence record references PDF page 1 in both versions. `Sx.y` identifies a particular observation in the corresponding subsection, not another drawing. Original capitalization, spaces and extensions are preserved.

| Ref. | Exact PDF filename | Annotation objects |
| --- | --- | ---: |
| S1 | `M10-CEST-CNE-001-2006-C-15-M-R-07538 Steam & Drain System-Page2-5.pdf` | 67 |
| S2 | `M10-CEST-CNE-001-2006-C-15-M-R-07539 Lube Oil System.pdf` | 89 |
| S3 | `M10-CEST-CNE-001-2006-C-15-M-R-07540 Governing and Control Oil System-Page1-2.pdf` | 64 |
| S4 | `M10-CEST-CNE-001-2006-C-15-M-R-07541 Lube Oil Purification Unit.pdf` | 42 |
| S5 | `M10-CEST-CNE-001-2006-D-00-M-R-10282 Clean Drain Tank and Pumps.PDF` | 26 |
| S6 | `M10-CEST-CNE-001-2006-D-16-M-R-10251 Condenser and CEP.pdf` | 74 |
| S7 | `M10-CEST-CNE-001-2006-D-16-M-R-10252 Air Extraction System.pdf` | 58 |
| S8 | `M10-CEST-CNE-001-2006-D-17-M-R-18301 Condenser Vacuum Pump.pdf` | 51 |
| S9 | `M10-CEST-CNE-001-2006-D-17-M-R-18401 Steam Jet Air Ejector.pdf` | 18 |
| S10 | `M10-CEST-CNE-001-2006-E-09-M-R-10146 Clean and Dirty Oil System.pdf` | 21 |

For locations, use the upright original page orientation, as normalized for the paired views. Equipment captions are supplied when more reliable than tiny tag text. Uncertain codes are deliberately not reconstructed.

### 12.2 S1: Steam and Drain System, sheet 2/5

**Selection rationale:** High marking spread, turbine admission/control/protection, multiple drain trains and several marked/unmarked functional-label ambiguities. This is the sole selected sheet of this parent ST document. Both title blocks show revision 2 and sheet 2/5.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S1.1 | Upper-left and mid-left steam admission groups `MAA11` and `MAA12` have circled `AT001`, valve `AA001`, and actuated branch valve `AA051`. The branch visibly bypasses part of the main admission arrangement. Circles include some bodies and nearby labels. | Main-path/operating branch equipment can qualify, including an operational bypass. R04/R05/R10/R26; M01 cannot be a rigid tag-block-only rule. Two admission groups on one sheet are local repetition. No startup sequence is invented. |
| S1.2 | Along the lower page, drain lines terminating toward flash-box references have broad green marks around `MAL10`/`MAL40` operating-device arrangements, including `DP711`/`DP721` and adjacent valve portions. Some neighboring valves have blue marks; others and GSO function blocks remain unmarked. | Drain service contains selected control/operating devices, supporting R08/R13. Broad marks do not uniquely select every component inside them; apply M02 and Review unresolved membership. No universal drain-valve Include follows. |
| S1.3 | Upper-right `HOS MAC80AA101` is blue-circled; nearby `HOS MAC80AA103` is unmarked. Their associated motorized valve areas are marked. PIC labels `MAC10CP034A/B` are green-circled and `...034C` blue-circled. | Physical/software/control-function identity is unresolved. R01/R24 -> Review for ambiguous labels, not automatic Include because marked or automatic Exclude because HOS/PIC. Colors are observations only. This is a direct challenge to an acronym-only interpretation of A9. |
| S1.4 | Turbine pressure/temperature labels across the upper turbine outline are marked. Nearby PP branches at right show several marked labels, some marked small valves and several similar unmarked root valves. | Supports physical monitoring inclusion where established (R03) but leaves PP implementation and root-valve roles uncertain (R06/R24). Do not assign physical device counts from letters alone. |

**New knowledge:** Contextual drain inclusion, grouping exceptions and ambiguous control labels. **Evidence strength:** Several local examples on one sheet; repeated support for operational drains also exists in G2/S4/S5. **Engineering review:** Device membership of grouped marks, field implementation of HOS/PIC/PP labels, and rationale for selective root-valve markings.

### 12.3 S2: Lube Oil System

**Selection rationale:** Highest ST annotation-object count and broad equipment diversity across oil supply, bearing monitoring, pumps, coolers, filtration, accumulators and heating. Revision 1 and the complete arrangement match after display rotation.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S2.1 | Marked main oil-pump area at upper left; marked auxiliary and explicitly labelled emergency oil-pump arrangements along the lower middle; individually marked jacking-pump arrangements at mid-right. Adjacent internal hydraulic components are not all marked. | R02/R11/R13/R14: oil support and emergency duty do not imply exclusion. Independent pump/valve/driver granularity must be checked where a circle spans several symbols. No tag value is reconstructed for small pump labels. |
| S2.2 | Lower-left lube-oil tank caption is circled. A single broad ellipse encloses the heater bank and several heater identifiers. Nearby temperature/level labels are marked separately. | Retains tank/heater inclusion, R02/R03. Contradicts a universal one-mark-per-identification-block description of the source. R14 and M02 require identity decomposition without asserting every enclosed part is a selected independent asset. |
| S2.3 | Operating cooler/filter regions and associated pressure/temperature labels are marked, while many small valves and fittings on their branches are unmarked. Marked local trip push-button labels appear at the upper-left edge. | R03/R12/R26; do not exclude all protective switches or all auxiliary-service devices. The unmarked support components only provide comparative context, not engineer-confirmed Exclude labels. |
| S2.4 | Similar monitoring labels appear with different green/blue marks, including bearing/jacking arrangements. HOS/GSO references elsewhere remain unmarked. | Color is not a supported outcome label; M03. Field/logic separation requires R24, not shape alone. |

**New knowledge:** Explicit emergency oil supply and grouped heater-bank examples. **Strength:** Strong direct major-equipment observations; scope reason/granularity remains interpretive. **Engineering review:** Separate pump/driver records, heater-bank granularity and field implementation of functional monitoring labels.

### 12.4 S3: Governing and Control Oil, sheet 1/2

**Selection rationale:** Physical hydraulic protection, 2-out-of-3 tripping, pressure devices, filters, accumulator, pumps, tank and heaters. Revision 2, sheet 1/2, matched after display rotation.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S3.1 | Top-right is explicitly labelled "2 out of 3 tripping unit." A large green rectangle encloses the assembly. Separate green ellipses identify `MAX43 AA171/AA172/AA173`, `MAX43 AA121/AA122/AA123`, and lower `MAX44 AA021`, `AA022` and `AA011`. Neighboring channel components and a GSO label are not separately marked. | Direct physical hydraulic/protection context, R30/R05/R14. The rectangle does not mean all enclosed valves, restrictions and labels are independently selected. Do not reinterpret the hydraulic network as software merely because it implements a protective voting function. Local support only for the specific trip implementation. |
| S3.2 | Mid-left `MAX13 AT001/AT002` and central `MAX95 AT001/AT002` are marked in printed 2 x 100% control-oil filter units. Their pressure/differential-pressure labels are marked, but small manifold/root valves are not individually circled. | Explicit operating-filter coverage R26, separate instrumentation R03, repeated-equipment R14. This is better type evidence than guessing AT from the GT codes. R06 support-valve default is consistent with the unmarked comparison but not independently labelled ground truth. |
| S3.3 | Lower central accumulator `MAX15 BB001` and spring-symbol pressure device `MAX15 AA091` are circled, with PI label also marked. | Accumulator is a major physical candidate under R02. Exact pressure-device function and VR boundary remain R11 Review; not proof of universal relief-valve inclusion. |
| S3.4 | `MAX05 BB001` control-oil tank and a grouped heater bank are circled. Main control-oil pump tags `MAX11 AP001/AP002` are circled; lower oil-conditioning pump graphics/tag areas do not have equivalent individual marks. | Preserve major-equipment criteria and evaluate package internals, R02/R15/R28. The different pump markings raise granularity/completeness questions, not a rule that conditioning pumps are excluded. |

**New knowledge:** R30 physical tripping-hardware proposal, explicit filter support and aggregate marks. **Strength:** One trip drawing with three repeated channels; other ST/GT examples support the general physical/functional principles. **Engineering review:** Which trip parts are independent VR targets; regulator/relief duty; oil-conditioning-pump boundary and heater grouping.

### 12.5 S4: Lube Oil Purification Unit

**Selection rationale:** A dense, functionally varied package containing purification, heating/cooling, pumping, monitoring, electrical indications and drain collection. Revision 2 and process layout match despite reproduction/text-layer differences.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S4.1 | Within `MAV91`, marked items include heater `AH001`, centrifuge-associated `AT003` and motor-associated `AE001` tag areas, inlet-pump area `AP001`, drain-pump area `AP041`, drain tank `BB001`, and several inline AT components. | R02/R13/R15/R26: individually relevant physical package internals must be considered, including drainage and purification. R28: the motor mark is not authority to add every motor as another asset. |
| S4.2 | Upstream inlet valve identifiers `MAV91 AA002` and check-like `AA012` are marked. A directional valve `AA003` and several small support/branch valves have blue circles; many nearby outlet/vent/root components remain unmarked. | Function and support role determine outcome; R04/R05/R06/R27. Exact subtype must be read with the applicable legend. Neither all solenoids nor all check valves receive a demonstrated universal result. |
| S4.3 | Drain-tank level labels, several pressure/temperature labels and the pump-associated TS/TA labels are circled. Electrical ON/OFF/disturbed `EO` labels at upper right are unmarked. | R03/R24: preserve physical device inclusion but distinguish measurement/status functions and electrical signals. Absence of an EO mark does not itself prove its implementation is software. |
| S4.4 | Operating physical tags inside package boundaries are selected while boundary outlines and connection arrows are not. Some marks cover symbols as well as labels. | R15/R16/R18; M01/M02. A package boundary is not its own selected asset. |

**New knowledge:** Independent assessment of purification/drain support and possible separate driver tags. **Strength:** Direct local observations; repeated auxiliary/drain support in other drawings. **Engineering review:** Driver granularity, exact valve subtypes, physical meaning of TS/TA/EO functions and selective small-valve markings.

### 12.6 S5: Clean Drain Tank and Pumps

**Selection rationale:** Operational condensate collection/recovery, two 100% pump trains, multiple level devices, flow measurements and differing motorized-valve marking. Revision 0 and layout match after normalization.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S5.1 | Left tank instrumentation: three LIT labels and an LI label are circled; their small connecting/root/isolating valves `AA301`-type labels around the tank connections are not separately circled. Tank TT/TI labels are circled, while associated rectangular function blocks are unmarked. | R03/R06/R24: separate physical measurement candidates from maintenance supports and control/alarm representations. The small valves' lack of marks is comparative evidence, not approved Exclude truth. |
| S5.2 | Both clean drain pump bodies, identified by adjacent `10LCM21AP001` and `10LCM22AP001` captions, are circled. Their pressure labels and downstream field measurement labels are marked. The printed arrangement is 2 x 100%. | R02/R03/R08/R14: drain service and standby capacity do not remove physical pumps/instruments. Body-centered marks require M01's expanded target grammar. |
| S5.3 | Upper-left fill-path motorized valve `10GHC17 AA053` and the motorized valve on the rightward "TO SIPHON PIT" branch (`10LCM24 AA051`) are marked. The neighboring motorized return-header valve `10LCM24 AA052` is unmarked. | Demonstrates different observed marking for similar actuator symbols. R05 still needs function; R19 rejects state-only logic. Do not infer an Exclude label or operating rationale for AA052 from absence alone. Confirm annotation completeness and operating-role boundary. |
| S5.4 | Clean drain tank caption `10LCM20BB001` is unmarked, although the pumps and instruments are marked. Many manifold/drain valves and HOS/function blocks are unmarked. | Do not delete baseline tank inclusion. R02 remains; R23 records a completeness question, and R24 handles uncertain function blocks. |

**New knowledge:** Operating drains must be distinguished from minor maintenance drains; body-centered marks and unmarked qualifying equipment prevent automatic label extraction. **Strength:** Direct local support plus other drain systems. **Engineering review:** Tank omission and different motorized-valve outcomes; physical identity of downstream QE/QIT function labels if used as separate assets.

### 12.7 S6: Condenser and CEP

**Selection rationale:** Three 50% condensate pump trains, extensive hotwell/pressure measurement, emergency and normal makeup, initial fill and spray paths. Pale linework was enlarged; revision 0 and equipment arrangement match.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S6.1 | Three condensate pump bodies A/B/C are circled. Adjacent pressure/DP transmitter labels are individually marked, as are each train's discharge motorized valve areas. Many instrument roots and simple drain valves remain unmarked. | R02/R03/R05/R06/R14: assess all three real pump trains and separate sensors. Do not use one selected pump as a representative label for all similar parts. |
| S6.2 | Hotwell LIT/LI labels are circled individually. Nearby rectangular alarm/control blocks and their small isolation arrangements are unmarked. A separate LS at the upper-right condenser region is marked. | Physical measurement/switch identity supports R03; function blocks require R01/R24. Shape alone is not a physicality classifier, because S1 has marked controller-like labels. |
| S6.3 | Normal-makeup and explicitly labelled emergency-makeup actuator/valve symbols `AA051`/`AA151`, plus initial-fill and backup-spray valve areas, are circled in upper/right regions. Some adjacent simple valves remain unmarked. | R05/R11/R13: emergency and auxiliary operation can be relevant; no all-emergency or all-actuated universal selection. Specific system role matters. |
| S6.4 | Surface condenser and flash-box captions/outlines are unmarked while many associated instruments are selected. | Baseline R02 still applies to established major physical equipment. This is unresolved annotation completeness/granularity, not evidence-based condenser exclusion. |

**New knowledge:** Explicit emergency makeup, repeated physical sensors and pump capacity arrangements. **Strength:** Strong direct observations; exact company scope boundary unresolved. **Engineering review:** Standalone condenser/flash-box scope, physical status devices and granularity of actuator-centered marks.

### 12.8 S7: Air Extraction System

**Selection rationale:** Interconnected ejector, condenser, recirculation/rejection, drain recovery and flow-measurement paths; several similar valves have different marking outcomes. Revision 0/layout match after normalization.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S7.1 | Central A/B extraction arrangements show marked motorized valve symbols on steam/condensate paths and repeated actuated branch devices. Ejector/condenser assembly graphics and many adjacent manual/drain symbols remain unmarked. | R05/R14/R15: individually assess operational devices; body/group mark association can require M02. Unmarked assemblies remain baseline candidates, not automatic Exclude. |
| S7.2 | Upper-center condensate rejection and excess-dump actuator areas are circled, including different open/closed symbol states. The clearly labelled "CDP MINIMUM RECIRCULATION LINE" contains a motorized valve area without a corresponding circle. | R10/R19: recirculation is not a maintenance bypass by default, but the exact inclusion boundary/completeness is unresolved. Do not reverse baseline operating-valve policy solely to imitate this omission. |
| S7.3 | On right-side measurement loops, `11LCA61CF001A/B/C` FIT blocks and FE `11LCA61CF001` are individually circled; the analogous `12LCA61...` set is also circled. FIC blocks and small root/manifold valves are unmarked. | Explicitly supports R03/R14 for primary elements and redundant transmitters. R01/R24 distinguish controller functions; R06 addresses supports. Distinct suffixes need identity confirmation, not global KKS decoding. |
| S7.4 | Temperature and pressure field-label candidates on main/branch paths are marked; continuation arrows, line identifiers and operating-condition tables are not. | R03/R16/R17. Reference text supplies process context but is not itself plant equipment. |

**New knowledge:** Measurement-chain decomposition and the minimum-recirculation ambiguity. **Strength:** Repeated A/B/C loops on one sheet plus similar field-measurement patterns in S5/S6. **Engineering review:** Actual role and omission of the recirculation valve; independent assembly scope and controller implementation.

### 12.9 S8: Condenser Vacuum Pump

**Selection rationale:** Two startup/recirculation trains, separators and heat exchangers, explicit symbol legend, duplicate function tags and selected terminal boxes. Revision 0 and all major arrangements match.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S8.1 | Startup vacuum pumps A/B (`10MAJ31AP001`, `10MAJ32AP001`) and recirculation pumps A/B (`...AP002`) are circled. Heat exchanger captions `10MAJ31AC001` and `10MAJ32AC001` are boxed. | R02/R13/R14: startup/auxiliary duty does not remove pumps or coolers. Source markings explicitly include bodies and full equipment captions, restricting B3.2. |
| S8.2 | In instrument box A, PA and DPIT labels share `10MAJ31CP001` and are both marked. `CG` and `ZSC/ZSO` labels repeat identifiers `10MAJ31CG102` and `10MAJ31CG101`, with separate circles. A corresponding B arrangement is present. | R24/R29 -> Review identity/function mapping before counting devices. Several marked function labels do not prove several distinct physical devices. Physical limit-switch/transmitter implementations need the instrument index. |
| S8.3 | Terminal box A-3 `10MAJ31GA003` and B-3 `10MAJ32GA003` are green-boxed. Terminal box A-1/A-2 and analogous nearby boxes are unmarked. | R25 -> Review: physical terminal boxes may have specific VR relevance, but a single drawing's pattern cannot justify all terminal-box inclusion. A new electrical-equipment-wide policy would be unsupported. |
| S8.4 | Level gauges/transmitters around the separators are marked while small isolation/drain arrangements are unmarked. Separator vessel captions and several spring relief-like devices are unmarked. | Supports precise device/support separation, R03/R06, while retaining vessel baseline and special-device Review, R02/R11. No deliberate Exclude inferred. |
| S8.5 | The drawing's legend names pressure/temperature/level devices, solenoid and pneumatic isolation symbols, temporary screens, an orifice, and an "inter connecting logic" diamond. | Use this local legend to interpret this drawing, R16/R31. Do not select legend exemplars as installed items, or apply its meanings universally to differently drafted GT symbols. |

**New knowledge:** R25 terminal-box Review proposal and R29 repeated-function/identity safeguard. **Strength:** Local single drawing, with two mirrored trains; not two independent supporting drawings. **Engineering review:** Box relevance, device/function aliasing, separator omission and motor record boundaries.

### 12.10 S9: Steam Jet Air Ejector

**Selection rationale:** Distinct ejector process, local manifold/valve legend, explicit maintenance and installation notes, vent measurement and asymmetric suction-valve markings. Revision 0 and title/layout/notes match.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S9.1 | Main steam branch motorized valve areas `10LBG11 AA001`, `10LBG12 AA001`, and corresponding lower-train steam branches are circled. Suction valve `10LCA10 AA001` is circled in the upper train; analogous lower `10LCA20 AA001` is unmarked. | R05/R14/R23: same-looking operating arrangements require individual checks. Different observed marks do not establish different functions or intentional exclusion. Validate completeness before using either as ground truth. |
| S9.2 | FI-associated vent locations at the upper/lower ejector sections are circled, including the `10MAJ11 CF001` region and analogous lower region. Nearby plain drain/vent valve symbols are unmarked. | R03/R07/R08: an instrument on a vent path can remain a physical monitoring candidate; do not apply a drain/vent valve exclusion to the sensor itself. Extent of each broad circle still needs M02. |
| S9.3 | Pressure measurement labels above five-valve-manifold and block-and-bleed arrangements are marked; individual manifold valve symbols are not independently circled. The local legend explicitly describes these assemblies. | R03/R06: distinguish the measurement device from its maintenance manifold. This contrasts with GT G1/G3 and strengthens the need for scoped conflict handling, not silent policy replacement. |
| S9.4 | Notes identify a location where strainer installation is unavailable, restrict a bypass connection to avoid vacuum loss, require an isolation globe valve for staff protection during maintenance, and describe one strainer serving ejector protection/maintenance. | R31/R11: nearby notes can change function/installation interpretation. These notes are process instructions, not VR policy. Do not invent a missing strainer, infer a pipe connection contrary to the drawing, or include every maintenance-safety valve automatically. |
| S9.5 | Ejector assembly captions `10MAJ11AC001` and `10MAJ12AC001` and the principal assembly graphics remain unmarked. | Major-equipment baseline remains; investigate independent assembly granularity/completeness. R02/R15/R28. |

**New knowledge:** Direct note-conditioned interpretation and explicit manifold semantics. **Strength:** One detailed supplier drawing with mirrored trains; individual differences remain unresolved. **Engineering review:** Upper/lower suction-valve asymmetry, vent circle membership, maintenance/protection distinction, and assembly scope.

### 12.11 S10: Clean and Dirty Oil System

**Selection rationale:** Storage and transfer context, several pump duties including mobile electrical drain service, tank instruments and visible heater omissions. Revision 0 and all inspected arrangements match.

| Evidence | Observations from both versions | Interpretation, rules and limits |
| --- | --- | --- |
| S10.1 | Tank captions `10MAV94 BB001` (dirty oil) and `10MAV93 BB001` (clean oil) are circled. Pump bodies in dirty oil, control oil, clean lube oil and explicitly labelled mobile electrical drain service are marked. | R02/R08/R13: oil storage/transfer and drainage-related physical pumps can qualify. Mobile service alone is not proof of absence or exclusion, but actual installed/available configuration and VR boundary need confirmation. |
| S10.2 | Several pressure/differential-pressure/temperature labels around the pumps are circled; many nearby manual and drain valves are unmarked. Clean-tank LI is marked, while the similar dirty-tank LI is unmarked. | R03/R06/R07/R23: similar instrument role with different marks creates a completeness question, not authority to exclude one whole LI category or propagate marks automatically. |
| S10.3 | Electrical heater identifiers within both tanks (`10MAV94AH001` and `10MAV93AH001`) are visible but unmarked. S2/S3 show marked heater banks. | Preserve A2 heater inclusion. R02/R28 require review of separate item granularity and completeness if reproducing these annotations. "Embedded heaters Exclude" is an unsupported new rule. |
| S10.4 | Upper diagram contains larger "BY STG" tank/purifier contextual blocks and supplier interfaces without markings, while identified lower tanks/pumps are marked. | R15/R17/R18/R21: distinguish schematic context/reference to equipment detailed elsewhere from a separately identifiable target; do not use supplier ownership as a selection shortcut. |

**New knowledge:** Mobile drain-pump example and heater/LI granularity/completeness conflicts. **Strength:** Single drawing; major oil-equipment inclusion also supported by S2-S4. **Engineering review:** Mobile equipment configuration, clean/dirty LI asymmetry, separate tank-heater scope and upper schematic-block identity.

## 13. Master Rule Decision Table

### 13.1 Reading the table

**B-retained** means the original policy meaning is retained, not that this analysis grants engineering approval. **P-modified** or **P-new** means the wording is a candidate change requiring engineering validation. All drawing-based interpretations remain proposals until accepted. "Both" means the principle is proposed for GT and ST; evidence may still come from only one system. A rule with ST-only evidence does not gain independent GT support by being generalized.

Inputs: **T** = reliably identified equipment type/physical identity; **O** = nearby text/legend; **K** = tag association/context; **N** = neighboring symbols; **C** = piping connectivity; **P** = broader process purpose; **E** = engineering metadata. These input codes are requirements, not confidence scores. Rules R13-R15/R18-R19 are evaluation constraints: they do not assign Include by themselves; the applicable terminal rule yields Include, Exclude or Review. Every rule assumes the source, installation and physicality gates in Section 10 have been satisfied.

### 13.2 Equipment-selection rules

| ID; category; system | Required inputs and selection condition | Expected initial status; exceptions and precedence | Provenance and key drawing evidence | Validation/change status |
| --- | --- | --- | --- | --- |
| **R01** Nonphysical control/logic; Both | O/E establish that the object is only software, logic, signal or a nonphysical control-system function. | **Exclude**. A physical device controlled by the function is evaluated separately. Ambiguous HOS/PIC/contacts -> R24 Review before this rule can fire. | A9/A10/A13; B3.4/3.15. S7.3 controller comparison; S8.5 logic legend. | **B-retained**. Not an acronym-only classifier. |
| **R02** Major physical equipment; Both | T plus identity/installation evidence: pump, tank, expansion tank, heater, vessel or primary physical process equipment. ST examples extend explicit coverage to coolers/heat exchangers, purification equipment and accumulator. | **Include**. Resolve actual absence, schematic-only reference, policy conflict or separate-item granularity first (R20-R24/R28). Unmarked alone does not veto this rule. | A2/A10; B3.4/3.10. G2.1; S2.1-2; S3.3-4; S4.1; S5.2; S6.1; S8.1; S10.1. | **P-modified**: explicit GT/ST coverage; repeated positive support; conditional granularity remains. |
| **R03** Physical instruments/sensors; Both | T, O/K and N/C where needed establish a field measurement device, indicator, transmitter, primary element or physical monitoring/protection switch. | **Include**. Do not include its entire manifold or a software alarm as another device. R06/R24/R29 take precedence when identity/function is unresolved. | A3/A10; B3.4. G1.2/G2.1/G3.3; S5.1-2; S6.1-2; S7.3; S8.2/4; S9.2-3. | **P-modified**: explicitly covers primary elements/redundant devices; label-to-hardware mapping still conditional. |
| **R04** Main process/operational manual valves; Both | T plus C/P/O establish an important operating, isolation or routing role on the main/essential process path. | **Include**. Manual operation is neutral. Proven instrument-maintenance isolation/minor bypass/drain uses its specific rule. Unknown role -> Review. | A5/A6; B3.4. G1.4; G3.2; S1.1; S4.2. | **B-retained** function-based meaning. Drawing motives/frequency are not presumed. |
| **R05** Actuated operating/control valve; Both | T/N establish physical actuation; C/P/O establish meaningful process operation/control/protection. | **Include** when the role is established and no conflict remains. Actuator-only identity or unresolved support role -> **Review**. Do not select the signal instead of the valve. | A5/A6/A13; B3.4. S1.1; S3.1; S5.3; S6.3; S7.1-2; S9.1. | **P-modified**: prevents unconditional actuator-only inclusion while preserving A's general inclusion. |
| **R06** Instrument-only isolation/manifold support; Both | N/C identify the instrument connection; P/E establish the sole role is maintenance isolation, bleed or equalizing support. | Normally **Exclude**. The positive-marked GT contexts G1.2/G2.4/G3.1 or another substantiated policy conflict -> **Review** under R23. If operational/protection duty is established, assess that specific duty rather than assuming instrument-only support. | A3/A4/A6/A11; B3.12/open items. G1.2/G2.4/G3.1 contrast S5.1/S6.2/S7.3/S8.4/S9.3. | **P-modified**: baseline retained with explicit unresolved conflict handling; no blanket GT exception approved. |
| **R07** Minor maintenance drain/vent; Both | C/P/O/E establish emptying/depressurizing or occasional minor servicing as the sole relevant function. | Normally **Exclude**. Operating/protective drain -> R08/R11; missing role -> Review. Do not apply this valve rule to a physical instrument on the branch. | A7/A11/A13; B3.12. Comparative small branches S5.1-2/S6.1/S9.2-3. | **B-retained** qualified default. Comparative unmarked components are not confirmed labels. |
| **R08** Operating drain/condensate device; Both | T, C/P/O establish an important operational, control, recovery or protection duty. | **Include** under the relevant equipment/valve rule. Minor servicing only -> R07; unclear -> **Review**. A drain-system title is not sufficient evidence. | A7 exception/A2/A5; B3.10/3.12. G2.1-2; S1.2; S4.1; S5.2; S10.1. | **P-modified**: operational exception made explicit; repeated support, no universal drain selection. |
| **R09** Maintenance bypass/temporary service; Both | C/P/O/E establish a minor servicing/temporary route with no important operating role. | Normally **Exclude**. Protective/operating bypass -> R10/R11; unknown purpose -> Review. | A8/A11; B3.12. S9.4 supplies context questions, not an automatic exclusion label. | **B-retained** qualified default; weak direct omission evidence in samples. |
| **R10** Operating bypass/recirculation; Both | C/P/O/E establish essential operating/control/protection purpose of the individual valve/device. | **Include** through the applicable equipment/valve rule; unresolved duty -> **Review**. "Bypass" or "recirculation" alone does not fire inclusion/exclusion. | A5/A6/A8 qualifications; B3.12. S1.1 selected bypass; S7.2 unmarked minimum recirculation discrepancy. | **P-modified**: explicit exception/Review path; local selection evidence and unresolved comparison. |
| **R11** Relief, emergency and special auxiliary/protection scope; Both | T plus O/C/P/E establish actual device duty and independent VR relevance, including whether it is only a minor accessory. | **Review** while the scope/function boundary is unresolved. After resolution, use R02/R04/R05/R08/R30 for qualifying equipment, or the proven secondary exclusion. Emergency frequency alone never forces Exclude. | A12/A7/A8; B3.4/3.10/3.12. G2.2-3; S2.1; S3.3; S6.3; S9.4. | **P-modified**: preserves case-by-case relief review and clarifies emergency/protection significance. |
| **R12** Minor secondary fittings/components; Both | T/N/C/P establish only a minor maintenance/support purpose with no independent meaningful operational/monitoring/control/protection role. | Normally **Exclude**. A whole auxiliary system or important support pump is not a minor fitting. Specific operational/instrument rules take precedence. Unclear role -> Review. | A1/A11; B3.4/3.10. G1 instrument conflict limits generalization; S5-S9 comparative support parts. | **B-retained** qualified meaning. |
| **R13** Auxiliary-service neutrality; Both | O/P identify air, oil, cooling, drainage, purification or another auxiliary service. | Apply the functional terminal rule to reach **Include/Exclude/Review**. Service alone cannot decide; if no role is established -> **Review**. | B3.10 with A1/A11 interpreted by function. G2.1-3; S2-S5/S8/S10. | **P-new** relative to original wording; repeated support across systems. |
| **R14** Repeated distinct equipment; Both | K/N/C establish separate physical items in parallel, redundant, mirrored, duty/standby, capacity or channel arrangements. | Evaluate each item to **Include/Exclude/Review** using its own facts. Never mark only a representative branch or blindly copy a neighboring status. Same asset repeated -> R29. | B3.5. G1.1/G3.1; S3.1-2; S5.2; S6.1; S7.3; S8.1. | **P-new**; repeated drawing support. |
| **R15** Package internals and assemblies; Both | O/K/N/C identify package and separately identifiable internal physical items. | Apply relevant rule to each, yielding **Include/Exclude/Review**. A package title is not a substitute for internal assessment. Broad marks do not confer membership; M02. Unclear assembly boundary -> Review. | B3.6; A2/A11/A12. G1.1; S3.1/4; S4.1; S8.1/4; S9.5. | **P-new**; repeated support with grouping limits. |
| **R16** Reference-only interfaces/navigation; Both | O/legend/N positively identify an arrow, diamond, continuation, line identifier, interface or drawing reference only. | **Exclude** as equipment; retain contextual data. A physical item at the interface is assessed separately. Unclear symbol meaning -> Review. | B3.8; A10. G1.1/5; G2.3; G3.3; S7.4; S8.5. | **P-new**; written/visual support. |
| **R17** Drawing information/general labels; Both | O/N establish title block, note, legend exemplar, table, system heading, area or responsibility caption only. | **Exclude** as equipment. An actual equipment caption containing identity, such as a tank or exchanger caption, is evaluated under R02, not excluded by its text form. | B3.9; A10. G1.5/G3.3; S8.1/5; S9.4; S10.1/4. | **P-new** with equipment-caption exception supported by ST. |
| **R18** Boundary neutrality; Both | O/N show package/supplier/purchaser/contractor boundary. Check E for any explicit approved VR scope restriction. | Apply functional rules on each side to **Include/Exclude/Review**. Ownership alone is neutral. An actual authorized VR scope restriction governs if supplied; conflicting applicability -> Review. | B3.7; A1/A12. G3.3; S4.4; S10.4. | **P-new**; not proof that every contractual area is in company VR scope. |
| **R19** Operating-position neutrality; Both | O/legend identify NO/NC/open/closed or symbol fill. | Apply function rules to **Include/Exclude/Review**. If position is the only evidence -> **Review**. | B3.11; A6. G1.3; S7.2; S9.1/4 and local legend. | **P-new**; direct marked NC/state diversity. |
| **R20** Optional/spare/future/installation applicability; Both | O/E establish unit-specific installation or absence and relevant role. | Confirmed installed -> applicable functional rule. Confirmed absent/not-installed -> **Exclude** from physical VR scope. Ambiguous or contradictory -> **Review**. No copies of unshown units are invented. | B3.13; A1/A12; P scope. ST spare/connection/unit-prefix context, S5.1/S10.4. | **P-new** safeguard; installation-policy details not validated by a decisive sampled option case. |
| **R21** Missing/unreadable tag and identity; Both | T/N/C establish physical identity and function; K may be unavailable. Determine whether missing tag changes classification or only identity/marking readiness. | Clear major/field item may still be **Include** via R02/R03, with null tag/local occurrence ID and identity review. If association/physical role cannot be established -> **Review**. Never invent a tag; final marking/linking requires resolved target identity. | A2/A3/A13; B3.14 restricted by P objective 2/minimum prototype. S5.2/S8.1 show body/caption associations, not tagless ground truth. | **P-modified** relative to B: tag absence alone is not a universal scope-Review condition. Document-supported; tagless drawing outcome not independently established. |
| **R22** Insufficient context fallback; Both | Any required physical/function/identity evidence for a terminal rule remains unavailable. | **Review**, with missing inputs recorded. No forced Include/Exclude. Users may review/change all statuses. | A12/A13; B3.15; P objectives/workflow. All unresolved cases above. | **B-retained** original review principle. |
| **R23** Policy/evidence conflict and incomplete annotations; Both | Establish whether a conflict is substantive: positive mark versus written exclusion, conflicting facts, or merely absence of a mark. | Substantive unresolved conflict -> **Review**. Unmarked alone -> evaluate written rules normally and flag an annotation discrepancy; do not infer Exclude. R23 is checked before broad terminal rules. | A12 plus B1.1/3.15; user evidence principles. G1.2/G2.4/G3.1; S1.3; S5.3-4; S7.2; S9.1/5; S10.2-3. | **P-new** explicit conflict safeguard; directly supported discrepancies. |
| **R24** Ambiguous field/control/function label; Both | O/N/C/E distinguish physical field hardware from signal, controller/software, alarm or remote function. K/code/shape alone insufficient. | Unknown -> **Review**. Proven hardware -> R03/R05; proven nonphysical -> R01. Mark/color is not physicality proof. | A3/A9/A12; B3.3/3.15. S1.3-4; S4.3; S5.1; S6.2; S7.3; S8.2. | **P-new** explicit interpretation gate; ST local conflicts remain unresolved. |
| **R25** Terminal/junction/instrument boxes; Both, ST evidence | O/K/E establish physical box, role, independent scope and whether it is merely a package/reference caption. | **Review** until the independent VR inclusion boundary is validated. Thereafter use an approved item-specific rule; do not include all boxes. | A11/A12; S8.3; B physical/functional principle only. | **P-new**, weak/local: one drawing with two mirrored marked terminal boxes and unmarked neighbors. |
| **R26** Operating filters/strainers/purification elements; Both | T/O/legend plus C/P establish a distinct installed filtration/purification device relevant to operation. | **Include** as primary operating equipment. Temporary/minor supporting screen or uncertain symbol/duty -> **Review** or proven R12 exclusion. Installation restrictions -> R31. | A2 primary equipment; B3.4/3.6. S3.2; S4.1; S9.4 note context; G1.1 type still uncertain. | **P-modified** explicit class expansion; ST evidence stronger than GT type decoding. |
| **R27** Check/nonreturn valve significance; Both, ST evidence | Local legend/type plus C/P/E distinguish independent operating importance from minor package support. | **Review** if unclear; qualifying operating role -> R04/R26 **Include**; proven minor-only support -> R12 **Exclude**. No subtype-only label. | A6/A12; B3.4. S4.2 contrasted with S5.2/S6.1 unmarked check-symbol areas. | **P-new** context rule; local positive subtype interpretation needs legend confirmation. |
| **R28** Drivers, embedded components and assembly granularity; Both | K/N/O/E establish whether motor/actuator/heater/conditioning pump is a separate physical VR target or part of an already represented asset. | **Review** independent target boundary when unresolved; do not automatically duplicate or suppress a qualifying parent. Confirmed independent meaningful equipment -> R02/R05; proven minor-only component -> R12. | A2/A11/A12; B3.6. G3.4; S2.1-2; S3.4; S4.1; S8.1; S10.3-4. | **P-new** scope-granularity safeguard; mixed source markings, no universal motor/heater exception. |
| **R29** Repeated representations of one tag/device; Both, ST evidence | K plus N/C/O/E associate repeated tags/functions with physical devices and distinguish distinct suffix/device identities. | **Review** unresolved identity mapping. Once resolved, assign the physical device's status once and retain all occurrences/functions. Distinct real devices still use R14; never delete occurrences merely because raw tags match. | B3.5 refined; A physicality principle; P structured results. S8.2 PA/DPIT and CG/ZSC/ZSO repeated identifiers. | **P-new**, local single-drawing evidence; essential mapping safeguard, index validation needed. |
| **R30** Physical hydraulic tripping implementation; ST | T/O/C establish actual hydraulic valves/devices in the printed 2-out-of-3 tripping arrangement, with independent identity and protective role. | **Include** qualifying physical operating/protection devices under R05. **Review** unclear internal-part membership/identity. The voting label, package outline and nonphysical logic are not extra devices. | A5/A12 protection principle; B3.6/3.10; S3.1. | **P-new**, ST-specific/local support. Three channels are one drawing's evidence, not independent validation. |
| **R31** Local notes/legend and installation qualifiers; Both | O plus callout/connection association and E where necessary determine exactly which item a note qualifies. | Apply actual physical/functional rule. Unresolved note-symbol or installation conflict -> **Review**. Confirmed absent -> R20 Exclude; reference/note text itself -> R17 Exclude. Never create equipment or a connection from an unattached note. | A12; B3.13/3.15; S8.5/S9.4; ST root-valve/unit-prefix notes. | **P-new** context safeguard, not adoption of supplier process notes as VR policy. |

### 13.3 Marking rules, separate from selection

These govern representation of **final verified Include** items; they never convert Review to Include. For interpretation of historical sources, retain observed geometry even if it does not follow the proposed output convention.

| ID | Marking condition and output behavior | Evidence/provenance | Validation status |
| --- | --- | --- | --- |
| **M01** Resolved equipment target | Prefer complete readable identity block/caption linked to the selected item. Permit a body-centered or caption-centered target where the drawing's drafting style requires it, but retain an explicit equipment-to-mark association. Do not rigidly reject a real source mark because it encloses a body or caption. | B3.1/3.2/3.3; GT G1.5; ST S1.1/S5.2/S8.1. | **P-modified**: restricts B's universal tag-block-only boundary. |
| **M02** Grouped/overlapping targets | Broad ellipse/rectangle -> retain a group observation and Review unresolved membership. Do not label all enclosed valves, lines or labels Include. For generated output, use independently resolved marks where feasible; if grouped, list the resolved members explicitly. | B3.5/3.6 and annotation quality; S1.2/S2.2/S3.1/4; S9.2. | **P-new** supported group-handling exception. |
| **M03** Color semantics | Store observed green/blue and other appearance information. Without an authorized legend, infer no status, importance or device class from color. | B1.1/section 5/open items; G1/G2; S1.3/S2.4. | **P-new** relative to A; unknown legend remains unresolved. |
| **M04** Readability and completeness check | Preserve complete tag readability, avoid opaque masking and ambiguous adjacent identities; check repeated trains, package internals and continuations. Confirm every generated mark refers to a final verified Include entity and all required targets are accounted for. Preserve multiple source occurrences without duplicating plant assets. | B section 5; P output verification; G1/G3 repeated arrangements; S6/S8. | **P-new** output quality proposal; human verification retained. |
| **M05** Page/coordinate fidelity | Maintain original PDF coordinates/page identity and explicit rotation/scale transforms for normalized views. Map generated marks back correctly and re-render for verification; display normalization must not alter source interpretation or equipment identity. | Pair-verification results in Section 2.5; rotated ST S2/S3/S5/S6/S7. | **P-new** implementation safeguard from actual file differences. |

**Rule-change count:** 36 entries total: 31 equipment-selection/evaluation rules plus 5 marking rules. Six equipment rules retain baseline meaning (R01/R04/R07/R09/R12/R22). The other 25 equipment entries and all 5 marking entries are **30 new or modified rule proposals** relative to the original baseline. This is a count of rule entries, not a count of approved engineering changes or independently proven equipment classes. Evaluation constraints and software safeguards are included in that count and identified as such.

## 14. Rule Changes and Source Comparison

### 14.1 Original baseline coverage and disposition

No original section is removed. Equivalent ideas are merged into unique rule definitions rather than repeated as competing rules.

| Original reference | Disposition | Consolidated location and reason |
| --- | --- | --- |
| A Purpose/A1 physical relevance and avoiding clutter | Retain; clarify "supporting" versus essential auxiliary operation. | Sections 1/3/4; R02-R13. S2-S4 contain important oil/auxiliary equipment; minor fittings remain excluded. |
| A2 major equipment | Retain and expand explicit examples. | R02 includes original pumps/tanks/expansion tanks/heaters/vessels and supported ST physical equipment. Unmarked samples do not delete this rule. |
| A3 physical instrumentation | Retain; clarify physical identity and measurement/function distinction. | R03/R24/R29; field hardware remains in scope, instrument supports separately assessed. |
| A4 instrument isolation | Retain default; add unresolved positive-mark conflict handling. | R06/R23. GT G1/G2/G3 challenge a blanket implementation; ST gives comparative support for separation. |
| A5 main operational/actuated valves | Retain; require actual physical/functional evidence. | R04/R05. S5/S7/S9 show why actuation cannot reproduce every annotation without context/completeness checks. |
| A6 manual valves by function | Retain. | R04/R06-R10; no all-manual exclusion. |
| A7 drains generally excluded with operational exception | Retain; make exception implementable. | R07/R08, supported by G2/S1/S4/S5. |
| A8 maintenance/rare/bypass qualified omission | Retain condition; clarify emergency/protection and operating bypass. | R09-R11. Essential emergency oil/makeup and operating bypass equipment cannot be excluded merely for infrequency. |
| A9 DCS/logic exclusion | Retain; restrict acronym-only interpretations. | R01/R24. S1's marked HOS/PIC labels need physicality confirmation; no proposal to include confirmed software. |
| A10 physical versus logic | Merge equivalent general principle with A9/A1. | R01-R03/R24; avoids a duplicate competing physicality rule. |
| A11 secondary supporting components | Retain qualified exclusion. | R06/R07/R09/R12. An operating auxiliary pump is not automatically a minor support fitting. |
| A12 case-by-case relief/bypass/auxiliary/emergency | Retain and specify missing-input/conflict cases. | R11/R22-R31. Relief-duty interpretation remains unapproved. |
| A13 decision sequence and Summary Rule | Retain outcomes and purpose; clarify safe evaluation order and evidence states. | Section 10. Unknown physicality is Review, not assumed nonphysical; role conflicts are checked before broad inclusion; selection/identity/marking are separate. |

### 14.2 Copilot improvements retained, restricted or merged

- **Retained as candidate refinements:** repeated-item evaluation (B3.5 -> R14), package internals (3.6 -> R15), boundary neutrality (3.7 -> R18), reference and general-label exclusions (3.8-3.9 -> R16-R17), auxiliary neutrality (3.10 -> R13), position neutrality (3.11 -> R19), installation safeguards (3.13 -> R20) and uncertainty escalation (3.15 merged with R22-R24).
- **Clarified after GT:** B3.4's list of relevant functions must not override the original instrument-isolation/maintenance distinction. "Isolation," "cleaning," "drainage" and "essential support" need an established operating role; a tag alone does not prove relevance. G1/G2/G3 instrument-support markings remain unresolved.
- **Restricted after ST:** B3.1/3.2 and section 5's one-identification-block convention become M01/M02's preferred output style with source-geometry/grouping exceptions. S3's trip rectangle, S2/S3 heater groups and S8's pump/heat-exchanger marks directly contradict a universal description of historical tag-only annotation.
- **Restricted by original/project context:** B3.14 and the "separately tagged" wording in B3.12 cannot become a mandatory scope requirement where A2/A3/P allow identification and classification before OCR. R21 separates a supported physical scope decision from tag/marking readiness. No untagged drawing label is claimed as confirmed ground truth.
- **Merged:** B3.3 shape independence is implemented in physicality/identity gates and M01, rather than a separate type-selection rule. B3.4 merges with A's physical/functional rules. B3.15 uses the exact status Review, not an additional "Review Required" status. B4 shortcuts remain prohibited by the consolidated conditions; B7's source-preservation intent is satisfied by this separate draft.
- **Still insufficiently tested:** optional/non-installed configurations and broad ownership/installation exceptions. Preserve their safeguards as proposals with stated evidence limits; do not elevate B's self-described "strong evidence" to validation by this sample.

### 14.3 New knowledge from ST and resulting proposals

| Finding | Resulting proposal or clarification | Evidence strength |
| --- | --- | --- |
| Physical hydraulic tripping differs from nonphysical logic. | R30, plus R01/R05/R15 conditions. | Local S3.1; three channels on one drawing. |
| Essential emergency/startup/auxiliary service can matter to VR. | R02/R05/R11/R13 clarification; no frequency-only exclusion. | S2.1/S6.3/S8.1 across three drawings. |
| Operating drain recovery and purification have selected major equipment and devices. | R08/R13/R26, preserving R07 minor-drain exclusion. | G2.1-2/S1.2/S4.1/S5.2/S10.1. |
| Primary element plus redundant transmitters need physical identity assessment. | R03/R14/R29; no representative-only or alarm-duplication shortcut. | S5.1-2/S6.1-2/S7.3; identity duplication specifically S8.2. |
| PA/DPIT and CG/ZSC/ZSO can repeat a tag across functions. | R24/R29. | Local S8.2; index validation needed. |
| Some terminal boxes are marked; neighbors are unmarked. | R25 Review proposal, not all-box inclusion. | Local S8.3. |
| Similar check/actuated valves have different source marks. | R05/R27 and R23 completeness handling. | S4.2/S5.3/S7.2/S9.1; motive unresolved. |
| Supplier notes constrain interpretation of maintenance, protection, bypass and installation. | R31; retain notes as context, not equipment or VR policy. | S9.4 plus S8.5 legend. |
| Mark geometry can enclose equipment bodies, captions or groups. | M01/M02; R28 independent-target Review. | S1.1-2/S2.2/S3.1-4/S5.2/S8.1. |
| Major objects/heaters/analogous instruments can be unmarked. | R23 and R28 preserve baseline while recording completeness/granularity questions. | S5.4/S6.4/S8.4/S9.5/S10.2-3. |
| Same sheet can be packaged with different rotation/size/text representation. | M05 coordinate/source fidelity safeguard. | Selected ST pair verification. |

### 14.4 Six required cross-comparisons

| Comparison | Supported common ground | Difference requiring consolidation |
| --- | --- | --- |
| A versus B | Physical/functional relevance, existing-rule preservation and uncertainty. | B adds identity/annotation/package rules; its support/isolation wording and tag prerequisites need restriction. |
| A versus GT | Physical instruments, operational manual/path valves and drainage equipment. | Positively marked apparent instrument-support valves conflict with A4; unresolved Review, not deletion. |
| B versus GT | Identifier ellipses, repetition, auxiliary/position neutrality, references not equipment. | Optional/tag prerequisites are not independently established; function/selection reasons remain uncertain. |
| A versus ST | Pumps/tanks/heaters, field measurement, meaningful operation/protection and separation of supports. | Physical trip hardware, emergency supply, selected boxes/function labels and unmarked major items need precise context/identity handling. |
| B versus ST | Package internals, repeated trains, physical relevance, auxiliary neutrality. | Tag-only geometry is not universal; repeated tag labels need asset identity mapping; source marks may be grouped. |
| GT versus ST | Function matters; drainage/auxiliary systems contain real scope candidates; all repeated devices need assessment. | GT pressure supports are often positively marked; ST often marks instruments without root/manifold valves. Different source styles and unresolved color/completeness prevent universal system-wide exclusions. |

### 14.5 Removal/restriction proposals and unresolved contradictions

**No baseline rule is proposed for deletion.** Remove only unsafe interpretations: automatic all-manual exclusion, all-actuated inclusion, all-auxiliary exclusion, all-drain exclusion, all-tag inclusion, and confirmed-software inclusion. Restrict the universal reading of Copilot's tag-block-only geometry and tag prerequisite as described above; retain their useful identity/readability intent.

The following disagreements remain recorded, not resolved by assumption:

1. A4 versus GT marked instrument-support valves (G1.2/G2.4/G3.1), with ST manifold comparisons S5.1/S7.3/S9.3.
2. A9's HOS/logic examples versus marked HOS/PIC labels in S1.3; field implementation and color meaning unknown.
3. B3.2's annotation boundary versus ST body/caption/group geometry (S2.2/S3.1/S5.2/S8.1).
4. B3.14's mandatory Review for untagged major equipment versus A2/A3/P's classification scope; R21 is a proposed reconciliation.
5. Similar valve or instrument functions with different marks: S5.3, S7.2, S9.1, S10.2. Absence alone cannot establish an intentional conflict in engineering selection.
6. Baseline major-equipment inclusion versus unmarked tank/condenser/separators/assemblies/heaters in S5.4/S6.4/S8.4/S9.5/S10.3. These are completeness/granularity questions, not demonstrated type exclusions.

## 15. Engineering Validation Required

All 30 proposal entries need responsible-engineer review before they become production deterministic policy. The following specific issues require recorded resolutions. A resolution should identify source revision/unit, accepted status, scope granularity, rationale, affected rule IDs and any limiting conditions.

| Validation ID | Required resolution/evidence | Affected rules and evidence |
| --- | --- | --- |
| V01 | Define what green and blue mean, if anything, and whether either is a correction, uncertainty or reviewer category. Supply the authorized annotation legend. | M03; G1/G2; S1.3/S2.4. No color status is assumed here. |
| V02 | State whether each annotated sheet is complete for the intended VR scope, partial, corrected, or a sample. | R23/M04; all unmarked comparisons, especially S5.4/S6.4/S8.4/S9.5/S10.2-3. |
| V03 | Explain positive selection of the GT pressure/gauge support valves. Confirm exact roles, a justified GT exception or annotation error. | R06/R23; G1.2/G2.4/G3.1, contrasted with ST S9.3. |
| V04 | Define physical/functional meanings and location of HOS/PIC/PP/GSO/GS/CG/status labels in each drafting convention, with instrument/control index. | R01/R03/R24; S1.3-4/S2.4/S4.3/S6.2/S8.2. |
| V05 | Confirm whether PA/DPIT and CG/ZSC/ZSO repeated identifiers denote one asset, several hardware elements, or tag reuse requiring correction. | R29; S8.2. Do not merge or duplicate automatically before resolution. |
| V06 | Decide independent VR scope for A-3/B-3 terminal boxes and why adjacent boxes differ. | R25; S8.3, local evidence only. |
| V07 | Confirm trip-unit internal equipment boundaries and whether the large outline is selection grouping or another annotation purpose. | R30/R15/M02; S3.1. No all-enclosed inclusion. |
| V08 | Confirm exact duty and scope of marked spring-symbol devices, including `MBP40 AA191` and `MAX15 AA091`; distinguish relief/regulating/protective functions. | R11; G2.3/S3.3. No universal relief inclusion/exclusion established. |
| V09 | Confirm which drains, vents and bypasses serve essential operating duties versus maintenance only; supply operating/system descriptions where connectivity is insufficient. | R07-R11; G2.2/S1.2/S4.1/S5.2/S7.2/S9.4. |
| V10 | Explain different observed marking of S5 fill/siphon/return motorized valves, S7 minimum recirculation, and S9 upper/lower suction valves. | R05/R10/R19/R23; S5.3/S7.2/S9.1. No motive inferred. |
| V11 | Validate filter/strainer/check symbol meanings and independent VR significance, including GT AT/BP blocks and S4's inlet check-like symbol. | R26/R27/R31; G1.1/S3.2/S4.2/S9.4. No global KKS decoder. |
| V12 | Decide whether motors, actuators, oil-conditioning pumps, embedded heaters and heater banks are separate VR assets or parent components. | R02/R28/M02; S2.1-2/S3.4/S4.1/S8.1/S10.3. |
| V13 | Resolve unmarked major equipment: S5 drain tank; S6 condenser/flash box; S8 separators; S9 ejector assemblies; GT burner references. | R02/R15/R21/R23/R28; G3.4/S5.4/S6.4/S8.4/S9.5. Baseline not removed. |
| V14 | Explain clean/dirty oil LI asymmetry and unmarked tank heaters; determine completeness versus intentional granularity. | R03/R23/R28; S10.2-3. |
| V15 | Confirm physical identity/installation and independent counting of QE/QIT/flow/contact functions and primary measuring elements. | R03/R24/R29; S5.2/S7.3/S8.2. |
| V16 | Define actual installation/unit applicability of optional, spare, future, removed and mobile equipment. Provide authoritative configuration/scope evidence. | R20/R31; B3.13; S10.1 and ST unit-prefix/spare notes. No decisive optional-installation case validated. |
| V17 | Confirm that a missing/unreadable KKS should be handled as separate identity/marking review when type/function are clear, and specify final export identity requirements. | R21/M01/M04; A2/A3/P versus B3.14. No tag is invented. |
| V18 | Define any actual VR scope restrictions at contractor/package boundaries; distinguish these from drawing delivery responsibility. | R18; G3.3/S4.4/S10.4. |
| V19 | Approve output marking style for tag blocks, equipment captions, body targets, grouped devices and repeat occurrences, and approve transform verification. | M01-M05; GT tag ellipses versus ST S3/S5/S8; rotated source PDFs. |
| V20 | Validate the proposed regression labels and hold out independent drawings after rule development. These 13 analyzed pairs are rule-development evidence, not an untouched evaluation set. | All rules; P evaluation strategy. Preserve per-drawing provenance and avoid train/tune/test leakage. |

**Weakly supported proposals:** R25, R29 and R30 have distinctive direct evidence from one ST drawing each; mirrored devices/channels do not increase independent sample count. R27's positive check-valve subtype needs a suitable legend. R20's installation branches are safeguards rather than demonstrated option-selection patterns. R21 is a reconciliation of written project requirements, not a claim that an untagged item was positively selected in these samples. Supplier maintenance/protection notes in S9 justify context gathering, not universal VR policy.

**Access and analysis limits:** All four requested Drive sources were successfully retrieved; the original local baseline was also found and compared. No selected pair was inaccessible or left uninspected. Broader ChatGPT project conversation history was not used as additional policy; the direct repository baseline and proposal supplied the relevant project context. The remaining GT/ST drawings were inventoried/surveyed as stated but not all analyzed in depth. Current as-built installation and actual operator use cannot be independently confirmed from these drawings alone. No formally approved ground-truth Exclude set or annotation legend was available.

## 16. Representative Regression Test Cases

These are **draft rule-test expectations**, not company-approved ground truth and not final user labels. Each source locator resolves through Sections 11.1/12.1; all source examples are PDF page 1. If a test lists a required engineering-confirmed role, the test is conditional on supplying that fact. A test must fail to Review when required context is withheld. Positive-mark tests check consistency with observed candidates, not the reason an engineer marked them.

| Case | Relevant inputs | Expected initial status | Applicable rules | Drawing evidence and label limit |
| --- | --- | --- | --- | --- |
| T01 | Clearly physical drainage vessel `MBP40 BB001`, named/connected on drawing, positively marked. | **Include** | R02/R13 | G2.1; written major-equipment rule plus mark. |
| T02 | `MBP40 AA191`, spring-symbol device, marked but exact protective/regulating duty and independent scope unresolved. | **Review** | R11/R22 | G2.3; mark is not sufficient for a universal relief rule. |
| T03 | `MBN41` pressure-support valve `AA403` associated with the marked CP101 arrangement; positive mark conflicts with instrument-maintenance interpretation. | **Review** | R06/R23 | G1.2; do not force either baseline omission or mark-driven inclusion. |
| T04 | `MBN44 AA304/AA305/AA309` gauge-support context, green-marked, exact reason for exception unresolved. | **Review** | R06/R23/M03 | G3.1; green does not resolve policy. |
| T05 | Reference-only off-page diamond such as `665 A`, visible reference context. | **Exclude** | R16 | G2.3; exclusion derives from reference role, not absence of a mark. |
| T06 | Physical operating steam-admission branch `MAA11 AA051`, actuator and bypass connectivity established. | **Include** | R05/R10 | S1.1; operational-bypass condition must be supplied/confirmed, not inferred from "bypass" alone. |
| T07 | `HOS MAC80AA101` is marked; physical field implementation versus control function unresolved. | **Review** | R01/R24/M03 | S1.3; neither HOS code nor blue circle decides scope. |
| T08 | Explicit emergency oil pump, distinct physical pump and essential system duty established. | **Include** | R02/R11/R13 | S2.1 lower pump region; emergency frequency alone is not an exclusion. |
| T09 | `MAX43 AA171` physical hydraulic trip device within printed tripping network, identity/role resolved. | **Include** | R05/R30 | S3.1; local proposal requiring engineer validation. |
| T10 | Large outline around the trip unit, with multiple enclosed symbols and labels but unresolved individual membership. | **Review** for membership; no blanket equipment labels | R15/M02 | S3.1; the outline is not a new equipment asset and does not select every enclosed item. |
| T11 | `MAX13 AT001` operating filter in printed 2 x 100% filter unit; physical identity and role established. | **Include** | R02/R26 | S3.2; independently evaluate AT002 too. |
| T12 | Clearly physical drain-tank/pump package items `MAV91 BB001` and AP041 area, role/identity established. | **Include** | R02/R08/R13 | S4.1; drainage wording is not a blanket exclusion. |
| T13 | Both clean drain pumps, `10LCM21AP001` and `10LCM22AP001`, 2 x 100% and marked body targets. | **Include** each | R02/R08/R14/M01 | S5.2; one representative pump is insufficient. |
| T14 | Clean drain tank `10LCM20BB001` is physically identified but unmarked; no affirmative exclusion or other conflict supplied. | **Include** as baseline suggestion; flag source discrepancy | R02/R23 | S5.4; absence of a mark does not override A2. Final scope still requires review. |
| T15 | Instrument-only root valve at S5 level transmitter, with engineer-confirmed sole maintenance-isolation role and no positive-mark conflict. | **Exclude** | R06 | S5.1 topology plus conditional role confirmation; unmarked alone is not an Exclude label. |
| T16 | Three physically distinct condensate pump trains A/B/C, 3 x 50%, separately identified. | **Include** each | R02/R14 | S6.1; capacity fraction does not justify selecting one only. |
| T17 | Emergency-makeup valve with established physical operating/protection role and adequate identity. | **Include** | R05/R11 | S6.3; do not exclude by "emergency" alone. |
| T18 | `11LCA61CF001` FE and FIT suffixes A/B/C, each established as distinct field element/transmitters. | **Include** each resolved physical device | R03/R14 | S7.3; preserve loop relationships and do not count a software FIC as another field transmitter. |
| T19 | FIC representation positively confirmed as software-only controller for that loop. | **Exclude** | R01 | S7.3 supplies observed FIC/field contrast; physicality confirmation is a required conditional input. Without it -> Review. |
| T20 | PA and DPIT labels both carry `10MAJ31CP001`; physical asset mapping unresolved. | **Review** identity-dependent scope/record mapping | R24/R29 | S8.2; do not create two devices just because two circles exist. |
| T21 | Terminal box `10MAJ31GA003`, marked but independent company VR boundary unresolved. | **Review** | R25 | S8.3; one drawing cannot authorize all terminal boxes. |
| T22 | Actual `10MAJ31AC001` heat-exchanger caption marked; physical cooler identity established. | **Include** | R02/M01 | S8.1; caption-centered mark is valid evidence, unlike a general system heading. |
| T23 | "Inter connecting logic" diamond or its legend example, positively identified by local legend. | **Exclude** as equipment | R01/R16/R17/R31 | S8.5; no installed device is created from the legend. |
| T24 | FI at the ejector vent path, physical instrument identity established, source mark present. | **Include** instrument | R03 | S9.2; minor-vent-valve exclusion does not apply to its physical monitor. |
| T25 | Supplier note says strainer installation unavailable at a specific callout; detector tries to create an item solely from the note, without a shown physical candidate. | **Exclude** note from equipment; create no invented equipment record | R17/R31 | S9.4; if a real shown symbol conflicts with the note, use Review instead. |
| T26 | Clean/dirty oil tanks `10MAV93BB001`/`10MAV94BB001`, physical storage roles established and marked. | **Include** each | R02/R13/R14 | S10.1. |
| T27 | Tank heater physically shown and identified in S10, no affirmative exclusion, but independent embedded-item granularity unresolved. | **Review** separate-asset boundary | R02/R28 | S10.3 versus S2.2/S3.4; do not establish "embedded heater Exclude." |
| T28 | Known S5 pump geometry/function retained but OCR tag deliberately removed in a test fixture. | **Include** scope if identity remains unambiguous; identity/marking review separately | R02/R21 | Synthetic OCR-loss perturbation of S5.2, not an observed tagless drawing label. If association is also removed -> scope Review. |

Tests should store the supplied predicates, rule version, expected status, annotation observation and human-validation state separately. Before evaluation, engineers should validate the proposed labels and test equivalent contexts on new drawings. The three GT samples and ten ST samples used to develop these criteria must not be represented as an untouched held-out test set.

## 17. Final Consolidated Decision Summary

| Outcome | Consolidated policy and limits |
| --- | --- |
| **Include** | Established physical major process equipment, field instruments and meaningful operating/control/protection devices. This includes qualifying equipment in auxiliary, drain, emergency, startup, purification and redundant arrangements. Context and independent-item identity must satisfy the relevant rule. |
| **Exclude** | Positively identified nonphysical logic/signals, reference-only drawing information, and proven minor maintenance/support components under the baseline's qualified exclusions. Do not infer Exclude merely from an unmarked source item. |
| **Review** | Unclear physical identity or installation, disputed instrument-support scope, special relief/protection boundaries, ambiguous controller/contact labels, unresolved duplicate-device representations, uncertain box/driver/embedded-item scope, and substantive policy/evidence conflicts. |
| **Marking** | Separate from selection: map final verified Include items to readable resolved targets, handle grouped observations explicitly, preserve source coordinates and never infer outcome from color without an authorized legend. |

The consolidated draft contains **31 equipment-selection/evaluation rules and 5 marking rules**, with **30 new or modified proposal entries** and six retained baseline entries. It preserves all original equipment-selection categories and the original policy owner. It does not certify the Copilot proposal, annotation completeness, or these proposed labels as approved company ground truth.

### Completion audit

| Mandatory check | Result |
| --- | --- |
| 1. Complete original criteria read | Completed from Drive and direct project baseline; whitespace-normalized content agrees. |
| 2. Complete Copilot criteria read | Completed, including framework, detailed proposals, annotation quality, open items and appendices. |
| 3. GT/ST inventories inspected | Completed: GT 89 PDFs; ST 50 PDFs; structures and exceptions documented. |
| 4. Original/annotated pairs identified | Completed; exact selected filename/path conventions recorded; GT combined-page exception handled. |
| 5. Three random valid GT pairs | Completed using frozen sorted list and seed 20261026; sample positions 8, 15, 9. |
| 6. Both GT versions compared | Completed for all three single-page pairs, including complete pages, enlarged regions and title blocks. |
| 7. Ten complex ST pairs selected | Completed through actual annotation survey, D/F/E assessment and document/subsystem diversity; all ten are different document identifiers. |
| 8. Both ST versions compared | Completed for all ten, with orientation normalization, complete pages, enlarged regions and title blocks. |
| 9. Actual markings visually examined | Completed; raster views and paired detail crops used, not text-only interpretation. |
| 10. GT versus Copilot assessed | Completed rule by rule in Section 11.5. |
| 11. ST rules/exceptions investigated | Completed in Sections 8/12/14; local evidence limits retained. |
| 12. Valid original content preserved | Completed; all A sections mapped in Section 14.1, no baseline deletion. |
| 13. Meaningful changes/conflicts documented | Completed through master IDs, evidence records and source comparison. |
| 14. Engineering validation identified | Completed in Section 15, including weak/local evidence and conflicting examples. |
| 15. Complete consolidated criteria supplied | Completed; baseline and refinements are integrated, not merely appended changes. |
| 16. Rule/explanation/test/sequence consistency | Checked during final document validation; conditional inputs and Review paths distinguish proposed labels from observations. |
| 17. Markdown/content verification | Checked for all 17 required sections, unique master IDs, complete selected-pair locators, valid tables/fences and readable UTF-8. Delivery readback is separately verified when the final file is saved to Drive. |

**The 13 drawing-pair comparisons are complete. Engineering validation remains required.** The principal unresolved matters are GT instrument-support selection, annotation colors/completeness, control-label physical identity, and independent asset granularity. These must be resolved before treating the proposed refinements or regression expectations as production policy.
