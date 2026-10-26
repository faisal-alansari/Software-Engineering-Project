# Phase 2 Specification — Technology & Architecture Decisions

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 2 of 8 (New Architecture Checklist): Technology & Architecture Decisions only
**Status:** Approved by project owner on 2026-10-26. Amended on 2026-10-26 during Phase 3 (see Section 9).
**Not decided here:** AI models, OCR and the Stage-3 method (Phase 3); API endpoints, schemas and the database schema (Phase 5); ports, processes at startup, security and observability tooling (Phase 6).

## Context

Phase 1 fixed *what* the system must do. Phase 2 fixes *how it is built*: the technology stack with versions, how background jobs run, how anonymous sessions stay separate, the component breakdown, and the Architecture Decision Records (rubric A: ADRs; rubric B: component design).

Sources: `New Architecture Checklist.md`, `Phase1_Requirements_and_Scope.md`, `project_proposal.md` (§6–7: FastAPI, PostgreSQL, local file storage and a background worker were *proposed*), `doctor_feedback.md`, `Architecture_Deliverable_Rubric.md`, `history.md`. Package versions were checked on 2026-10-26 against PyPI, npm and Homebrew.

---

## 1. Technology Stack

**Version policy (P2-D20):** this document states major.minor versions. Exact patch versions are pinned in lockfiles (`uv.lock` for Python, `package-lock.json` for the frontend) when implementation starts, and the exact installed versions are recorded in the Phase 4 validation evidence.

| Layer | Selected | Version | Rationale |
|---|---|---|---|
| Architecture style | Modular monolith: one Python codebase, an API process and worker process(es) | – | One developer, one laptop; no unjustified services (ADR-001) |
| Language / runtime | Python | 3.13 | Newest version with PaddlePaddle macOS Apple-silicon wheels (none for 3.14 on 2026-10-26); keeps the proposal's OCR candidate open (ADR-013) |
| Package / environment | uv, `pyproject.toml`, `uv.lock`; AI libraries in a separate `ai` dependency group | uv 0.13 | Reproducible setup (NFR-11); API never imports AI modules (ADR-013) |
| Backend API | FastAPI on Uvicorn (ASGI), Pydantic schemas | FastAPI 0.162, Uvicorn 0.54, Pydantic 2.14 | Typed contracts and OpenAPI documentation; as proposed (ADR-002) |
| Database | PostgreSQL | 18 | Concurrent writes from API and workers; also hosts the job queue; as proposed (ADR-003) |
| Database access / migrations | SQLAlchemy ORM, Alembic, psycopg 3 driver | SQLAlchemy 2.1, Alembic 1.20, psycopg 3.3 | Standard ORM and versioned migrations; one driver shared with Procrastinate (ADR-014) |
| Job queue / worker | Procrastinate (PostgreSQL-backed) | 3.10 | Established library on the existing database (ADR-004, user decision) |
| File storage | Local filesystem under one data root | – | As proposed; no object store, no files inside the database (ADR-009) |
| PDF processing | PyMuPDF only: page rendering at any DPI (canonical PNG and overview), clipped renders, annotated export | PyMuPDF 2.0 | Inputs are PDF-only; no extra image library unless Phase 3/4 shows a need (ADR-010, user decision) |
| Frontend | React + TypeScript single-page application, built with Vite | React 19.3, TypeScript current major at implementation start (7.0 on 2026-10-26), Vite 8.3 | Interactive review screen (ADR-006) |
| Canvas / box editing | react-konva + Konva | react-konva 19.3, Konva 10.9 | Draw, move and resize boxes (FR-10, FR-11) |
| Server state and polling | TanStack Query | 5.x | Polling while jobs run; re-fetch after every change (FR-16, ADR-007) |
| Routing | React Router | 7.x | Upload/dashboard, review and approval screens |
| Frontend build runtime | Node.js | 24 LTS | Build-time only; not needed to run the built application |
| AI models and runtime | **Decided in Phase 3** | – | Phase 2 fixes only the AI pipeline's place and adapter interfaces |
| Logging / metrics tooling | **Decided in Phase 6** | – | Component C10 is a placeholder |

---

## 2. Background Jobs

