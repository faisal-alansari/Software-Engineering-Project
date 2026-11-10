# AI-Assisted P&ID Equipment Scope Identification and Annotation System

## 1. Project Title and Team Information

**Project Title:** AI-Assisted P&ID Equipment Scope Identification and Annotation System  
**Student Name:** Faisal Alansari  
**Student ID:** 26021259  
**Project Type:** Individual Project

## 2. Problem Definition

Our company is currently working on a Virtual Reality (VR) project where equipment shown on Piping and Instrumentation Diagrams (P&IDs) can be linked to VR images of the corresponding physical equipment at the plant. However, it is not necessary or cost-effective to link every equipment item shown on the P&IDs. Only selected equipment that is important, primary, or related to the main process should be included according to defined project and domain criteria.

Our department is responsible for preparing this equipment scope. The engineers review the P&IDs, identify the relevant equipment and its KKS/tag number, decide which items should be included in the VR scope, and mark the selected equipment on the drawings. KKS is an identification system used to give each piece of plant equipment a unique code. In this proposal, "KKS/tag" means the identification number written next to the equipment on the drawing. The marked P&IDs are then sent to the external company responsible for the actual VR linking, which is outside the scope of this project.

Currently, this work is done manually. For each drawing, an engineer looks through the scanned P&ID, finds the equipment symbols, reads the KKS/tag numbers, checks each item against the equipment-selection criteria, marks the selected items, and then checks the final drawing again. The drawings can be opened and marked with normal document tools, but these tools do not find the equipment, read the tags, or decide which items belong in the VR scope. This part depends completely on the engineer's time and attention.

Based on direct observation of this work in our department, reviewing one P&ID takes about 10 minutes on average. Simple drawings take less time, and complex drawings with many items take more. This does not sound like much for one drawing, but the project includes thousands of P&IDs, and the review continues until the VR project is completed. For example, 1,000 drawings at about 10 minutes each already need around 167 hours of manual review.

The main limitation of the current approach is that it does not scale well. The same repetitive check is done on every drawing, and engineers spend a lot of time on clear cases instead of the cases that really need their judgment. When the same check is repeated across many drawings, it can also be difficult to keep every decision consistent, especially for items whose role depends on the process context. If the process is not improved, preparing the VR scope will continue to take a large amount of engineering time, and the work may take longer to complete.

AI is relevant here because the inputs are scanned engineering drawings. The equipment symbols and KKS/tag text are only part of an image, so normal software cannot directly read which symbol is a pump or which text belongs to which valve. However, this is also a software engineering problem, not only an AI problem. A useful solution needs file upload and processing, a multi-user workflow with separate sessions, job tracking, structured storage of results, human review and corrections, annotation of the drawings, testing, reproducible deployment, and monitoring and lifecycle management. The AI model is only one part of the complete system.

**Problem Statement:** Selecting and marking equipment for the VR scope currently requires manual review of thousands of scanned P&IDs, at about 10 minutes per drawing. This creates a large amount of repetitive engineering work that is slow, difficult to scale, and hard to keep fully consistent.

## 3. Objectives and Expected Outcomes



### Main Objective

The main objective of this project is to design and develop an AI-assisted software system that analyzes scanned P&ID drawings and suggests which equipment should be included in the VR scope, based on the equipment-selection criteria. The system should reduce repetitive manual review while keeping the user in control of the final decisions, especially for uncertain or difficult cases.

### Specific Objectives

Each objective has a measurable outcome. The same measures are used in the Testing Strategy (Section 8) and the Success Criteria (Section 13).

1. **Equipment detection and scope classification**
  Develop a system that detects equipment in scanned P&IDs and gives each detected item an initial system status of Include, Exclude, or Review. The decision follows equipment-selection criteria provided by the department and validated by domain experts before final evaluation. The system is not expected to classify every item correctly.  
   *Measured by:* correctly assisted equipment cases on the held-out evaluation set (initial target: at least 60%, defined in Section 8), false Include rate, false Exclude rate, Review rate, and equipment detection precision and recall.
2. **KKS/tag extraction and association, where feasible**
  Where feasible, extract KKS/tag numbers using OCR (Optical Character Recognition) and associate each tag with the correct detected equipment, so that the equipment carries its KKS/tag in the system output. This is not required for the minimum prototype, because it depends on OCR and tag-association performance.  
   *Measured by:* OCR/KKS accuracy and tag-to-equipment association accuracy on the evaluation set. The final thresholds will be set after baseline testing.
3. **Safe handling of uncertainty and human review**
  When the system cannot make a confident decision, it assigns Review instead of forcing an unsupported Include or Exclude decision. Review only shows where the system is uncertain. It does not mean that users can only check Review items. Every initial system status stays editable, and the user can change Include to Exclude, Exclude to Include, and Review to Include or Exclude.  
   *Measured by:* Review rate, false Include rate, false Exclude rate, and failed AI processing giving a controlled error or Review instead of a system crash.
4. **Structured results and verified outputs**
  Keep structured information for all detected equipment, not only the selected items. Where available, this includes the equipment type/ID, bounding box/location, KKS/tag, initial system status, final user-confirmed status, confidence/review information, and corrections. Every status change must also update the P&ID annotation.  
   *Measured by:* 100% of predefined status-update tests and 100% of predefined annotation-synchronization tests passing, and only verified Include items appearing in the final annotated P&ID.
