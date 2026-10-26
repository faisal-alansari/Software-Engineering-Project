# Architecture Deliverable Checklist

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System  
**Purpose:** Personal working checklist for the Architecture Deliverable.  
**Status:** Not started. Check an item only after completing it.

## Phase 1: Requirements & Scope

**Goal:** Confirm exactly what the system will do and identify changes needed after the professor's feedback.

- [x] Review the submitted proposal and the professor's feedback. Identify the requirements to carry into the architecture.
- [x] Define the functional and non-functional requirements, including key targets such as 5–6 simultaneous users and API responses under 3 seconds for normal non-AI actions.
- [x] Decide whether to add Manual Add Equipment and Manual KKS/Tag Correction to the system scope. Document the changes.
- [x] Convert the equipment-selection criteria into clear Include / Exclude / Review rules. Identify cases that require process context or engineering review.
- [x] Finalize the scope, limitations, and assumptions, especially local deployment, drawing confidentiality, and VR workflow requirements that still need confirmation.



## Phase 2: Technology & Architecture Decisions

**Goal:** Select the actual technologies and define each part of the system.

- [x] Finalize the technology stack: frontend, backend, database, file storage, and background worker, including versions.
- [x] Define how background jobs will run and how each anonymous session's data will stay separate.
- [x] Divide the system into clear components. Define the responsibility, inputs, outputs, and dependencies of each component.
- [x] Document major decisions in Architecture Decision Records (ADRs), including the reasons, alternatives, and trade-offs.



## Phase 3: AI/ML Architecture

**Goal:** Define how the AI pipeline will actually work, beyond naming candidate models.

- [ ] Evaluate pretrained equipment detectors and compare class coverage, especially for pumps, tanks, heaters, valves, and instruments.
- [ ] Define the AI pipeline: preprocessing → detection → OCR/KKS where feasible → rules/context → Include/Exclude/Review.
- [ ] Design a comparison of the three approaches requested by the professor: type-based rules, rules + nearby text, and a context-aware method. Define how cases requiring context will be handled.
- [ ] Select the models/algorithms and document their versions, input/output formats, confidence thresholds, and runtime requirements.
- [ ] Define fallback behavior for incorrect or missed detections, OCR failure, uncertain results, and model errors.



## Phase 4: Technical Validation

**Goal:** Demonstrate that the key architectural choices are technically feasible before finalizing them.

- [ ] **Technical Validation 1:** Test a detector on P&ID samples. Check class coverage, outputs, runtime, and resource usage.
- [ ] **Technical Validation 2:** Run a small integration test, such as FastAPI → database → background job. Test saving/retrieving results and at least one failure case.
- [ ] Document both experiments: setup, code/commands, actual results, measurements, limitations, and implications for the architecture.

*The rubric requires at least two small, real, reproducible technical experiments. These two examples suit this project, but the full application is not required at this stage.*

## Phase 5: Interfaces, Workflow & Data Architecture

**Goal:** Define how components communicate and how data moves through and is stored by the system.

- [ ] Define the main API endpoints: upload, job status, results, status correction, manual add, tag correction, approval, and export, according to the finalized scope.
- [ ] Document interface contracts: request/response schemas, protocols, session checks, timeouts, retries, and error handling.
- [ ] Design the user workflow and job states, including human review, status changes, and blocking approval when unresolved Review items remain.
- [ ] Design the database schema and relationships, such as sessions, drawings, jobs, equipment, corrections, and exports.
- [ ] Define data flow and file storage, separating original files, processed data, and final outputs. Include retention and deletion rules.



## Phase 6: Deployment, Security & Lifecycle

**Goal:** Explain how the system will run and be maintained on the local machine.

- [ ] Define local deployment on the MacBook Pro M4 Max, including processes, ports, networking, storage, CPU/GPU, and memory.
- [ ] Document setup and startup steps, plus development, testing, and demo environments.
- [ ] Design reliability and scalability: job queue, concurrency limits, failure recovery, and backups.
- [ ] Define security and observability: anonymous session isolation, file validation, confidentiality, logging, and performance metrics.
- [ ] Document DevOps/MLOps: Git, automated tests, model/rule versioning, experiment tracking, release process, and rollback.



## Phase 7: Testing & Evaluation Strategy

**Goal:** Define how to verify that the architecture and eventual system meet the project objectives.

- [ ] Prepare a software testing plan covering unit, integration, API, workflow, failure, and multi-user tests.
- [ ] Define the AI evaluation plan: held-out dataset, detection metrics, correctly assisted cases (60% initial target), false Include/Exclude rates, and Review rate.
- [ ] Design a fair comparison of the three equipment-selection approaches using the same drawings and reference labels.
- [ ] Design a manual vs. AI-assisted review study measuring total completion time, correction time, missed equipment, false exclusions, and final output quality.

*For the Architecture Deliverable, specify these larger evaluations as plans unless they are part of experiments you have actually run. Do not present expected outcomes as measured results.*

## Phase 8: Diagrams & Final Architecture Document

**Goal:** Bring the design together in a clear deliverable aligned with the rubric.

### Seven required diagram perspectives

- [ ] **System Context Diagram:** Show users, external systems, and system boundaries.
- [ ] **Component/Container Diagram:** Show components, technologies, and communication paths.
- [ ] **Sequence Diagram:** Show the end-to-end workflow, including a failure scenario.
- [ ] **Data Architecture Diagram:** Show data flow and database relationships.
- [ ] **AI Execution Diagram:** Show AI pipeline stages and fallback paths.
- [ ] **Deployment Diagram:** Show the system on the MacBook, its network, and resources.
- [ ] **DevOps/MLOps Lifecycle Diagram:** Show testing, evaluation, release, monitoring, and rollback.



### Final document and submission

- [ ] Assemble the architecture report according to rubric sections A–I, including ADRs, contracts, and technical validation evidence.
- [ ] Create a Proposal-to-Architecture Traceability Table linking proposal requirements to final decisions and explaining changes caused by the professor's feedback.
- [ ] Review the report against the full 100-point rubric. Check consistency across component names, models, APIs, and diagrams.
- [ ] Prepare the final submission in the course-required format. The supplied rubric does not specify a mandatory file format.

---



## Recommended Execution Order (Quick Checklist)

**Do not start by drawing all the architecture diagrams.** Work in this order:

- [x] **Start with Phase 1: Requirements & Scope.** Review requirements and decide how to address the professor's feedback, especially Manual Add Equipment, KKS correction, and context-dependent decisions.
- [ ] **Continue with Phases 2 and 3: Technology & AI Architecture.** Select the initial technical stack and AI design. Do not finalize the detector before testing its class coverage.
- [ ] **Then complete Phase 4: Technical Validation.** Run the two small experiments. Use the observed results to confirm or revise architecture decisions.
- [ ] **Finish with Phases 5–8: Detailed Design, Testing Plans, Diagrams & Report.** Complete the interfaces, data design, deployment, testing strategy, diagrams, and final rubric review.

**End goal:** An implementation-ready technical architecture, not a completed application. Keep decisions consistent with the submitted proposal, address the professor's feedback, and avoid unnecessary complexity without evidence of need.