| Topic | Decision |
|---|---|
| Queue | Procrastinate on the application's PostgreSQL database, in its own `procrastinate_*` tables. PostgreSQL remains the single main database. |
| Job unit | One job per drawing (one PDF page). |
| Upload flow | The API validates each file: PDF only (checked by the `%PDF-` signature and a successful PyMuPDF open), ≤ 20 MB, ≤ 10 pages (read from the PDF without rendering), ≤ 5 files per upload. It stores the original unchanged, creates one drawing row per page and defers one `process_drawing(drawing_id)` job per drawing. |
| Atomicity | Drawing creation and job deferral happen in one database transaction, so there is never a drawing without a job or a job without a drawing. Whether Procrastinate can share the transaction is verified in Phase 4 (OQ15). |
| Status source of truth | The drawing row (Uploaded, Queued, Processing, In review, Approved, Exported, Failed, …). The UI polls it and the workflow logic uses it. The Procrastinate job ID is stored on the drawing only for linkage; Procrastinate's internal job states are not shown to users. |
| Workers | N Procrastinate worker processes. Each runs one job at a time and loads the AI models once at startup. N = 1 initially. The final N is set from Phase 4 memory and time measurements (OQ5). Peak AI memory ≈ N × model footprint and must stay ≤ 24 GB (NFR-12). |
| Queue order | Fair interleave: each new job gets a lower Procrastinate priority than the jobs that session already has waiting, so sessions take turns page by page and one large upload cannot hold up everyone else. |
| Time limit | 10 minutes per drawing (about 3× the provisional 3 min/page target, NFR-03). Exceeded → drawing Failed with "timed out". The enforcement mechanism (a stage-level time budget plus stall detection) is validated in Phase 4 (OQ10). |
| Failure handling | No automatic retry, because AI failures are usually deterministic. Any pipeline exception → drawing Failed with a message; the user chooses Retry (the job is deferred again) or Review manually (FR-21). A failure of Stage 2 or Stage 3 inside a job leaves the affected items in Review and the job still completes (FR-08). |
| Crash / restart | Jobs left running by a stopped worker are detected through Procrastinate's worker heartbeat / stalled-job check when a worker starts, and their drawings are marked Failed (assumption A4). Validated in Phase 4 (OQ9). |
| Periodic task | An hourly `cleanup_expired_sessions` task, run by the worker, deletes sessions idle for 7 days or more, including their database rows and files (FR-23). It also removes files left behind after a failed deletion. |
| Status to the browser | The browser polls about every 2 s while the session has Queued or Processing drawings, and stops polling when none remain. |

**Capacity note.** FR-01 allows up to 50 pages per upload (5 files × 10 pages). With N = 1 and the provisional 3 min/page, that is about 2.5 hours of queue for one large upload. Fair interleave keeps other users' first pages moving. The final N and the real time per page come from Phase 4.

---

## 3. Session Isolation

| Topic | Decision |
|---|---|
| Identity | On the first request without a valid cookie, the API creates a 256-bit random token (Python `secrets`) and sends it as a cookie with `HttpOnly; SameSite=Lax; Path=/`. The database stores only the SHA-256 hash of the token, with a `session_id` (UUID) and `last_activity`. |
| Lifetime | Sliding 7 days: each request renews the cookie and `last_activity`. This matches the 7-day inactivity deletion (FR-23), so access and data expire together. An unknown or expired token gives a new, empty session. |
| Enforcement | One session-scoped data-access layer. Every user-facing read or write function requires a `session_id`, and every query filters by it, directly or through drawing → session. A resource belonging to another session returns **404**, never 403, so its existence is not revealed. |
| Files | Stored under `<data_root>/sessions/<session_id>/…` with paths made only from server-generated UUIDs. The uploaded filename is kept as metadata and never used in a path. Files are served only through API endpoints that check the session, never by direct path. |
| Workers | A job carries only the `drawing_id`. The worker reads the `session_id` from the database and writes only inside that session's directory. |
| Verification | Automated cross-session tests: session B cannot list, read, edit, approve, export, download or delete session A's resources. The supervised multi-user demo checks the same thing (NFR-05). |

---

## 4. Components

### 4.1 Component Table