5. **Reproducible local multi-user web application**
  Develop a reproducible local multi-user web application that supports background AI processing and keeps the files, jobs, and results of concurrent users separate.  
   *Measured by:* approximately 5–6 simultaneous prototype users, 0 cross-session file/job/result mix-ups, normal non-AI web/API actions responding in under 3 seconds under the expected demo load, background AI jobs not blocking normal use, and a setup that can be reproduced from the README and the dependency/configuration files.



### Minimum Prototype

The minimum successful prototype should:

- accept one clear and simple scanned P&ID,
- detect the equipment,
- apply the equipment-selection criteria,
- assign Include, Exclude, or Review to each detected item, with uncertain cases sent to Review,
- produce a structured output, such as a CSV file.

KKS extraction, final P&ID annotation, and the multi-user web workflow are not required for the minimum prototype. They are part of the full expected system.

### Expected Final Product

By the end of the semester, the expected final product is a working local prototype that can process scanned P&IDs, suggest an initial status for each detected item, let the user review and correct the results, and return the original P&ID with the verified equipment markings. The final project should aim to include:

- a local web interface,
- a backend/API (FastAPI is proposed),
- a local database (PostgreSQL is proposed) and local file storage for the structured results,
- local AI integration for equipment detection, and for OCR/KKS extraction where feasible,
- background processing for long AI jobs, with support for multiple files,
- a user review and override workflow,
- final annotation generation,
- automated tests and evaluation results,
- monitoring logs,
- a README with setup instructions, plus dependency and configuration files,
- technical and project documentation.

Optional AI components, such as a local Vision-Language Model (VLM) or topology analysis, will only be added if experiments show that they are useful.

## 4. Target Users and Use Case

The idea for this system comes from a real company need, but it is being built as a semester prototype. So there are two contexts in this proposal: the intended real-world use, and the semester prototype.

### Primary Users

The intended real-world users are department engineers who review P&IDs and prepare the equipment scope for the VR project. They would use the system to process P&IDs, check the detected equipment and KKS/tag associations, and confirm or change the status of each item.

During the semester project, approximately 5–6 classmates will act as prototype users to test the multi-user workflow. They are test users. They are not acting as company engineers or domain experts, and their changes are only used for workflow, usability, and concurrency testing. They are not used as engineering reference labels.

### Secondary Users

In the real-world workflow, senior engineers and managers in the department may also be stakeholders. They may check the results, see which items are marked Include, Exclude, or Review, and change decisions when more engineering knowledge is needed. This is only part of the intended real-world workflow. The semester prototype does not have separate roles or permissions for them.

For the prototype, I act as the system operator who runs, configures, and maintains the application.

The external company responsible for the VR implementation is not a user of this software. In the real-world workflow, it would only receive the final verified annotated P&IDs. It will not have access to the internal application, database, AI results, or review history.

### User Needs

Users need the system to:

- detect the equipment on the drawing and suggest an initial Include, Exclude, or Review status for each item, based on the equipment-selection criteria,
- show the KKS/tag of each item where it can be extracted,
- show clearly which status is the system's suggestion and which status has been confirmed by the user,
- allow any status to be changed, not only the items marked Review,
- keep the stored results and the marked drawing in sync,
- produce the final verified annotated P&ID.

In general, the criteria include physical equipment that has an important role in the main process, operation, monitoring, or control. Secondary maintenance components, minor drain or bypass arrangements, instrument isolation valves, and non-physical control-system elements are generally excluded. Items whose importance depends on the process context should be sent to Review.

### System Usage

In the real-world context, engineers would use the system inside the company network during the ongoing P&ID review work for the VR project. For this semester project, the prototype runs locally on my MacBook. It is used through a web browser over a local network during supervised testing sessions and the final demonstration, and I will provide the P&IDs used in the demonstration.

The user opens the website and uploads one or more scanned P&ID PDF or image files. No account or name is needed. The system processes the files in the background, detects equipment, extracts KKS/tag information where feasible, applies the equipment-selection criteria, and gives each item an initial system status of Include, Exclude, or Review.

The user then reviews the result in a working preview of the drawing, where any item can be inspected and changed. Each change updates both the stored result and the preview annotation. When no Review items are left, the user approves the drawing, and only its verified Include items are marked on the exported P&ID (Section 7).

### Use-Case Flow

```text
User opens the web application (anonymous browser session)
        ↓
User uploads scanned P&ID file(s)
        ↓
Backend stores the files and creates a processing job
        ↓
Background worker runs the AI pipeline
        ↓
Equipment is detected; KKS/tags are extracted and associated where feasible
        ↓
Confidence check, deterministic rules, and optional contextual AI
give an initial Include / Exclude / Review status
        ↓
Results are stored and shown to the user
        ↓
User reviews all items and changes any status if needed
        ↓
Stored data and preview annotation are updated
        ↓
All Review items are resolved and the user approves the drawing (verified)
        ↓
Final annotated P&ID is exported with verified Include items only
        ↓
Real-world workflow only: the verified P&ID is given to the external VR company
```



## 5. Why Use AI?

AI is needed in this project because the system has to understand scanned engineering drawings. The equipment symbols, lines, and KKS/tag text are only part of an image. Computer vision can detect the equipment symbols, and OCR can read the KKS/tag text. A simple rule-based image method, such as matching every symbol against a fixed template, would not be reliable enough. Scanned drawings have noise, different scan quality, different symbol sizes, and small differences in drawing style, so fixed templates break easily.

