# Project : Implementation Deliverable

**Opened:** Saturday, 17 October 2026, 12:00 AM
**Due:** Sunday, 15 November 2026, 11:30 PM

The Implementation Deliverable is the final stage of the course project. You are expected to transform their previously submitted Proposal and Architecture Document into a working, tested, and well-documented software system.

The primary objective is not simply to produce working code, but to demonstrate the ability to design, implement, integrate, evaluate, and critically assess an AI-based software solution using sound software engineering principles.

You are permitted and encouraged to use modern AI-assisted development tools, including code generators, coding agents, and LLM-based programming assistants. However, the evaluation will focus on the your understanding of the implementation, the quality of the resulting system, the technical decisions made, and your ability to demonstrate and defend their work.

The implementation will be evaluated against the original proposal and architecture, while allowing justified improvements and design changes.

## 1. Expected learning outcomes

By completing this deliverable, you should demonstrate your ability to:

1. Translate an architectural design into a functioning software system.
2. Apply software engineering principles to develop maintainable, modular, and reliable code.
3. Integrate AI/ML models, APIs, databases, services, or other components relevant to their proposed solution.
4. Evaluate the correctness, performance, robustness, and limitations of their implementation.
5. Use AI-assisted development tools responsibly and effectively.
6. Explain and justify technical decisions, including architectural changes.
7. Collaborate effectively and demonstrate individual technical contributions.

## 2. Implementation requirements

### 2.1 Alignment with the submitted proposal and architecture

The implementation must be based on the Proposal and Architecture Document previously submitted by the group.

You are expected to implement the major functional requirements, architectural components, and workflows described in your proposal.

However, the architecture is not considered fixed. You may improve or modify their original design when they identify a more suitable solution during implementation.

Any significant deviation must be documented and justified.

| **Requirement** | **Expectation** |
|---|---|
| Functional alignment | Implement the main functionalities proposed |
| Architectural alignment | Follow the proposed architecture or provide justified modifications |
| Component integration | Demonstrate that the major components work together |
| Design improvements | Explain changes made and why they improve the solution |
| Unimplemented features | Identify missing features and explain their impact |

You must provide a Proposal-to-Implementation Traceability Matrix, for example:

| **Proposed component** | **Implementation status** | **Evidence / justification** |
|---|---|---|
| Data ingestion service | Completed | Implemented and tested |
| Model inference API | Completed | Working REST endpoint |
| Monitoring dashboard | Partially completed | Core metrics available; advanced visualization pending |
| Distributed deployment | Modified | Replaced with a simpler deployment due to resource constraints |

The objective is to evaluate both the implementation and the students' ability to make informed engineering decisions.

### 2.2 Functional correctness and completeness

The submitted solution must demonstrate that the core system works as intended.

Requirements include:

- Core features must be operational and demonstrable.
- Major components must be integrated into a coherent system.
- Inputs and outputs must be correctly handled.
- Important user workflows must be demonstrated end to end.
- Invalid inputs, errors, and unexpected conditions must be handled appropriately.
- External dependencies and infrastructure requirements must be clearly identified.
- Mocked or simulated components must be explicitly identified and must not be presented as real implementations.

A collection of independently functioning components without successful integration is not considered a complete system.

### 2.3 Code quality and software engineering practices

Code quality is a major component of the evaluation, regardless of whether code is written manually or generated using AI tools.

| **Quality dimension** | **Expected standard** |
|---|---|
| Readability | Clear naming, consistent formatting, understandable logic |
| Modularity | Logical separation of components, functions, classes, and services |
| Maintainability | Easy to modify, extend, and debug |
| Reusability | Avoid unnecessary duplication; use reusable components |
| Documentation | Meaningful comments, docstrings, and API documentation |
| Error handling | Appropriate exceptions, validation, logging, and failure handling |
| Configuration | Use configuration files or environment variables rather than hardcoded values |
| Security | No hardcoded credentials, exposed secrets, or unnecessary permissions |
| Dependencies | Defined and reproducible dependency versions |
| Version control | Meaningful commits and an organized repository |
| Testing | Automated tests for important functionality |