| # | Component | Technology / location | Responsibility | Inputs | Outputs | Depends on | Failure behaviour |
|---|---|---|---|---|---|---|---|
| C1 | Web UI | React SPA in the user's browser (local network) | Upload; drawing list and status; review canvas (overview and full resolution, status colours, add/move/resize boxes, "Not equipment"); item panel (type, KKS, status, rule ID, reason); save for later; approval dialog with warnings; reopen; export downloads; "Delete my data"; counters | User actions; JSON; page images; export files | REST/JSON requests; multipart uploads | C2 | Shows the API's error message. Never holds the authoritative state: re-fetches after every change. |
| C2 | API server | FastAPI on Uvicorn, one process on the host | HTTP entry point. Contains modules C2.1–C2.7. | HTTP requests with session cookie | JSON, page images, export files | C3, C6, C7 | Validation errors → 4xx with a clear message. Unexpected errors → 500, logged; the process keeps running. |
| C2.1 | Session module | Inside C2 | Create, validate and renew the cookie; resolve `session_id` for every route | Cookie | `session_id` | C3 | Invalid or expired token → new empty session |
| C2.2 | Upload and validation | Inside C2 | FR-01, FR-02: validate files, store originals, create drawings, defer jobs with fair priority | Multipart files | Drawing records, queued jobs | C3, C7, Procrastinate | Invalid, oversized or corrupt file rejected with a clear message; nothing partial is stored |
| C2.3 | Review service | Inside C2 | FR-09 to FR-17, FR-24: status changes, Manual Add, box edits, "Not equipment", type correction with rule re-suggestion, KKS edits, change log written in the same transaction, counters | Edit requests | Updated items, change-log rows | C3 (repositories, rule engine) | Transaction rolled back on error; no partial edit |
| C2.4 | Workflow service | Inside C2 | Drawing state machine; approval gate (FR-18); reopen (FR-19); retry or manual review of a Failed drawing (FR-21) | Workflow actions | State changes, re-deferred jobs | C3, Procrastinate | Illegal transition → 409 with the reason |
| C2.5 | Export service | Inside C2, synchronous | FR-20: annotated PDF (a copy of the original page with vector marks, pixel → PDF-point conversion), CSV of all items, CSV of Include items; marks exports outdated on reopen | Approved drawing | Export files and records | C3, C7, PyMuPDF | Error → message; the drawing stays Approved and export can be retried. Timing per NFR-02 and NFR-15. |
| C2.6 | Data deletion | Inside C2 | FR-22 "Delete my data": database cascade, then files | Request | Empty session | C3, C7 | Files are deleted after the database commit; leftovers are removed by the cleanup task |
| C2.7 | File delivery | Inside C2 | Serve page images and exports after the session check | Resource ID | File stream | C3, C7 | Other session's or missing file → 404 |
| C3 | Shared domain library | Python package imported by C2 and C4 | SQLAlchemy models; session-scoped repositories; drawing state machine; **rule engine** (versioned rule set, Stage 1/2 logic, rule IDs and reasons); file-store helper (UUID paths, SHA-256, size); version registry (model, rule-set and configuration versions, FR-25) | Domain calls | Domain objects, rule decisions | C6, C7, C8 | Pure functions where possible; errors are raised to the caller |
| C4 | Worker | Procrastinate worker process(es) on the host | `process_drawing`: render the canonical PNG and overview → C5 → rule stages → store items with versions → drawing In review or Failed; 10-minute budget; hourly cleanup task | Job (`drawing_id`) | Items, page images, drawing status | C3, C5, C6, C7, C8 | Any exception → drawing Failed with a message. Stage 2/3 failure → affected items stay Review. |
| C5 | AI pipeline | In-process Python modules inside C4 (`ai` dependency group) | Preprocessing, detector adapter, OCR adapter, tag association, Stage-3 context adapter. Each adapter returns a fixed internal output format so models can be swapped. **Models chosen in Phase 3.** | Canonical page image + configuration | Typed detections, OCR results, context decisions | Local model files, C8 | Adapter errors become a controlled failure or Review, never a crash |
| C6 | Database | PostgreSQL 18 on the host | Application tables (sessions, drawings, items, change log, exports, versions; schema in Phase 5) and Procrastinate tables | SQL | Rows | – | Single source of truth. If unavailable: API returns 503; workers wait. |
| C7 | File store | Local filesystem, `<data_root>` | Originals (never modified), canonical PNG and overview per page, exports; one directory per session | File I/O | Files | – | Disk errors become controlled failures |
| C8 | Configuration and versions | YAML files in Git, plus `.env` for environment-specific values | Thresholds, render DPI, model identifiers, rule-set version, limits; read when a process starts | – | Configuration objects with version IDs | – | Invalid configuration → the process refuses to start |
| C9 | Evaluation harness | Offline command-line tool, not part of the running system | Runs C5 and the rule engine on the held-out set; metrics; three-approach comparison (details in Phase 7) | Evaluation set + configuration | Metrics, experiment logs | C3, C5, C8 | – |
| C10 | Logging and metrics | **Tooling decided in Phase 6** | Structured logs, request and job timings, resource usage | Events from C2 and C4 | Logs, metrics | – | – |