Many parts of the problem do not need AI. Once the equipment type is known, deterministic rules can handle the clear cases. For example, the equipment-selection criteria say that pumps and tanks are normally included, and instrument isolation valves are normally excluded. Normal software will also handle file upload, browser sessions, job handling, data storage, the Include/Exclude/Review statuses, user corrections, approval, and the drawing annotation.

The difficult part is when the decision depends on context. A valve, for example, may be part of the main process, used only for instrument isolation, or used for maintenance. The symbol alone may not be enough to decide. For these cases, a VLM, which can look at part of the drawing together with text instructions, or another context-aware method may help, but only if experiments show that it improves the result. Process-connectivity (topology) methods may also be tested if knowing how the equipment is connected improves the Include/Exclude decision. Both are optional.

Several existing models are being considered, such as pretrained P&ID symbol detectors, PaddleOCR for text, and possibly a locally run VLM. No final combination has been selected yet. Section 6 explains the candidates and how they will be compared. The goal is a practical balance between accuracy, processing time, and complexity, not simply using the most advanced model.

AI also has limitations. P&ID symbols follow common conventions, but performance can still drop with poor scan quality, crowded regions, small or overlapping KKS/tag text, symbol variations, and different drawing conventions. A pretrained model may also not include every equipment type used in company drawings. For these reasons, the AI output is treated as a suggestion, and uncertain cases are sent to Review instead of forcing an automatic decision.

## 6. AI Component and Technical Approach

The system will use a modular pipeline made from existing pretrained models together with normal software. No model is developed from scratch. The exact models have not been selected yet, because the candidates will first be tested on representative P&IDs.

Three terms are used for three different things in this proposal:

- **Equipment-selection criteria:** the department's criteria for what belongs in the VR scope.
- **Deterministic rules:** the clear parts of these criteria, written as normal code.
- **Marking rules:** how a verified Include item is marked on the drawing, in the style required by the department.



### High-Level Architecture

```text
Browser / Web UI (anonymous browser session)
        ↕  HTTP API
FastAPI backend (proposed)
        ↕
PostgreSQL (sessions, jobs, results, metadata) + local file storage (P&ID files)
        ↕
Background job worker
        ↕
AI pipeline (local models)
```

The browser never talks to the AI models directly. When a user uploads a file, the backend saves it in a local data folder, records a new job in the database, and responds right away. A background worker then picks up the job and runs the AI pipeline. The AI components run locally as Python model components on the same machine. If a local VLM is used, the worker can call it as a local model service on the same machine, so no data leaves the laptop. The worker stores the results in the database, and the web interface checks the job status until the results are ready. The exact worker/job-queue technology will be chosen after runtime testing. A simple local mechanism is preferred over adding extra services that are not needed.

### AI Pipeline

```text
P&ID PDF / image
        ↓
Preprocessing and page rendering
        ↓
Equipment detection
        ↓
OCR / KKS extraction (where feasible)
        ↓
Tag-to-equipment association (where feasible)
        ↓
Confidence check  →  low-confidence or uncertain items go to Review
        ↓
Deterministic rules handle the clear cases
        ↓
Optional contextual AI / VLM (only if experiments show context is needed and useful)
        ↓
Initial system status: Include / Exclude / Review
        ↓
Results stored → user review and corrections → annotation updated → final verified P&ID
```

**Equipment detection.** A pretrained detector receives a rendered page or image tile and returns the class, bounding box, and confidence score of each detected item. Candidates include an RF-DETR-based P&ID symbol detector, or a suitable YOLO-based or other P&ID-specific detector. All of them remain candidates until they are tested. Before comparing accuracy, each candidate is first checked for class coverage against the equipment-selection criteria. This matters because the RF-DETR P&ID detector checked for this proposal mainly covers valves, instruments, and piping components, and does not include classes such as pumps, tanks, vessels, or heaters, which are important Include categories in this project. The detectors will be compared using:

1. required class coverage,
2. detection precision and recall,
3. performance on representative P&IDs,
4. runtime,
5. local resource requirements,
6. reliability,
7. implementation complexity.

If one pretrained detector does not cover all the required classes, another detector can be evaluated, or suitable pretrained detectors can be combined if this is justified. Limited fine-tuning will only be considered if experiments show that it is necessary and feasible. It is an optional fallback, not part of the main plan.

**OCR and KKS/tag extraction (where feasible).** A pretrained OCR system such as PaddleOCR will read the drawing or selected text regions and return the text, its location, and a confidence score. A simple KKS parser may be used if the company's KKS conventions support it, but the KKS alone will not be used to decide the equipment type or the VR scope.

**Tag-to-equipment association (where feasible).** The software will first use simple geometric information, such as distance, relative position, and tag orientation. More complex methods will only be tested if this is not accurate enough.

**Deterministic rules and optional contextual AI.** After the confidence check, deterministic rules handle the clear cases. If an item's decision depends on process context, a local VLM may receive a cropped region around the item, nearby information, and the relevant criteria, and suggest the likely function of the item. Topology or connectivity methods from P&ID research, such as Relationformer or DTRT, may also be evaluated if knowing how the equipment is connected clearly improves the result. The VLM and topology analysis are both optional research candidates, and they will only be used if experiments show that they improve the real task. The AI never creates new rules or criteria.

**Annotation.** Adding and removing marks on the drawing does not need AI. Once the final status and location of an item are known, normal software such as PyMuPDF or OpenCV will update the annotation.