Important: A large codebase, complex architecture, or extensive use of frameworks does not automatically indicate a high-quality implementation.

A simpler, well-engineered solution that satisfies the requirements may receive a higher evaluation than a complex but unreliable or poorly understood system.

### 2.4 Architecture and component integration

You should demonstrate how the implemented components interact.

Depending on the project, this may include APIs, microservices, AI/ML models, databases, orchestration components, message queues, frontend applications, or external systems.

The implementation should demonstrate appropriate interfaces between components, separation of responsibilities, data flow, and management of dependencies.

You must provide an updated architecture diagram representing the actual implemented system, rather than simply reusing the original proposal diagram.

### 2.5 Testing, validation, and evaluation

Testing is mandatory.

You must provide evidence that your implementation works correctly and identify the circumstances under which it may fail.

The following testing categories are expected where applicable:

- Unit testing: Verify individual functions, modules, and components.
- Integration testing: Verify interactions between services, models, APIs, and databases.
- End-to-end testing: Validate complete user workflows.
- Negative testing: Evaluate invalid inputs, unavailable dependencies, and failure conditions.
- Performance evaluation: Measure relevant indicators such as response time, throughput, resource consumption, or model quality.

For AI/ML-based projects, evaluation should additionally consider relevant model metrics, inference behavior, data quality, reproducibility, and limitations.

You should provide measurable results rather than relying solely on screenshots or statements that the system works.

### 2.6 Reproducibility and deployment

The submitted project should be reproducible by the evaluation team.

At minimum, you must provide a README explaining how to install dependencies, configure the environment, start the application, run tests, and execute representative examples.

Where relevant, you should include Dockerfiles, Docker Compose configurations, deployment scripts, infrastructure-as-code, or equivalent mechanisms.

Any required cloud services, GPU resources, API keys, datasets, or other external dependencies must be documented. Credentials must never be included in the submitted repository.

## 3. Use of AI code generators and coding agents

AI-assisted code generation is explicitly permitted.

You may use tools such as ChatGPT, GitHub Copilot, Cursor, Claude Code, and other code generation or development agents throughout the implementation process.

There is no requirement that all code be written manually, and you will not be penalized simply for using AI-generated code.

However, the following principles apply:

Understanding and ownership: You are responsible for all submitted code, including code produced by AI tools. You must be able to explain its purpose, logic, interfaces, dependencies, and important implementation decisions.

Verification: Generated code must be reviewed, tested, and validated. You are responsible for identifying and correcting errors, security issues, inefficiencies, and inappropriate design choices.

Engineering judgment: You should demonstrate that they selected appropriate tools, architectures, algorithms, and implementation strategies rather than accepting generated solutions without evaluation.

Transparency: You must identify the major AI-assisted development tools used and briefly explain how they were used.

Individual accountability: During the project defense, any group member may be asked to explain, debug, or modify a component for which they claim responsibility.

The evaluation will therefore reward the ability to engineer a reliable solution using available tools, rather than the amount of code written manually.

## 4. Required submission package

The following artifacts must be submitted.

Submission checklist

8 items

- [ ] Complete source code repository [All source files, configurations, dependencies, tests, and deployment scripts.]
- [ ] Implementation report [Description of the implemented solution, technical decisions, limitations, and results.]
- [ ] Updated architecture diagram [Actual system components, interfaces, and data flows.]
- [ ] Proposal-to-implementation matrix [Traceability of original requirements and any changes.]
- [ ] README and setup instructions [Installation, configuration, execution, testing, and troubleshooting.]
- [ ] Testing and evaluation evidence [Test cases, results, metrics, and relevant supporting evidence.]
- [ ] Demonstration video [ A recorded walkthrough of the functioning system, approximately 5–10 minutes.]
- [ ] Contribution and AI usage declaration [ Individual responsibilities, contributions, and development tools used.]

### 4.1 Implementation report — suggested structure

The report should be concise but technically substantive, with approximately 8–15 pages excluding appendices.