### 4.2 Communication Paths

| From → To | Mechanism | Sync / async |
|---|---|---|
| Browser (C1) → API (C2) | REST/JSON over HTTP on the local network; multipart for uploads | Synchronous request/response |
| Browser (C1) → API (C2), job progress | Polling about every 2 s while jobs are active | Asynchronous result, synchronous polls |
| API (C2) → queue | Procrastinate `defer` (SQL insert into Procrastinate tables) | Asynchronous hand-off |
| Worker (C4) ← queue | Procrastinate fetch (SQL, woken by PostgreSQL LISTEN/NOTIFY) | Asynchronous |
| API / Worker → PostgreSQL (C6) | SQL via SQLAlchemy and psycopg 3 | Synchronous |
| API / Worker → file store (C7) | Local file I/O | Synchronous |
| API → rule engine (C3); Worker → AI pipeline (C5) and rule engine | In-process function calls | Synchronous |

Exact endpoints and request/response schemas are defined in Phase 5.

### 4.3 Page Images and Coordinates

- The worker renders each page once with PyMuPDF into a **canonical grayscale PNG**. The AI pipeline and the review screen use the same image, so a box means the same thing everywhere. The DPI is set in Phase 3, guided by the native resolution of the scanned image embedded in each PDF page (rendering above it adds size, not clarity) (OQ13).
- The worker also renders an **overview** directly from the PDF at a lower DPI (long side ≤ about 4,096 px) for the zoomed-out view. The UI loads the full-resolution PNG when the user zooms in to read small symbols and KKS tags.
- Boxes are stored in canonical pixel coordinates. Overview pixel = canonical pixel × (overview DPI ÷ canonical DPI). For export, PDF point = pixel × 72 ÷ DPI, followed by PyMuPDF's derotation for rotated pages. Marks are drawn on a copy of the original PDF page; the original is never changed.
- Most department drawings are A3 or smaller (owner). At 300 DPI an A3 page is about 17 MP, about 70 MB once decoded in the browser.
- *Amended 2026-10-26 (Phase 3):* this holds for the ST drawings but not for the GT drawings: about half of the GT drawings are A1 or larger, scanned at about 400 DPI. At the selected 300 DPI cap an A1 page is about 70 MP, so the tile fallback below is likely needed for A1 pages (OQ12). See Section 9.
- **Fallback** if Phase 4 browser-memory tests fail (OQ12): a tile pyramid made with PyMuPDF clipped renders. The coordinate system stays the same, so the data model and AI are not affected, and no extra library is needed.
- This approach is based on PyMuPDF's documented API. A round-trip accuracy test on real scans, including rotated pages, is done in Phase 4 (OQ16).

### 4.4 Requirement Coverage

| Requirement | Main component(s) |
|---|---|
| FR-01, FR-02 | C2.2, C7 |
| FR-03 | C4, C2 (status), C1 (polling) |
| FR-04, FR-05 | C5 (inside C4) |
| FR-06, FR-07 | C3 rule engine (Stages 1–2), C5 Stage-3 adapter, C4 |
| FR-08 | C4, C5 |
| FR-09 to FR-15 | C2.3, C3 (rule engine for FR-13), C1 |
| FR-16 | C1 (re-fetch after every change), C2.3 |
| FR-17 to FR-19 | C2.4 |
| FR-20 | C2.5 |
| FR-21 | C2.4, C4 |
| FR-22 | C2.6 |
| FR-23 | C4 periodic task |
| FR-24 | C2.3 |
| FR-25 | C3 version registry, C8 |
| NFR-01, NFR-02, NFR-04 | C2 kept free of AI work; C4 separate processes; fair queue |
| NFR-03, NFR-12 | C4, C5 (measured in Phase 4) |
| NFR-05 | C2.1, C3 repositories, C7 session directories, C2.7 |
| NFR-06 | C4, C5, C2 error handling |
| NFR-07 | All components on the host; no external services |
| NFR-08 | C4 cleanup task, C2.6 |
| NFR-09 | C2.3, C2.5, C3 (tested in Phase 7) |
| NFR-10 | C3 version registry, C8 |
| NFR-11 | uv, `uv.lock`, `package-lock.json`, C8 |
| NFR-13 | Process separation C2 / C4; controlled failures |
| NFR-14 | C1 (desktop browsers) |
| NFR-15 | C2.5 (measured in Phase 4) |

---

## 5. Architecture Decision Records