**Data and knowledge required.** The system needs the equipment-selection criteria, representative P&IDs, the company's KKS/tag conventions where applicable, and reference-labeled examples for evaluation (Section 8).

**If the AI output is wrong.** Low-confidence or uncertain results become Review, and other wrong results can still be corrected by the user (Section 7). If an AI component fails, the job ends with a controlled error or Review instead of crashing the application.

**Main limitations.** The main technical limitations are limited detector class coverage, OCR errors on small or overlapping text, ambiguous tag association, crowded regions, wrong contextual interpretation, and the extra runtime and memory needed by larger models. Another important limitation is missed detections. The system can only automatically classify equipment that has been detected. During final verification, the user must also inspect the drawing for missed equipment. Missed items are handled manually, and detection recall is measured on the labeled evaluation set. Adding missed bounding boxes manually in the interface may be considered as future work.

## 7. Deployment Strategy

The system will be deployed as a local prototype. The whole system will run on my existing MacBook Pro (Apple M4 Max, 36 GB unified memory), which acts as the host machine. Other devices are only clients and open the website through a web browser over a local network. The system is not deployed publicly, and no cloud deployment is required. During testing and the final demonstration, approximately 5–6 classmates will use it at the same time under my supervision.

The backend is currently proposed to use FastAPI, and PostgreSQL is proposed for the database. Both will run locally on the MacBook. The frontend will communicate with the backend through API endpoints for uploading P&ID files, starting processing jobs, checking job status, retrieving results, changing equipment statuses, and approving and exporting a drawing. Uploaded P&IDs and generated files will be stored in a local data directory, and the database will store their file paths and metadata, together with the sessions, jobs, detected equipment, statuses, and corrections. This avoids storing large PDF files directly inside PostgreSQL.

The prototype does not use user accounts. Each browser session receives an anonymous session ID. Uploads, processing jobs, and results are linked to that session, so the files and results of simultaneous prototype users stay separate without collecting names, usernames, or passwords.

The AI components will also run locally, and they are only called by the background worker (Section 6). Long PDF and AI processing tasks will run as background jobs, so one user's processing does not block other users from using the system.

### Environments

The project uses three environments on the same laptop:

- **Development:** coding, debugging, AI experiments, and integration.
- **Testing:** automated tests, system tests, AI evaluation, concurrency tests, and performance tests.
- **Production/Demo:** a stable tagged version with a fixed configuration, used for the final demonstration.

Because all three run on one laptop, they are kept apart using separate configuration (`.env`) files, separate PostgreSQL databases, and separate local data directories. The demo runs from a stable Git tag, so experiments in development do not affect it.

### Scalability, Reliability, and Future Use

For the prototype, scalability is handled in a simple way. Background jobs keep long AI processing away from the normal web/API actions. The safe number of parallel AI jobs will be decided after runtime testing, and extra jobs wait in a queue instead of overloading the laptop. If a job fails, the error is recorded and shown to the user, and the rest of the application keeps running. A larger real deployment would need stronger internal hardware or additional workers.

If the company decides to use the system in the future, the same general architecture could run on an internal company machine or server instead of my laptop. This is not part of the semester project and is not implemented.

### Resources and Cost

The project uses my existing MacBook Pro and open-source models and software where possible. No paid cloud infrastructure and no paid external AI API are required. The main practical cost is development time, plus the time of engineers or domain experts for reference labeling and checking results.

### AI Governance

The AI components in this project will be used as **decision-support tools, not autonomous decision-makers**. As the project owner, I am responsible for the development, configuration, testing, integration, and maintenance of the system. In the real-world workflow, department engineers remain responsible for the **final engineering decisions**. The equipment-selection criteria are provided by the department and must be validated by domain experts before final evaluation. The AI may help with equipment detection, KKS/tag extraction, contextual interpretation, and applying the criteria, but it must not create new rules or replace engineering judgment.

**Review and human oversight.** The system gives every detected item an initial system status of Include, Exclude, or Review. Review means that the system is not confident enough to make an automatic Include/Exclude decision, so a human decision is needed. This happens, for example, when detection confidence is low, the OCR/KKS result is unclear, the tag association is ambiguous, the symbol is low-confidence or unrecognized, the scan quality is poor, AI components disagree, the process context is unclear, or the item is in a crowded region. Review is triggered by system uncertainty, but human oversight covers the whole result. The user can inspect every detected item and change any status, including items first marked Include or Exclude.

**Verified result.** A drawing becomes verified through these steps:

1. The system produces initial Include, Exclude, and Review statuses.
2. The user can inspect and change any item.
3. Every unresolved Review item must be changed to Include or Exclude before approval.
4. The user approves the drawing after reviewing the result, including a visual check for equipment that the system may have missed.
5. An approved drawing is considered verified.
6. Only verified Include items appear in the exported annotated P&ID.

Review items can appear in the working preview during review, but Review is never a final status in the verified export.

During prototype testing, approval only represents completion of the software review workflow; it does not represent formal engineering approval. In real company use, final engineering verification would be performed by the appropriate department engineers.

**Identifying AI-generated content.** The initial system status is stored separately from the final user-confirmed status, and the interface clearly shows which status is the system's suggestion and which one has been confirmed by the user.

**Model and configuration changes.** Changes to models, prompts, thresholds, preprocessing settings, or deterministic rules are versioned and tested before they are adopted (Section 9).