| **Section** | **Required content** |
|---|---|
| 1. Executive summary | Project objective, implemented solution, major outcomes |
| 2. Proposal alignment | Implemented requirements, deviations, and justifications |
| 3. System architecture | Updated diagram, component responsibilities, integration |
| 4. Implementation details | Technologies, algorithms, APIs, models, databases, and key engineering decisions |
| 5. Testing and evaluation | Test methodology, metrics, results, failures |
| 6. Deployment | Environment, configuration, setup, execution |
| 7. AI-assisted development | Tools used, purpose, validation of generated code |
| 8. Limitations and future improvements | Known issues, missing functionality, technical trade-offs |
| 9. Individual contributions | Responsibilities and evidence of each student's work |

## Evaluation rubric -

Total: 100 points

### Detailed scoring criteria

**1. Alignment with proposal and architecture — 15 points**

- 6 points: Implementation of proposed functional requirements.
- 4 points: Consistency with the proposed architecture or justified improvements.
- 3 points: Clear traceability between proposed and implemented components.
- 2 points: Transparent explanation of deviations and missing features.

**2. Functional completeness and correctness — 20 points**

- 8 points: Core functionalities operate correctly.
- 5 points: Successful end-to-end workflows.
- 4 points: Correct behavior under different inputs and conditions.
- 3 points: Robust handling of errors and exceptional cases.

**3. Code quality and engineering practices — 20 points**

- 5 points: Readability, consistency, and code organization.
- 5 points: Modularity, separation of concerns, and maintainability.
- 4 points: Appropriate error handling, logging, and validation.
- 3 points: Secure configuration and dependency management.
- 3 points: Appropriate use of version control and development practices.

**4. Architecture, integration, and technical decisions — 10 points**

- 4 points: Quality of component integration and interfaces.
- 3 points: Appropriate selection of technologies and design patterns.
- 3 points: Justification of technical decisions and trade-offs.

**5. Testing, validation, and performance — 15 points**

- 5 points: Meaningful automated unit and integration tests.
- 4 points: End-to-end and failure-case testing.
- 4 points: Quantitative evaluation using appropriate metrics.
- 2 points: Interpretation of results and identification of limitations.

**6. Reproducibility, deployment, and documentation — 10 points**

- 4 points: Clear and reliable setup and execution instructions.
- 3 points: Deployment/configuration reproducibility.
- 3 points: Quality and completeness of technical documentation.

**7. Demonstration, understanding, and technical defense — 10 points**

- 4 points: Successful live demonstration of the implemented system.
- 3 points: Ability to explain code, architecture, and implementation decisions.
- 3 points: Ability to answer technical questions, diagnose issues, and demonstrate ownership.

## 6. Important grading principles

**Functionality alone is not sufficient**

A system that runs successfully but contains poorly structured code, limited testing, inadequate documentation, or significant security issues should not receive full marks.

Similarly, an elegant architecture without a functioning implementation does not satisfy the deliverable.

**Complexity is not a grading criterion**

Students are not rewarded simply for using more microservices, AI agents, frameworks, models, or infrastructure components.

Technical complexity should be justified by the problem being solved. A simple solution that provides greater reliability, maintainability, and value may be preferable.

**AI-generated code is evaluated by the same standards**

Code generated using AI tools must satisfy the same quality, security, testing, and maintainability requirements as manually written code.

Students who cannot explain or defend important parts of their submitted implementation may lose marks under the technical defense criterion.

**Incomplete implementation must be reported transparently**

Students should clearly distinguish completed functionality, partial functionality, simulations, mock implementations, and future work.

An incomplete but transparently documented and well-evaluated system is preferable to unsupported claims of completeness.

## 7. Final expectations

The implementation deliverable should demonstrate more than the ability to produce software using modern development tools. It should demonstrate the ability to take ownership of a complete engineering solution, from initial architectural decisions to implementation, testing, evaluation, and deployment.

Students are encouraged to use AI-assisted development extensively, but they must remain responsible for the correctness, quality, reliability, and technical justification of their work.

The central evaluation question is:

Can the students demonstrate that they have engineered, validated, and understood a functioning solution that meaningfully realizes their proposed architecture?