Format (MADR-lite): Status · Context · Decision · Alternatives · Trade-offs / Consequences · Validation. All ADRs: accepted 2026-10-26, Phase 2.

### ADR-001 — Modular Monolith with Separate Worker Processes

- **Status:** Accepted.
- **Context:** One developer, one semester, one laptop. AI processing is slow and memory-heavy, while interactive actions must stay under 3 s (NFR-02, NFR-04).
- **Decision:** One Python codebase that runs as two process types: the API server and one or more background workers. They share PostgreSQL and the file store. The AI pipeline runs inside the worker.
- **Alternatives:** Separate services (API, worker and an AI model server talking over HTTP).
- **Trade-offs / Consequences:** Simple to build, test and deploy, and the worker cannot slow down the API. Shared code (C3) is a single package. Less independent scaling than microservices, which is not needed for 6–10 users. If Phase 3 selects a Stage-3 method that needs its own local model process, a new ADR is required (OQ14).
- **Validation:** Phase 4 integration test (API → database → job).

### ADR-002 — FastAPI on Uvicorn for the Backend API

- **Status:** Accepted.
- **Context:** The proposal suggested FastAPI. Rubric section C needs explicit request/response contracts.
- **Decision:** FastAPI 0.162 with Pydantic 2.14 schemas, served by Uvicorn 0.54.
- **Alternatives:** Django (admin and ORM included, heavier); Flask (minimal; validation and schemas written by hand).
- **Trade-offs / Consequences:** Typed schemas and automatic OpenAPI documentation support Phase 5 contracts. Synchronous endpoints run in a thread pool, so slow work (for example exports) does not freeze the server, but CPU-heavy work shares Python's interpreter lock (OQ11). The number of Uvicorn processes is decided in Phase 6.
- **Validation:** Phase 4 integration test.

### ADR-003 — PostgreSQL 18 as the Single Database

- **Status:** Accepted.
- **Context:** The API and the workers write at the same time; job management needs a reliable store. The proposal suggested PostgreSQL.
- **Decision:** PostgreSQL 18 holds all application data and the Procrastinate job tables.
- **Alternatives:** PostgreSQL 17 (equivalent for this project); SQLite (no server, but only one writer at a time).
- **Trade-offs / Consequences:** Handles concurrent writers and row locking; one database to back up. Needs a running database server on the laptop (deployment in Phase 6).
- **Validation:** Phase 4 integration test.

### ADR-004 — Procrastinate as the Background Job Queue