**Data sent to external AI services.** The project follows a **local-first data policy**. Confidential company P&IDs and engineering data are never sent to external AI services. If a VLM or large language model (LLM) processes confidential information, it must run locally. Only public or non-confidential data may be sent to an external AI service, and only if experiments ever require it (see Section 11).

## 8. Testing Strategy

The system will be tested at different levels, so that both the normal software and the AI components are checked. Automated software tests will be written with pytest where practical. Where useful, AI outputs will be mocked, so the normal software logic can be tested independently from model quality.

### Unit Testing

The main components to be tested are:

- **File upload and validation:** supported PDF/image files are accepted, and invalid or corrupted files are rejected with a clear message.
- **Preprocessing and page rendering:** P&ID pages are converted correctly for AI processing.
- **AI output processing:** equipment classes, bounding boxes, confidence scores, and OCR results are converted correctly into the internal format.
- **KKS/tag processing and tag association (where implemented):** KKS parsing, missing or unreadable text, and the geometric matching logic.
- **Deterministic rules:** each rule returns the expected Include, Exclude, or Review status.
- **Status updates:** all four changes work (Include → Exclude, Exclude → Include, Review → Include, Review → Exclude), the new status is saved, and the initial system status is kept.
- **Approval and export:** a drawing cannot be approved while Review items remain, and the export only contains verified Include items.
- **Annotation logic:** an Include status adds the mark, and changing it to Exclude removes the mark.
- **Database operations:** creating, reading, and updating session records, uploaded-file records, processing jobs, equipment records, and review results.



### Integration Testing

- **Frontend and backend:** uploading files, starting jobs, checking job status, retrieving results, changing statuses, and approving and exporting a drawing. The tests also check that useful error messages are shown when a request fails.
- **Backend and database:** files, jobs, results, status changes, and corrections are stored and retrieved correctly, and each record stays linked to the correct browser session.
- **Backend and AI components:** the AI receives the correct input, the backend reads the AI output correctly, invalid or missing AI results are handled safely, low-confidence results go to Review, and the failure of one AI component does not crash the application.



### System Testing

System testing checks the complete workflow from the user's point of view, from upload to the final verified annotated P&ID (Section 6), using representative P&IDs with different quality and complexity. The tests check that:

- the complete workflow can be finished,
- results are stored and displayed correctly,
- each file stays connected to the correct session and job,
- any status can be changed, and each change updates both the database and the annotation,
- failed processing steps are handled safely,
- only verified Include items appear in the final annotated P&ID.

The multi-user test will be done in a practical way. Several classmates will use the system at the same time during a supervised session, and a simple load/concurrency script will be used where useful to repeat the test with approximately 5–6 simultaneous sessions.

### AI-Specific Testing

**Evaluation dataset.** The initial evaluation is expected to use approximately 40–50 P&IDs, with more drawings added if suitable data is available. The approximate number of labeled equipment items will also be recorded. The reference labels should come from appropriate engineering/domain validation where available, using the equipment-selection criteria. Corrections made by classmates during testing or the demonstration are not used as reference labels. If company P&IDs are used, they stay local on the project machine. If company P&IDs are not available for a particular experiment, public or non-confidential P&IDs may be used, but those results will not be presented as company performance.

To keep the evaluation fair, the drawings will be split. Part of the evaluation material is used for baseline testing and for tuning thresholds, and a separate held-out subset is used for the final reported performance. Thresholds are not tuned and reported on the same drawings.

**Correctly assisted equipment cases.** A correctly assisted equipment case is a reference-labeled equipment item for which the system's initial status is the correct Include or Exclude decision. Items sent to Review, and equipment missed by the detector, are not counted as correctly assisted. The initial overall prototype target is at least 60% correctly assisted equipment cases on the held-out evaluation set. The false Include rate, false Exclude rate, and Review rate are calculated over the same reference-labeled items and reported separately next to it, so the target cannot be reached by sending everything to Review.

The 60% is not a published benchmark or a guaranteed company result. It is a practical starting target. For example, if 100 equipment decisions are evaluated and around 60 are handled correctly by the system, a meaningful part of the repetitive manual work is already removed, while the remaining difficult cases can still be handled by the user. Across a large collection of P&IDs, this could already reduce a lot of manual work.

**Other AI metrics.** Depending on the final components, the following are also measured on the evaluation set: equipment detection precision and recall, OCR/KKS accuracy, and tag-to-equipment association accuracy. Their exact thresholds will be set after baseline testing, because reliable thresholds cannot be defined before testing the models on the real type and quality of drawings.

**AI failure cases.** The following cases will also be tested:

- **Incorrect AI outputs:** wrong detections or classifications can be corrected by the user.
- **Unexpected input:** poor-quality scans, rotated pages, corrupted or unsupported files, unclear text, and unusual symbols.
- **Hallucinations:** if a VLM/LLM is used, it must not invent equipment, KKS tags, connections, or rules that are not supported by the P&ID.
- **Poor-quality outputs:** low-confidence or unclear results go to Review instead of being treated as correct.
- **Inappropriate outputs:** if a generative model is used, its output must stay within the equipment task and the equipment-selection criteria.
- **Edge cases:** crowded regions, overlapping text, small symbols, unusual layouts, and disagreement between AI components.
- **Prompt injection:** if a VLM/LLM is used, text inside an uploaded P&ID must not be able to change the model's task or override the system instructions.



### Performance Testing

Performance tests will run on the same MacBook Pro that hosts the final system. They measure:

- **Response time:** normal non-AI actions, such as checking job status, retrieving results, and changing a status.
- **AI processing time:** total processing time and time per P&ID page.
- **Simultaneous users and concurrent jobs:** approximately 5–6 simultaneous sessions uploading and processing P&IDs.
- **API throughput:** successful and failed API requests handled over time during the multi-user test.
- **Resource consumption:** CPU, GPU, and memory usage during AI processing.
- **Background jobs:** long AI jobs should not block other users.
- **Behaviour under load:** when the safe number of parallel AI jobs is reached, extra jobs wait in the queue instead of crashing the application.

The safe number of parallel AI jobs and realistic AI processing-time targets will be decided after runtime testing with the selected models.

### Measurable Test Criteria

This table is the main list of pass/fail targets for the project. Section 13 uses the same targets.


| Test Area                                      | Target                                                                                         |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Correctly assisted equipment cases             | At least 60% on the held-out evaluation set (initial target, defined above)                    |
| False Include, false Exclude, and Review rates | Reported separately next to the 60%; limits set after baseline testing                         |
| AI component accuracy                          | Detection, OCR/KKS, and tag-association thresholds set after baseline testing                  |
| Status updates                                 | 100% of predefined status-update tests pass                                                    |
| Annotation synchronization                     | 100% of predefined annotation-synchronization tests pass                                       |
| Final output                                   | In predefined end-to-end tests, only verified Include items appear in the final annotated P&ID |
| Session separation                             | 0 cross-session file/job/result mix-ups                                                        |
| Multi-user operation                           | Approximately 5–6 simultaneous prototype users can complete the upload-to-review workflow      |
| Normal non-AI actions                          | <3 seconds under the expected demo load                                                        |
| Background processing                          | Long AI jobs do not block normal web/API actions                                               |
| Failure handling                               | Failed AI processing gives a controlled error or Review instead of a system crash              |
| Reproducibility                                | The system can be set up from the README and the dependency/configuration files                |
| Resource usage                                 | CPU, GPU, memory, and processing time per page are recorded                                    |




## 9. MLOps

The MLOps approach for this project will be practical and lightweight. The goal is to keep the AI-enabled system maintainable, reproducible, and safe to update after deployment. Because the project uses existing pretrained models, the main focus is on managing model versions, configuration, evaluation data, experiments, and software changes in a controlled way.

### Versioning

- **Source code:** Git is used for the frontend, backend, preprocessing, deterministic rules, AI integration, database code, and annotation functions. Stable working versions are marked with Git tags, so an earlier version can be restored if a later change causes a problem.
- **Configuration:** settings that affect the results, such as confidence thresholds, OCR settings, preprocessing parameters, and selected model names, are stored in versioned configuration files instead of being hidden inside the code. This makes it clear which settings were used for each experiment or release.
- **Deterministic rules:** the rules are versioned like code, so it is always clear which version of the criteria produced a result.
- **Prompts:** if a local VLM is used, its prompts are stored and versioned. A changed prompt gets a new version, so its results can be compared with the previous one.
- **Evaluation data:** company P&IDs are not stored in the Git repository. Instead, evaluation sets get clear versions such as `eval_set_v1` and `eval_set_v2`, with a small manifest that records which drawings and labels belong to each version, and which drawings are in the tuning part or the held-out part. If limited fine-tuning is ever used, its training data will be versioned in the same way.
- **Models:** each AI model is identified by its exact model name, checkpoint, or revision where possible, because different detectors, OCR models, and possibly a VLM will be compared.



### Reproducibility

Another person should be able to receive the project, follow the documentation, and run the same system without having to guess how the environment was created. The project will include:

- a `README` that explains how to set up the database, get the required model versions, start the system, and run the tests,
- a fixed Python and dependency setup, such as `pyproject.toml` with a lock file, or `environment.yml`,
- an `.env.example` file that documents the required environment variables without storing passwords or other sensitive values,
- the configuration files for each environment (Section 7).

If containerisation becomes useful, Docker may be used for parts of the setup, such as the database. It will only be used if it gives a real benefit to reproducibility and does not only add complexity. The AI components will run directly on macOS, because Docker containers on a Mac normally cannot use the Mac's GPU.

### Model and AI Updates

A new model will never be swapped in directly. It is first treated as a candidate and tested with the same evaluation process as the current version, using the metrics in Section 8 together with processing time, memory usage, and local deployment feasibility. The same process applies when prompts, thresholds, or preprocessing settings are changed.

If the monitoring signals in Section 10 show that performance is getting worse, the cause is investigated first, and any fix is tested as a candidate in the same way. A change is only accepted if testing shows that it improves the system or fixes the problem without causing unacceptable new errors.

The project does not depend on an external AI API, because the main AI components run locally. If a model library or interface changes, the integration will be updated and tested before the new version is used.

The project also does not use a traditional LLM knowledge base. The equipment-selection criteria act as the main domain knowledge of the system. If these criteria change, a new version of the deterministic rules is created, and regression tests are run before it is used. The AI must follow the criteria and must not create new rules.

Before an important update is released, it is first tested in the development environment and then in the testing environment, using the software, integration, system, AI-specific, and performance tests. Only then is it tagged as the new production/demo version. The previous Git tag, model checkpoint, and configuration are kept, so the system can be rolled back if a problem appears.

### Experiment Tracking

Several AI experiments are expected, because different pretrained models and settings need to be compared before the final pipeline is selected. Each important experiment will record:

- what was changed and why,
- the Git commit used,
- the AI model and model version,
- the evaluation-set version,
- preprocessing settings, configuration, and confidence thresholds,
- the prompt version, if a VLM is used,
- the evaluation results,
- processing time and resource usage,
- a short conclusion about whether the change improved the system.

A local MLflow setup may be used to keep these results organized. If the full MLflow setup is not needed, the same information can be kept in a structured local experiment log, such as JSON or CSV files. The goal is that every important result can be traced back to the exact code, model, data, and configuration that produced it.

## 10. Monitoring and Evaluation

Monitoring will be kept simple and local, which suits a student prototype. It uses logs and records stored on the host laptop instead of a complex monitoring platform. It looks at two questions: how the system behaves while it is being used, and whether the AI quality is changing over time.

### What Is Monitored During Use

During testing and demo sessions, the system records values that it can actually observe:

- **System performance:** response time of normal actions, AI processing time per page, job waiting time, active and completed job counts, processing throughput (jobs completed over time), and the number of active sessions.
- **Errors and availability:** failed jobs, API and database errors, and whether the application stays available during testing and demo sessions.
- **Resource usage:** CPU, GPU, and memory usage on the host laptop.
- **AI output signals:** Review rate, low-confidence rate, correction rate (how often users change the initial system status), and the number of Include, Exclude, and Review results.
- **Input quality:** invalid or corrupted files, low resolution or poor scan quality, rotated pages, and missing KKS/tag text, where these can be detected.

For each processing job, the system stores the start and end time, the model and configuration version, the number of detected items, the number of Include, Exclude, and Review results, confidence values, errors, resource usage where useful, corrections, and the final verified statuses.

The 3-second target only applies to normal non-AI actions, so that the interface stays responsive. AI processing time is measured separately, because it runs in the background.

### Evaluation-Set Metrics

Some metrics need reference labels, so the system cannot know them during normal use. Correctly assisted equipment cases, detection precision and recall, OCR/KKS accuracy, and tag-to-equipment association accuracy are therefore measured on the labeled evaluation set (Section 8). They are measured again after every model, prompt, threshold, or preprocessing change.

### Data and Model Monitoring

New drawings may have different drawing styles, symbols, scan quality, or conventions. This kind of change in the input data (data drift) can affect AI performance even when the model has not changed. Possible warning signs are:

- more Review or low-confidence results,
- more corrections of the initial system status,
- large changes in the share of Include, Exclude, and Review results,
- more failed jobs or input-quality problems,
- lower results when the evaluation set is measured again.

During the semester, corrections come from classmates, so the correction-based signals are only used to check the workflow. They are not used as ground truth for AI quality.

When these signs appear, the cause is investigated. It may come from the model, preprocessing, OCR, confidence thresholds, drawing quality, or a new type of P&ID. Any fix follows the update process in Section 9. If a VLM or LLM is used, its output is also checked for invented equipment, KKS numbers, connections, or rules.

The bias concern in this project is mainly about performance differences across technical input types, not demographic groups. The results are therefore compared across equipment types, drawing styles or sources, and scan quality, to see whether the system works much worse for some categories.

### Evaluation Criteria

The main pass/fail targets are in the Measurable Test Criteria table (Section 8). During use, the following operational targets apply:


| Metric                                                | Target                                                                                             |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Normal non-AI response time                           | <3 seconds under the expected demo load                                                            |
| Simultaneous users                                    | Approximately 5–6 prototype users                                                                  |
| Cross-session mix-ups                                 | 0                                                                                                  |
| Failed AI jobs                                        | Every failure is logged and ends in a controlled error or Review, without crashing the application |
| Review rate, low-confidence rate, and correction rate | Monitored, and investigated if they increase                                                       |
| AI processing time and resource usage                 | Recorded; targets set after runtime testing                                                        |
| Label-based AI metrics                                | Measured again on the evaluation set after each model or configuration change                      |


These targets are meant to be realistic for a student prototype. AI-specific thresholds will only be finalized after testing the selected models on representative P&IDs, instead of using published benchmark accuracy as the expected company performance.

## 11. Privacy and Responsible AI



### Privacy

The system does not need any personal information from its users. The prototype has no user accounts, usernames, passwords, employee IDs, or names. Each browser session only receives an anonymous session ID, which is used to keep files, jobs, and results separate.

The P&IDs may contain confidential engineering information, so the main privacy concern in this project is confidentiality rather than personal data. This is handled mainly through local processing and controlled data use:

- **Where the data is stored:** all project data, including uploaded P&IDs, AI results, structured equipment data, and corrections, is stored locally on my MacBook, which is the host machine.
- **External AI services:** confidential drawings are not sent to external AI services. If a VLM is used on confidential information, it must run locally. External or public AI services may only receive public or non-confidential data, and only if experiments ever require them.
- **Company drawings:** any use of company drawings must follow the company's permission and handling requirements. If company drawings cannot be used for an experiment, public or non-confidential P&IDs can be used instead.
- **Who can access it:** the system runs only on a local network and is not deployed publicly. During testing and the demonstration, approximately 5–6 classmates use it under my supervision, and I personally provide the P&IDs used in the demonstration. The external VR company has no access to the system or its data.
- **Retention:** the data is kept locally only as long as it is needed for development, testing, and demonstration. I can delete it when it is no longer needed.
- **Anonymization:** no personal data is collected, so there is no personal data to anonymize. The confidentiality of the engineering data is handled through local processing and controlled data use.