- **Status:** Accepted (project owner's decision).
- **Context:** AI processing must run in the background (FR-03, NFR-04). The proposal preferred a simple local mechanism without extra services.
- **Decision:** Procrastinate 3.10 on the existing PostgreSQL. One job per drawing; fair interleave by per-session decreasing priority; no automatic retry; 10-minute limit per drawing; hourly periodic cleanup task; the drawing row is the status source of truth.
- **Alternatives:** A custom PostgreSQL job table (`SELECT … FOR UPDATE SKIP LOCKED`): no dependency, but all job handling written and maintained by us. Celery or Dramatiq with Redis: industry standard, but adds a Redis service. FastAPI in-process background tasks: jobs lost on restart and AI work competing with the API.
- **Trade-offs / Consequences:** Less custom code and maintenance, since AI writes most of the code; built-in retries, periodic tasks and worker handling; no new service. We depend on the library's behaviour, its tables and its asynchronous design, which runs our synchronous AI code in a thread.
- **Validation:** Phase 4: compatibility with PostgreSQL 18, psycopg 3 and Python 3.13; synchronous tasks; stalled-job detection after a crash or restart (OQ9); time-limit enforcement (OQ10); transactional deferral (OQ15).

### ADR-005 — N Worker Processes, Models Loaded Once

- **Status:** Accepted.
- **Context:** AI models are large. Each process holds its own copy. Peak AI memory must stay ≤ 24 GB (NFR-12).
- **Decision:** N worker processes, each running one job at a time and loading models once at startup. N = 1 initially; final N from Phase 4 measurements.
- **Alternatives:** One process with a thread pool (shares model memory, harder to reason about with Python threads and GPU access); a new process per job (reloads models every time).
- **Trade-offs / Consequences:** Predictable memory (about N × model footprint) and simple failure isolation. Throughput is limited by N on one laptop, which is accepted.
- **Validation:** Phase 4 memory and time per page (OQ5).

### ADR-006 — React + TypeScript SPA with react-konva

- **Status:** Accepted.
- **Context:** The review screen must let users draw, move and resize boxes on large drawings, with a preview that always matches stored data (FR-10, FR-11, FR-16).
- **Decision:** React 19.3 + TypeScript, built with Vite 8.3; react-konva 19.3 / Konva 10.9 for the canvas; TanStack Query 5 for server data and polling; React Router 7 for screens; Node.js 24 LTS for building.
- **Alternatives:** Server-rendered Jinja2 + HTMX with plain Konva.js (mostly Python, but a complex review screen is awkward to keep in sync); Streamlit or Gradio (weak box editing, sessions and concurrency); plain `fetch` + React state instead of TanStack Query (hand-written polling and caching).
- **Trade-offs / Consequences:** The standard way to build an interactive canvas UI; a second language (TypeScript) and a build step.
- **Validation:** Phase 4 browser memory and clarity test with real drawings (OQ12).

### ADR-007 — Polling for Job Status

- **Status:** Accepted.
- **Context:** Users need to see Queued / Processing / Done / Failed (FR-03).
- **Decision:** The browser polls about every 2 s, only while the session has Queued or Processing drawings.
- **Alternatives:** Server-Sent Events (instant push, long-lived connections and reconnect handling); WebSocket (two-way, most complex, not needed).
- **Trade-offs / Consequences:** Plain REST, simple to test. Up to about 2 s delay in seeing status, which is acceptable for jobs that take minutes. A handful of light requests per second with 6–10 users.
- **Validation:** Included in the NFR-02 latency measurement.

### ADR-008 — Anonymous HttpOnly-Cookie Sessions with Application-Layer Isolation

- **Status:** Accepted.
- **Context:** No accounts (Phase 1 scope), but 0 cross-session mix-ups are required (NFR-05), and company drawings are shown.
- **Decision:** Server-generated 256-bit token in an `HttpOnly; SameSite=Lax` cookie; only its SHA-256 hash stored; sliding 7-day lifetime. A session-scoped data-access layer requires `session_id` for every user-facing query; another session's resources return 404; automated cross-session tests.
- **Alternatives:** Token in the URL (leaks through history and copy-paste); token in localStorage sent as a header (readable by any page script); PostgreSQL Row-Level Security instead of, or in addition to, application-layer scoping (strong, but complex with connection pooling and with workers that access all sessions).
- **Trade-offs / Consequences:** Simple and well understood. Isolation depends on the data-access layer being used everywhere, which the tests check. Clearing cookies or changing browser loses access to the session; its data is then deleted after 7 days.
- **Validation:** Cross-session tests (Phase 7 plan); multi-user demo.

### ADR-009 — Local Filesystem Store with UUID Paths

- **Status:** Accepted.
- **Context:** Confidential PDFs must stay on the host (NFR-07). The proposal kept files outside the database.
- **Decision:** One data root on the local filesystem, one directory per session, paths built only from server-generated UUIDs. The database stores the relative path, SHA-256 and size of each file.
- **Alternatives:** MinIO (S3-compatible object store: an extra service with no benefit on one host); PDFs stored in PostgreSQL (bloats the database and its backups).
- **Trade-offs / Consequences:** Simple and fast; no path manipulation through uploaded filenames. Database and files must be kept consistent on deletion (handled by C2.6 and the cleanup task).
- **Validation:** Phase 4 integration test (save and retrieve).

### ADR-010 — Canonical Page PNG, Two-Level Display, PyMuPDF Only, PDF-Only Input

- **Status:** Accepted.
- **Context:** Boxes must line up exactly between the AI, the review screen and the exported PDF. Small symbols and KKS tags must be readable when zoomed in, without excessive browser memory. All department inputs are PDFs.
- **Decision:** Uploads are PDF only. PyMuPDF renders each page once into a canonical grayscale PNG used by both the AI and the UI, plus a lower-DPI overview rendered from the PDF. Boxes are stored in canonical pixels and converted to PDF points only at export. No other image library unless Phase 3 or 4 shows a need.
- **Alternatives:** The browser renders the PDF itself with PDF.js (sharper, but two different renderings risk misaligned boxes); a tile pyramid from the start (lowest memory at any size, more work, and only needed for very large pages); a single PNG with no overview (full image always in memory); Pillow for image inputs and downscaling (not needed with PDF-only input).
- **Trade-offs / Consequences:** One coordinate system everywhere; simple display for A3-size drawings. The full-resolution image is loaded whole when zoomed in; if that proves too heavy, the tile fallback uses the same coordinates.
- **Validation:** Phase 4: browser memory and clarity (OQ12); pixel ↔ PDF-point round-trip accuracy, including rotated pages (OQ16). DPI in Phase 3 (OQ13).

### ADR-011 — Shared In-Process Rule Engine

- **Status:** Accepted.
- **Context:** The worker applies the selection rules to produce initial statuses. After a type correction, the rules must re-suggest a status while the user waits (FR-13), and every result must record the rule-set version (FR-25).
- **Decision:** The rule engine is a pure-Python, versioned library in the shared domain package (C3), called in-process by both the worker and the API.
- **Alternatives:** Rules only in the worker (a type correction would wait behind other users' AI jobs); a separate rules service (an extra process and contract without need).
- **Trade-offs / Consequences:** One rule set, no drift between worker and API, and instant re-suggestions. Rule changes require restarting both processes, which also keeps the rule-set version consistent.
- **Validation:** Rule unit and regression tests (Phase 7 plan) using the 13 rule-development pairs.

### ADR-012 — Synchronous Export Generation

- **Status:** Accepted.
- **Context:** Exports (annotated PDF, CSV of all items, CSV of Include items) need no AI and are usually quick, but a large annotated drawing may take longer.
- **Decision:** Exports are generated synchronously by the API when requested. Simple PDF and CSV exports aim for under 3 s (NFR-02). Large or complex annotated exports are measured separately (NFR-15, provisional), with the simple vs large/complex criteria set during Phase 4. Exports must not slow other users' interactive actions below NFR-02.
- **Alternatives:** Export as a background job (never at risk of the 3 s target, but another job type and polling for a usually fast task).
- **Trade-offs / Consequences:** Simple, and the user gets the file immediately. CPU-heavy PDF work in a thread could slow other requests.
- **Validation:** Phase 4 export timing and interactive latency during export (OQ11). Fallback: more Uvicorn processes, or move export to a job.

### ADR-013 — Python 3.13, uv, AI Dependency Group and Version Policy

- **Status:** Accepted.
- **Context:** Reproducible setup is required (NFR-11). AI libraries are heavy and must not load into the API process. PaddlePaddle has no macOS Apple-silicon wheels for Python 3.14.
- **Decision:** Python 3.13 managed by uv, with `pyproject.toml` and `uv.lock`. AI libraries are in a separate `ai` dependency group; a test checks that the API never imports AI modules. The specification states major.minor versions; lockfiles pin exact versions, which are recorded in Phase 4 evidence. A separate worker environment is created only if Phase 3 finds library conflicts.
- **Alternatives:** Python 3.12 (widest AI support, older) or 3.14 (newest, blocks PaddleOCR on this Mac); a separate worker virtual environment from the start (shared code installed twice); no separation (API may load AI libraries); exact patch versions fixed now (likely stale by implementation).
- **Trade-offs / Consequences:** Keeps the proposal's OCR candidate open and the API light. May need revisiting if a Phase 3 model requires another Python version (OQ14).
- **Validation:** Clean-checkout setup test (Phase 6); exact versions recorded in Phase 4.

### ADR-014 — SQLAlchemy 2.1 and Alembic

- **Status:** Accepted.
- **Context:** The schema will evolve across phases, and database code must be testable.
- **Decision:** SQLAlchemy 2.1 ORM with Alembic 1.20 migrations, using the psycopg 3 driver (the same driver as Procrastinate).
- **Alternatives:** SQLModel (thinner, Pydantic-style, lags SQLAlchemy releases); raw SQL with psycopg (full control, migrations and mapping by hand).
- **Trade-offs / Consequences:** Standard tooling with versioned schema changes. An extra layer to learn.
- **Validation:** Phase 4 integration test.

---

## 6. Phase 1 Amendments Approved During Phase 2 (2026-10-26)

| Item | Before | After | Reason |
|---|---|---|---|
| NFR-02 | p95 < 3 s for non-AI actions with 6 sessions while AI jobs run | p95 < 3 s for normal interactive web/API actions with 6 sessions while AI jobs run. Simple PDF and CSV exports also aim to finish within 3 s. | Export is a non-AI action and was covered by the original wording, but large annotated exports may not reliably meet 3 s |
| NFR-15 (new) | – | Provisional: large or complex annotated P&ID exports are excluded from the 3 s target and measured separately. The simple vs large/complex criteria and the target are set during Phase 4. Exports must not degrade other users' interactive actions below NFR-02. | As above |
| Scope | Upload of scanned P&ID PDFs/images | Upload of scanned P&ID PDFs | All department inputs are PDFs |
| FR-01 | PDF/PNG/JPG/TIFF | PDF only (other limits unchanged) | As above; removes image-handling code and a dependency |
| A5 | The annotated output is a PDF even when the input was an image | Withdrawn (PDF-only input) | No image inputs remain |

---

## 7. Open Questions Added in Phase 2

| ID | Question | When |
|---|---|---|
| OQ9 | Procrastinate with PostgreSQL 18, psycopg 3 and Python 3.13; running synchronous AI tasks; stalled-job detection after a crash or restart | Phase 4 |
| OQ10 | Enforcement mechanism for the 10-minute per-drawing limit | Phase 4 |
| OQ11 | Simple vs large/complex export criteria and the NFR-15 target; interactive latency while an export runs (fallback: more Uvicorn processes or an export job) | Phase 4 |
| OQ12 | Browser memory and clarity with the full-resolution canonical PNG; trigger for the tile fallback | Phase 4 |
| OQ13 | Canonical render DPI, guided by the native resolution of the scanned page images. *Closed in Phase 3: min(native, 300 DPI), ADR-022.* | Phase 3 |
| OQ14 | Python 3.13 compatibility of the selected models; whether the Stage-3 method needs a separate local model process (would need a new ADR). *Closed in Phase 3: all selected libraries support Python 3.13 on Apple silicon; no separate model process. The in-process library check continues as OQ19.* | Phase 3 |
| OQ15 | Drawing creation and job deferral in one transaction | Phase 4 |
| OQ16 | Pixel ↔ PDF-point round-trip accuracy with PyMuPDF on real scans, including rotated pages | Phase 4 |

OQ5 (final number of worker processes) remains open from Phase 1 and is resolved in Phase 4.

---

## 8. Decision Log (Q&A, 2026-10-26)

P2-D1 modular monolith · P2-D2 React + TS + react-konva · P2-D3 PostgreSQL 18 · P2-D4 FastAPI · P2-D5 Procrastinate (owner's decision) · P2-D6 one job per drawing · P2-D7 N worker processes, N = 1 initially · P2-D8 polling ~2 s · P2-D9 no automatic retry · P2-D10 10-minute limit · P2-D11 fair interleave · P2-D12 HttpOnly cookie, hash stored · P2-D13 application-layer isolation + tests, 404 for foreign resources · P2-D14 sliding 7-day cookie · P2-D15 local filesystem, UUID paths · P2-D16 shared rule engine · P2-D17 Python 3.13 · P2-D18 SQLAlchemy 2.1 + Alembic · P2-D19 synchronous export (with performance clarification) · P2-D20 major.minor + lockfiles · P2-D21 NFR-02 amended, NFR-15 added · P2-D22 canonical PNG, two-level display, tile fallback, A3 or smaller · P2-D23 periodic cleanup task · P2-D24 `ai` dependency group · P2-D25 components C1–C10 accepted · P2-D26 drawing row is status source of truth · P2-D27 14 focused ADRs, MADR-lite · P2-D28 Uvicorn; PyMuPDF only, no Pillow · P2-D29 PDF-only uploads (FR-01, scope, A5 amended; no limitation note) · P2-D30 TanStack Query + React Router.

---

## 9. Amendments Approved During Phase 3 (2026-10-26)

Approved by the project owner together with the Phase 3 specification (`Phase3_AI_ML_Architecture.md`, Section 13). Original wording is kept above.

| Item | Before | After | Reason |
|---|---|---|---|
| §4.3 page sizes | Most department drawings are A3 or smaller | ST drawings are A3; about half of the GT drawings are A1 or larger at about 400 DPI. A1 canonical images are about 70 MP at 300 DPI; the tile display is likely needed for them (OQ12). | Read-only metadata scan of the owner's PDFs |
| ADR-010 | No other image library unless Phase 3 or 4 shows a need | OpenCV (headless), scikit-image and skan are added to the `ai` dependency group for preprocessing and Stage 3 line tracing. Pillow arrives indirectly through `rfdetr` and `transformers`. The API process still uses PyMuPDF only. | Need shown in Phase 3 (ADR-021) |
| OQ13 | Render DPI open | Closed: min(native, 300 DPI) (ADR-022) | Phase 3 decision |
| OQ14 | Python 3.13 compatibility; possible separate model process | Closed: all selected libraries support Python 3.13 on Apple silicon; all models run in-process in the worker (ADR-001 unchanged) | Phase 3 decision |
| §1 AI models row | Decided in Phase 3 | See `Phase3_AI_ML_Architecture.md` §4.1 | Phase 3 decision |