Because there are no accounts, anyone who can reach the website on the same local network could open it. This is accepted as a limitation of the prototype. Access is controlled through the local and supervised setup instead of account permissions.

### Responsible AI

- **Human oversight:** the AI is a support tool, not an autonomous engineering decision-maker. Users can override any result, and the initial system status is stored separately from the final user-confirmed status (Section 7).
- **Transparency and explainability:** the interface shows the detected equipment, the KKS/tag and confidence where available, and clearly marks which status is the system's suggestion and which status has been confirmed by the user.
- **Incorrect outputs and reliability:** wrong AI outputs are possible. Uncertain cases go to Review, failures end in a controlled error or Review, and every drawing must be verified before export.
- **Bias and fairness:** bias in this project is not mainly related to people. The system may perform differently on different equipment types, drawing styles, scan qualities, or sources, so these differences are checked during evaluation (Section 10).
- **Engineering rules:** the AI does not invent equipment-selection criteria or rules. It only helps apply criteria that come from the department.
- **Misuse:** the main possible misuse is relying completely on the AI result without reviewing it. The approval step reduces this risk, and the purpose of the project is to reduce repetitive manual work and assist the user, not to replace the user.
- **Safety:** the application does not control any physical plant equipment. It only helps identify and mark equipment on P&IDs. A wrong output could cause an item to be wrongly marked or left out of the proposed VR scope, but the software cannot directly change plant operation. This is why human verification is required before the final output.



## 12. Project Scope and Limitations

The project scope is kept realistic for an individual, one-semester student project. The project focuses on the P&ID side of the problem: suggesting which equipment belongs in the VR scope and producing a verified annotated drawing.

### In Scope

- Uploading scanned P&ID PDFs or images, including multiple files in the final system.
- Preprocessing and page rendering.
- Detecting equipment using existing pretrained models.
- Extracting and associating KKS/tags where feasible.
- Applying the equipment-selection criteria through deterministic rules, with contextual AI only where it proves useful.
- Assigning initial Include, Exclude, or Review statuses.
- User review, overrides, approval, and synchronized annotation of the P&ID.
- Producing the final verified annotated P&ID.
- Comparing suitable pretrained models and measuring accuracy, processing time, and resource usage.
- A local multi-user web prototype with anonymous browser sessions.
- Background processing of AI jobs.
- Structured local storage of the results.
- Automated testing.
- Logging and monitoring.
- A reproducible setup.

The minimum successful prototype is smaller and is defined in Section 3. KKS extraction, final annotation, and the multi-user workflow are not required for it.

### Out of Scope

- Building or modifying the existing VR application.
- Performing the actual equipment-to-VR linking.
- Giving the external VR company access to the internal application, database, or intermediate results.
- User accounts, authentication, and role-based permissions.
- Cloud deployment.
- Controlling physical plant equipment.
- A full company-wide rollout.
- Training a new AI model from scratch.
- Fully autonomous engineering decisions, or AI creating new engineering rules.
- Forcing automatic decisions on very difficult or unclear drawings.
- Processing every company P&ID during the semester.
- Full topology/connectivity extraction, unless experiments show that it clearly helps the Include/Exclude task.



### Limitations

- Pretrained P&ID detectors may not cover all equipment types used in company drawings.
- Performance depends on scan quality.
- Different P&ID styles and symbol conventions can reduce accuracy.
- OCR may fail on small or overlapping text.
- KKS/tag association can be ambiguous.
- The detector can miss equipment, and the system can only classify what it detects. Missed items must be found by the user during verification and handled manually.
- Contextual AI, if used, can still make incorrect interpretations.
- The evaluation depends on the availability of suitable P&IDs and reference labels.
- The prototype has no authentication. Access is limited through the local, supervised environment instead of account permissions.
- A single laptop limits the safe number of parallel AI jobs.



## 13. Success Criteria

The project does not need to achieve full automation. It is successful if AI reduces repetitive manual work while the user stays in control of the final decisions. Success is judged at two levels.

### Minimum Success

Minimum success is reached when the minimum prototype described in Section 3 works on one clear and simple scanned P&ID. It must detect equipment, apply the equipment-selection criteria, assign Include, Exclude, or Review (with uncertain cases sent to Review), and produce a structured output such as a CSV file. KKS extraction, final P&ID annotation, and multi-user operation are not required for minimum success.

### Full Project Success

The full project is successful if the targets in the Measurable Test Criteria table (Section 8) are met. These targets match the five objectives in Section 3:

- **Objective 1:** at least 60% correctly assisted equipment cases on the held-out evaluation set, with the false Include, false Exclude, and Review rates reported separately.
- **Objective 2:** OCR/KKS accuracy and tag-association accuracy are measured where feasible and compared with the thresholds set after baseline testing.
- **Objective 3:** uncertain cases go to Review, the Review rate and the false Include and false Exclude rates are reported, and failed AI processing gives a controlled error or Review instead of a system crash.
- **Objective 4:** 100% of predefined status-update and annotation-synchronization tests pass, and only verified Include items appear in the final annotated P&ID.
- **Objective 5:** approximately 5–6 simultaneous prototype users, 0 cross-session mix-ups, normal non-AI web/API actions in under 3 seconds under the expected demo load, background AI jobs that do not block normal use, and a setup that can be reproduced from the README.

The full project should also deliver the items listed in the Expected Final Product (Section 3), including the evaluation results and the technical documentation.