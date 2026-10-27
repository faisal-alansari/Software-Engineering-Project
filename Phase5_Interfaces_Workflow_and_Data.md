# Phase 5 Specification — Interfaces, Workflow & Data Architecture

**Project:** AI-Assisted P&ID Equipment Scope Identification and Annotation System
**Phase:** 5 of 8 (New Architecture Checklist): Interfaces, Workflow & Data Architecture only
**Status:** Approved by the project owner on 2026-10-27, including the assistant's proposals P5-D16 to P5-D22.
**Not decided here:** ports, process supervision, backups, CSRF hardening and log format (Phase 6); test cases and the study protocol (Phase 7); all diagrams (Phase 8, owner decision P5-D4).

## Context

Phase 2 fixed the components (C1–C10), the communication mechanisms and the ADRs. Phase 3 fixed the AI pipeline and its internal output formats (Phase 3 §4.3). Phase 4 (TV2) measured that FastAPI, PostgreSQL 18 and Procrastinate work together, including failure cases. Phase 5 turns this into implementable contracts. It covers the REST API, the job interface, the drawing and item workflow, the database schema with transaction boundaries, and the data flow with storage, retention and deletion (rubric C and E).

This document refers to earlier decisions instead of repeating them: ADR-002 (FastAPI), ADR-004 (Procrastinate), ADR-007 (polling), ADR-008 (sessions), ADR-009 (file store), ADR-010 (canonical PNG and coordinates), ADR-011 (rule engine), ADR-012 (synchronous export), and report sections B.4–B.6.

Sources: `New Architecture Checklist.md`, `Architecture_Deliverable_Rubric.md`, the Phase 1–4 specifications, `history.md`, and the TV2 prototype (`architecture_deliverable/Technical_Validation_2/tv2app/`). The prototype's four tables and its error behaviour are a tested subset of this design.

---

## 1. Decisions Taken in Phase 5

| # | Decision | By |
|---|---|---|
| P5-D1 | **Last write wins** when the same item is edited twice at once (for example from two tabs). Both edits stay in the change log. A version check was not chosen: there are few users, so simplicity is preferred. | Owner |
| P5-D2 | Drawing states: Queued, Processing, Failed, In review, Approved, Exported. "Saved for later" means staying In review, because every edit is saved immediately. The first export moves Approved → Exported. | Owner |
| P5-D3 | On reopen, export records are kept and marked `outdated`, and their files are deleted, so an outdated annotated PDF cannot reach the VR team. | Owner |
| P5-D4 | No diagrams in Phase 5. The sequence, ER and data-flow diagrams are drawn in Phase 8 from Sections 5.4, 6 and 7. | Owner |
| P5-D5 | Exports are per drawing (one PDF page) only | Owner |
| P5-D6 | One `item` table holds the system and user values side by side | Owner |
| P5-D7 | CSV exports carry the final status only, with a minimal column set (Section 4.6) | Owner |
| P5-D8 | No idempotency keys. Workflow actions are idempotent by state, and the UI disables a button while its request is in flight. | Owner |
| P5-D9 | A user can delete one uploaded file (all its drawings, items and exports), in addition to "Delete my data" | Owner |
| P5-D10 | After a type correction, the re-suggested status is applied immediately (`status_source = resuggested`), and the user can change it | Owner |
| P5-D11 | All routes are under `/api/v1`. Every error uses one body with a fixed code. | Owner |
| P5-D12 | The AI's intermediate results (`PipelineResult`) are stored as one JSON file per pipeline run. The database stores the path and hash. | Owner |
| P5-D13 | An upload containing any invalid file is rejected as a whole. The error names the file and the reason, and nothing is stored. | Owner |
| P5-D14 | Deletion is allowed while a drawing is Queued or Processing. Queued jobs are cancelled, and a running job discards its result. | Owner |
| P5-D15 | The system records timing events for the manual vs AI-assisted study, and the owner can download them as a CSV before the 7-day cleanup | Owner |
| P5-D16 | No "Uploaded" drawing state: a drawing and its job are created in one transaction (TV2, OQ15), so a drawing starts as Queued. The upload time is kept on the file record. | Assistant proposal, approved by owner |
| P5-D17 | "Reopen" is an action, not a state. It is allowed from Approved and Exported. | Assistant proposal, approved by owner |
| P5-D18 | Items can be edited only while the drawing is In review | Assistant proposal, approved by owner |
| P5-D19 | The `hidden` flag ("Not equipment") is also used to remove user-added items. Single items are never hard-deleted. | Assistant proposal, approved by owner |
| P5-D20 | FR-24 counters are computed on request from the items and the change log. They are not stored. | Assistant proposal, approved by owner |
| P5-D21 | Type re-suggestion runs rule Stages 1–2 in the API with the item's stored text evidence. Stage 3 is not re-run, so a result that needs context is Review. | Assistant proposal, approved by owner |
| P5-D22 | The worker records the page images on the drawing as soon as rendering succeeds, so a drawing that fails later can still be reviewed manually | Assistant proposal, approved by owner |

---

## 2. Interfaces Overview

| ID | Interface | Caller → consumer | Mechanism | Sync / async | Why (ADR) |
|---|---|---|---|---|---|
| I1 | Web API | C1 Web UI (TanStack Query) → C2 API | REST/JSON over HTTP on the local network; multipart for uploads | Synchronous request/response | ADR-002 |
| I2 | Status polling | C1 → C2 `GET /api/v1/drawings` | REST, about every 2 s while `active` is true | Asynchronous result through synchronous polls | ADR-007 |
| I3 | Job hand-off | C2 (defer) → C4 worker (fetch) | Procrastinate on PostgreSQL (`procrastinate_*` tables, LISTEN/NOTIFY) | Asynchronous | ADR-004 |
| I4 | Rule engine | C2 and C4 → C3 | In-process Python call | Synchronous | ADR-011 |
| I5 | AI pipeline | C4 → C5 | In-process call returning a Pydantic `PipelineResult` (Phase 3 §4.3) | Synchronous inside the job | ADR-001 |
| I6 | Persistence | C2, C4 → C6 database, C7 file store | SQL through SQLAlchemy 2.1 / psycopg 3; local file I/O | Synchronous | ADR-003, ADR-009 |

I1 is the only interface that crosses a process and trust boundary from the user's browser. I3 crosses between the API and worker processes through the database. I4 and I5 are function interfaces inside one process: their contracts are Python types, and they have no network timeouts or retries.

---

## 3. Common Contract for the Web API (I1)

These rules apply to every endpoint in Section 4 unless the endpoint says otherwise.

### 3.1 Protocol and format

- HTTP/1.1 between the browser and Uvicorn on the local network. TLS and ports are decided in Phase 6.
- Requests and responses are JSON (UTF-8), except uploads (`multipart/form-data`), page images (`image/png`) and export files.
- Request and response bodies are Pydantic 2.14 models. Unknown request fields are rejected (`extra="forbid"`). FastAPI publishes the OpenAPI document at `/api/v1/openapi.json`. That document is the formal contract, and this section is its design.
- IDs are UUIDs. Times are ISO 8601 in UTC. Page numbers start at 1.
- Boxes are `[x0, y0, x1, y1]` integers in canonical-image pixels (B.6), with `0 ≤ x0 < x1 ≤ width_px` and `0 ≤ y0 < y1 ≤ height_px`.

### 3.2 Authentication and authorisation

- There are no user accounts. Every route resolves the anonymous session from the `HttpOnly; SameSite=Lax` cookie (ADR-008). A missing, unknown or expired cookie creates a new empty session.
- Every request renews the cookie and `user_session.last_activity` (sliding 7 days).
- Every resource is looked up through the session-scoped data-access layer. A resource of another session gives **404 `not_found`**, never 403.
- All users have the same permissions, so there are no roles to check.

### 3.3 Error body and codes

Every error returns the same body:

```json
{"error": {"code": "approval_blocked",
           "message": "3 items are still Review. Resolve them before approval.",
           "details": {"unresolved_count": 3, "item_ids": ["…", "…", "…"]}}}
```

| Code | HTTP | When |
|---|---|---|
| `validation_error` | 422 | Bad or missing field, unknown field, box outside the image or with x0 ≥ x1, unknown equipment type, KKS longer than 40 characters, Review set on a user-added item |
| `too_many_files` | 422 | More than 5 files in one upload |
| `too_many_pages` | 422 | A file with more than 10 pages (details: `file_name`, `page_count`) |
| `invalid_pdf` | 422 | The file starts with `%PDF-` but PyMuPDF cannot open it (details: `file_name`) |
| `file_too_large` | 413 | A file over 20 MB, or a request body over 100 MB (details: `file_name`) |
| `unsupported_file_type` | 415 | The file does not start with `%PDF-` (details: `file_name`) |
| `not_found` | 404 | The resource does not exist or belongs to another session |
| `illegal_transition` | 409 | The action is not allowed in the drawing's current state (details: `current_status`, `allowed_actions`) |
| `approval_blocked` | 409 | Review items remain, or a required acknowledgement is missing (details: `unresolved_count`, `item_ids`, `missing_acknowledgements`) |
| `no_page_image` | 409 | Manual review was requested, but the page was never rendered |
| `busy` | 409 | A row lock was not obtained within `lock_timeout` (rare; the user repeats the action) |
| `export_outdated` | 410 | The export file was deleted on reopen |
| `database_unavailable` | 503 | PostgreSQL is not reachable or a statement timed out |
| `internal_error` | 500 | Any unexpected error. It is logged with a request ID, the message contains no internal detail, and the API keeps running. |

FastAPI's own validation errors are converted to `validation_error`, with the failing fields listed in `details.fields`.

### 3.4 Timeouts

| Where | Value | Effect |
|---|---|---|
| Browser, normal requests | 30 s | Request aborted; message "server did not respond" |
| Browser, uploads | 120 s | As above; nothing is stored unless the transaction committed |
| API database connections | `statement_timeout` 10 s, `lock_timeout` 3 s | 503 `database_unavailable` or 409 `busy` |
| Job (per drawing) | 10 min, enforced by the watchdog (TV2) | Drawing Failed, "timed out" |

All interactive actions are designed for the NFR-02 target (p95 < 3 s). TV2 measured p95 = 0.236 s under load, and export times of at most 0.15 s.

### 3.5 Retries and idempotency

| Request type | Client retry | Idempotent? |
|---|---|---|
| GET | Up to 2 retries with backoff (1 s, 3 s) on network errors and 503 (TanStack Query) | Yes (safe) |
| PATCH item | Never automatic | Yes: sending the same body again gives the same item. A change to the same value is not logged. |
| POST approve / reopen / retry / manual-review / export | Never automatic | By state: a repeat on an already-completed action returns 200 with the current state, or 409 with `allowed_actions` |
| POST upload, POST item (Manual Add) | Never automatic | No. The UI disables the button while the request is in flight (P5-D8). A duplicate upload can be removed with `DELETE /files/{id}`. |
| DELETE | Never automatic | A repeat gives 404 |

The server never retries jobs automatically (ADR-004). The user chooses Retry or manual review.

### 3.6 Versioning

- **API:** the `/api/v1` path prefix. Within v1, changes are additive only (new optional fields, new endpoints). A breaking change would become `/api/v2`. The UI and API are built and released together from one repository (Phase 6), so a single version runs at a time.
- **CSV layout:** versioned separately (`csv_layout_version`, starting at 1). The version is stored with each export record and is part of the file name.
- **Database schema:** Alembic revisions (ADR-014).
- **`PipelineResult` JSON:** carries `schema_version`.

### 3.7 Concurrency

Last write wins at item level (P5-D1). Row locks still protect the workflow: an edit takes a shared lock on the drawing, and approval takes an exclusive lock (Section 7.3), so no edit can land after the approval check. After every change, the UI re-fetches the affected data, so the preview always shows the stored state (FR-16).

---

## 4. Web API Endpoints (`/api/v1`)

Caller: C1 Web UI. Consumer: the C2 module named in each table. Authentication, errors, timeouts and versioning follow Section 3. Only endpoint-specific errors are listed. `503 database_unavailable` and `500 internal_error` can occur on every endpoint.

### 4.1 Endpoint list

| # | Method and path | C2 module | Purpose | Requirement |
|---|---|---|---|---|
| E1 | `POST /files` | C2.2 Upload | Upload 1–5 PDFs; create drawings and jobs | FR-01, FR-02 |
| E2 | `GET /files` | C2.2 | List the session's files | – |
| E3 | `DELETE /files/{file_id}` | C2.6 Deletion | Delete one file and everything derived from it | P5-D9, P5-D14 |
| E4 | `GET /drawings` | C2.4 Workflow | Drawing list and status (polling) | FR-03 |
| E5 | `GET /drawings/{drawing_id}` | C2.4 | Drawing detail, allowed actions, warnings | FR-16, FR-18 |
| E6 | `GET /drawings/{drawing_id}/image?level=overview\|full` | C2.7 File delivery | Overview or full-resolution page image | B.6 |
| E7 | `POST /drawings/{drawing_id}/open` | C2.4 | Records that the review screen was opened (study timing) | P5-D15 |
| E8 | `GET /drawings/{drawing_id}/items` | C2.3 Review | All items with their decisions | FR-07, FR-16 |
| E9 | `POST /drawings/{drawing_id}/items` | C2.3 | Manual Add | FR-10 |
| E10 | `PATCH /items/{item_id}` | C2.3 | Change status, box, type, KKS, or "Not equipment" | FR-09, FR-11 to FR-14 |
| E11 | `GET /items/{item_id}/changes` | C2.3 | The item's change log | FR-15 |
| E12 | `POST /drawings/{drawing_id}/approve` | C2.4 | Approval with the gate | FR-18 |
| E13 | `POST /drawings/{drawing_id}/reopen` | C2.4 | Reopen an approved or exported drawing | FR-19 |
| E14 | `POST /drawings/{drawing_id}/retry` | C2.4 | Retry a failed drawing | FR-21 |
| E15 | `POST /drawings/{drawing_id}/manual-review` | C2.4 | Review a failed drawing manually | FR-21 |
| E16 | `POST /drawings/{drawing_id}/exports` | C2.5 Export | Create an export | FR-20 |
| E17 | `GET /drawings/{drawing_id}/exports` | C2.5 | List exports, current and outdated | FR-19, FR-20 |
| E18 | `GET /exports/{export_id}/file` | C2.7 | Download an export file | FR-20 |
| E19 | `GET /session` | C2.1 Session | Session information and FR-24 counters | FR-24 |
| E20 | `GET /session/study-export` | C2.1 | Study timing CSV | P5-D15 |
| E21 | `DELETE /session` | C2.6 | "Delete my data" | FR-22 |
| E22 | `GET /health` | C2 | Liveness and database check (details in Phase 6) | NFR-13 |

### 4.2 Shared response models

**`FileOut`**

| Field | Type | Notes |
|---|---|---|
| `id` | UUID | |
| `name` | string | Original file name, kept as metadata only and never used in a path (ADR-009) |
| `size_bytes`, `page_count` | int | |
| `uploaded_at` | datetime | |
| `drawings` | `DrawingSummary[]` | One per page |

**`DrawingSummary`** (returned by E1 and E4; kept small for polling)

| Field | Type | Notes |
|---|---|---|
| `id`, `file_id` | UUID | |
| `file_name` | string | |
| `page_no` | int | 1-based |
| `status` | enum | `Queued`, `Processing`, `Failed`, `In review`, `Approved`, `Exported` |
| `error` | `{code, message}` or null | For Failed, for example `{"code": "timed_out", "message": "Processing stopped after 10 minutes"}` |
| `counts` | `{include, exclude, review, hidden}` | Counts of visible items by current status; `hidden` is counted separately |
| `updated_at` | datetime | |

**`DrawingDetail`** = `DrawingSummary` plus the following fields:

| Field | Type | Notes |
|---|---|---|
| `image` | `{width_px, height_px, render_dpi, overview_scale}` or null | Null until the page is rendered. `overview_scale` = overview DPI ÷ canonical DPI. |
| `allowed_actions` | string[] | Any of `edit`, `approve`, `reopen`, `retry`, `manual_review`, `export`. The UI shows only these buttons. |
| `warnings` | `{include_without_kks: int, unresolved_review: int}` | Shown in the approval dialog |
| `latest_run` | `{attempt, status, started_at, finished_at, skipped_steps[], versions}` or null | `skipped_steps` explains Review items, for example "Stage 3 time budget exceeded"; `versions` per FR-25 |
| `exports` | `ExportOut[]` | |

**`ItemOut`**

| Field | Type | Notes |
|---|---|---|
| `id`, `drawing_id` | UUID | |
| `source` | `detected` / `user` | |
| `type` | `{detected, corrected, effective}` | Project-type codes (Section 4.5); `effective` = corrected if set, otherwise detected |
| `bbox` | `{original, user, effective}` | `original` is null for user-added items |
| `score` | float or null | Detector confidence; null for user-added items |
| `kks` | `{ocr, ocr_score, ambiguous, user, effective}` | `effective` = `user` if set, otherwise `ocr` if not ambiguous, otherwise null |
| `tag_bbox` | box or null | Location of the OCR tag. Used to mark the tag in the annotated PDF. |
| `status` | `Include` / `Exclude` / `Review` | Current status |
| `status_source` | `system` / `resuggested` / `user` | |
| `decision` | `{stage, rule_ids[], reason, missing_evidence[]}` | Explains the current status. Stage is null when `status_source = user`. |
| `initial` | `{status, stage, rule_ids[], reason, missing_evidence[]}` or null | The pipeline's first decision, never changed (FR-07, FR-09); null for user-added items |
| `hidden` | bool | "Not equipment" (FR-12) |
| `changed_by_user` | bool | True if any field was edited; drives the "user-confirmed" style (FR-16) |
| `updated_at` | datetime | |

**`ExportOut`**

| Field | Type | Notes |
|---|---|---|
| `id` | UUID | |
| `kind` | `annotated_pdf` / `csv_all` / `csv_include` | |
| `status` | `current` / `outdated` | |
| `file_name` | string | For example `P-101_p1_annotated.pdf` or `P-101_p1_all_v1.csv` |
| `size_bytes`, `item_count` | int | |
| `sha256` | string | |
| `created_at`, `outdated_at` | datetime | |
| `download_url` | string or null | Null when outdated |

### 4.3 Endpoint contracts

**E1 `POST /files` — upload**

| Aspect | Contract |
|---|---|
| Request | `multipart/form-data`, field `files` repeated 1–5 times |
| Validation (all files, before anything is stored) | Count ≤ 5; each ≤ 20 MB and the body ≤ 100 MB; `%PDF-` signature; opens in PyMuPDF; ≤ 10 pages (page count read without rendering) |
| Success | **201** `{"files": FileOut[]}`. Each drawing is `Queued`. |
| Errors | 413 `file_too_large`, 415 `unsupported_file_type`, 422 `too_many_files` / `too_many_pages` / `invalid_pdf`. The **whole request** is rejected and nothing is stored (P5-D13). The first failing file is named in `details.file_name`. |
| Side effects | Transaction T1 (Section 7.3). One `process_drawing` job per page, with fair-interleave priority (B.4). |
| Timeout / retry | 120 s; never retried automatically |

**E2 `GET /files`** → 200 `FileOut[]`, newest first.

**E3 `DELETE /files/{file_id}`** → 204. Cancels the file's queued jobs and deletes its rows (cascade), then its files (transaction T10). Allowed in any state (P5-D14). Errors: 404.

**E4 `GET /drawings` — list and polling**

| Aspect | Contract |
|---|---|
| Success | 200 `{"active": bool, "drawings": DrawingSummary[]}`, ordered by upload time, then page |
| `active` | True while any drawing of the session is Queued or Processing. The UI polls about every 2 s while it is true and stops when it becomes false (ADR-007). |
| Cost | One indexed query on `drawing (session_id, status)` plus grouped item counts |

**E5 `GET /drawings/{drawing_id}`** → 200 `DrawingDetail`. Errors: 404.

**E6 `GET /drawings/{drawing_id}/image?level=overview|full`**

| Aspect | Contract |
|---|---|
| Success | 200 `image/png`, `Cache-Control: private, max-age=86400`, `ETag` = the file's SHA-256. Page images never change after rendering, so the browser can cache them. |
| Errors | 404; 409 `no_page_image` if the page is not rendered yet; 422 for another `level` value |

**E7 `POST /drawings/{drawing_id}/open`** → 204. Called by the review screen when it opens. It adds a `review_opened` event (study timing, P5-D15). Allowed in every state except Queued and Processing (409 there). Errors: 404, 409.

**E8 `GET /drawings/{drawing_id}/items?include_hidden=true|false`** → 200 `ItemOut[]`. By default, hidden items are included, so that "Not equipment" can be undone. Errors: 404.

**E9 `POST /drawings/{drawing_id}/items` — Manual Add (FR-10)**

| Aspect | Contract |
|---|---|
| Request | `{"bbox_px": [x0, y0, x1, y1], "type": "<project type>", "status": "Include" \| "Exclude", "kks": "<string>" (optional, ≤ 40 characters)}` |
| Success | 201 `ItemOut` with `source = user`, `status_source = user` and `initial = null` |
| Errors | 404; 409 `illegal_transition` if the drawing is not In review; 422 (box outside the image, unknown type, Review requested: a user-added item is Include or Exclude only, A3) |
| Side effects | Transaction T5; change-log row `created` |

**E10 `PATCH /items/{item_id}` — review edits**

| Aspect | Contract |
|---|---|
| Request | `ItemPatch`, any non-empty subset of: `status` (`Include`/`Exclude`/`Review`; not Review for a user-added item), `bbox_px`, `type`, `kks` (string ≤ 40 characters, or null to clear the user value and fall back to OCR), `hidden` (bool) |
| Rules | `status` → `status_source = user`. `type` → `corrected_type` is set, and C3 runs Stages 1–2 for the new type with the item's stored text evidence. The result is applied with `status_source = resuggested` and the new `rule_ids` and `reason` (P5-D10, P5-D21). If `status` and `type` arrive in the same request, the explicit `status` wins. `bbox_px` sets `bbox_user`; the original box is kept. `hidden` hides or restores the item. |
| Success | 200 `ItemOut` (the full stored state after the change) |
| Errors | 404; 409 `illegal_transition` (drawing not In review); 422 |
| Side effects | Transaction T5; one change-log row per changed field |
| Concurrency | Last write wins (P5-D1) |

**E11 `GET /items/{item_id}/changes`** → 200 `[{field, old, new, at}]`, oldest first. Errors: 404.

**E12 `POST /drawings/{drawing_id}/approve` — approval gate (FR-18)**

| Aspect | Contract |
|---|---|
| Request | `{"missed_equipment_checked": true, "missing_kks_acknowledged": bool}` |
| Gate | Drawing is In review **and** no visible item has status Review **and** `missed_equipment_checked` is true **and**, if any visible Include item has no effective KKS, `missing_kks_acknowledged` is true |
| Success | 200 `DrawingDetail` with status Approved. If the drawing is already Approved or Exported, the current state is returned (idempotent by state). |
| Errors | 404; 409 `approval_blocked` (details: `unresolved_count`, `item_ids`, `missing_acknowledgements`); 409 `illegal_transition` from Queued, Processing or Failed |
| Side effects | Transaction T6; `approved` event with the acknowledgements and the warning counts |

**E13 `POST /drawings/{drawing_id}/reopen` (FR-19)** → 200 `DrawingDetail` (In review). Current exports become `outdated`, and their files are deleted after commit (P5-D3, T7). If the drawing is already In review, the current state is returned. Errors: 404, 409 from other states.

**E14 `POST /drawings/{drawing_id}/retry` (FR-21)** → 202 `DrawingDetail` (Queued). Only from Failed, with a new job deferred in the same transaction (T9). A repeat while Queued returns the current state. Errors: 404, 409.

**E15 `POST /drawings/{drawing_id}/manual-review` (FR-21)** → 200 `DrawingDetail` (In review, with no detected items). Only from Failed, and only if the page image exists (P5-D22). Errors: 404, 409 `illegal_transition`, 409 `no_page_image`.

**E16 `POST /drawings/{drawing_id}/exports` (FR-20)**

| Aspect | Contract |
|---|---|
| Request | `{"kind": "annotated_pdf" \| "csv_all" \| "csv_include"}` |
| Allowed | The drawing is Approved or Exported |
| Success | 201 `ExportOut`. If a current export of that kind already exists, 200 with that export. The drawing cannot change while Approved or Exported, so the file would be identical. |
| Errors | 404; 409 `illegal_transition`; 500 `internal_error` if generation fails (the drawing stays as it was, and the user can try again) |
| Side effects | Transaction T8; the first export moves Approved → Exported; `exported` event |
| Timing | Synchronous (ADR-012); measured ≤ 0.15 s for an A1 annotated PDF and 4 ms for a CSV (TV2) |

**E17 `GET /drawings/{drawing_id}/exports`** → 200 `ExportOut[]`, including outdated records. Errors: 404.

**E18 `GET /exports/{export_id}/file`** → 200 with `Content-Disposition: attachment; filename="…"`, and `application/pdf` or `text/csv; charset=utf-8`. Errors: 404; 410 `export_outdated`.

**E19 `GET /session`** → 200 `{"created_at", "expires_at", "counters": {...}}`. `expires_at` = `last_activity` + 7 days. The counters (FR-24, computed on request, P5-D20):

| Counter | Definition |
|---|---|
| `exclude_to_include` | Change-log status changes from Exclude to Include, per drawing, per session, and per rule (the item's `initial.rule_ids`) |
| `review_rate` | Detected items with initial status Review ÷ all detected items |
| `correction_rate` | Detected items whose current status differs from the initial status ÷ all detected items |

**E20 `GET /session/study-export`** → 200 `text/csv`. One row per drawing-event and per change-log entry, with the columns `drawing_id, page_no, event, field, at`. It contains no file names, KKS values or boxes. Phase 7 derives total review time and correction time from it.

**E21 `DELETE /session`** → 204. Cancels queued jobs and deletes all rows and files of the session (T10). A new empty session cookie is issued. Allowed at any time (FR-22, P5-D14).

**E22 `GET /health`** → 200 `{"status": "ok", "database": "ok"}` or 503. It requires no session and creates none. Phase 6 adds the worker check.

### 4.4 Request and response examples

The examples use fictional names and KKS codes. They contain no company content.

**Upload (E1)**

```http
POST /api/v1/files HTTP/1.1
Cookie: pid_session=…
Content-Type: multipart/form-data; boundary=----b

------b
Content-Disposition: form-data; name="files"; filename="P-101.pdf"
Content-Type: application/pdf

%PDF-1.7 …
------b--
```

```json
HTTP/1.1 201 Created
{"files": [{
  "id": "6f1c2a9e-3b7d-4c11-9a52-0e8d1f4b7c20",
  "name": "P-101.pdf", "size_bytes": 4718233, "page_count": 2,
  "uploaded_at": "2026-11-10T09:14:03Z",
  "drawings": [
    {"id": "b2e4c7d0-5a18-4f3e-8d61-7c9a0b2e4f13", "file_id": "6f1c2a9e-3b7d-4c11-9a52-0e8d1f4b7c20",
     "file_name": "P-101.pdf", "page_no": 1, "status": "Queued", "error": null,
     "counts": {"include": 0, "exclude": 0, "review": 0, "hidden": 0}, "updated_at": "2026-11-10T09:14:03Z"},
    {"id": "1d9f3e6a-8c2b-4a07-b5e4-3f6a9d1c8e72", "file_id": "6f1c2a9e-3b7d-4c11-9a52-0e8d1f4b7c20",
     "file_name": "P-101.pdf", "page_no": 2, "status": "Queued", "error": null,
     "counts": {"include": 0, "exclude": 0, "review": 0, "hidden": 0}, "updated_at": "2026-11-10T09:14:03Z"}]}]}
```

**Rejected upload (E1)**

```json
HTTP/1.1 415 Unsupported Media Type
{"error": {"code": "unsupported_file_type",
           "message": "P-102.png is not a PDF. Only PDF files are accepted. Nothing was uploaded.",
           "details": {"file_name": "P-102.png"}}}
```

**One item (E8)**

```json
{"id": "a3f19c42-6e0b-4d8a-9f15-2c7b8e1d0a64", "drawing_id": "b2e4c7d0-5a18-4f3e-8d61-7c9a0b2e4f13",
 "source": "detected",
 "type": {"detected": "manual_valve", "corrected": null, "effective": "manual_valve"},
 "bbox": {"original": [2210, 1408, 2268, 1450], "user": null, "effective": [2210, 1408, 2268, 1450]},
 "score": 0.82,
 "kks": {"ocr": "10LAB20AA101", "ocr_score": 0.91, "ambiguous": false, "user": null, "effective": "10LAB20AA101"},
 "tag_bbox": [2190, 1460, 2330, 1488],
 "status": "Review", "status_source": "system",
 "decision": {"stage": 3, "rule_ids": ["R22"], "reason": "Valve function could not be established",
              "missing_evidence": ["line connection"]},
 "initial": {"status": "Review", "stage": 3, "rule_ids": ["R22"],
             "reason": "Valve function could not be established", "missing_evidence": ["line connection"]},
 "hidden": false, "changed_by_user": false, "updated_at": "2026-11-10T09:16:40Z"}
```

**Type correction with re-suggestion (E10)**

```http
PATCH /api/v1/items/a3f19c42-6e0b-4d8a-9f15-2c7b8e1d0a64 HTTP/1.1
Content-Type: application/json

{"type": "actuated_valve"}
```

```json
HTTP/1.1 200 OK
{"id": "a3f19c42-6e0b-4d8a-9f15-2c7b8e1d0a64", "…": "…",
 "type": {"detected": "manual_valve", "corrected": "actuated_valve", "effective": "actuated_valve"},
 "status": "Include", "status_source": "resuggested",
 "decision": {"stage": 1, "rule_ids": ["R05"], "reason": "Actuated valve: included by type",
              "missing_evidence": []},
 "initial": {"status": "Review", "stage": 3, "rule_ids": ["R22"], "…": "…"},
 "changed_by_user": true, "updated_at": "2026-11-10T09:21:05Z"}
```

**Approval blocked (E12)**

```json
HTTP/1.1 409 Conflict
{"error": {"code": "approval_blocked",
           "message": "3 items are still Review. Resolve them before approval.",
           "details": {"unresolved_count": 3,
                       "item_ids": ["a3f19c42-…", "c81e07b5-…", "f0d2a6e9-…"],
                       "missing_acknowledgements": []}}}
```

**Export (E16)**

```json
HTTP/1.1 201 Created
{"id": "e7b05d31-2f4c-4e9a-8b16-5d0c3a7f9e28", "kind": "annotated_pdf", "status": "current",
 "file_name": "P-101_p1_annotated.pdf", "size_bytes": 1893544, "item_count": 41,
 "sha256": "9c1f…", "created_at": "2026-11-10T09:40:12Z", "outdated_at": null,
 "download_url": "/api/v1/exports/e7b05d31-2f4c-4e9a-8b16-5d0c3a7f9e28/file"}
```

### 4.5 Equipment type codes

The type codes are the project types of Phase 3 §5.1. They are used by `type`, Manual Add and the CSV:

`pump`, `tank_vessel`, `heater`, `heat_exchanger`, `filter`, `motor`, `actuated_valve`, `manual_valve`, `check_valve`, `relief_device`, `pipe_fitting`, `field_instrument`, `panel_instrument`, `terminal_box`, `other`.

`other` covers detector classes with no rule (for example Sight_glass, R22). The list is part of the versioned rule set (C3), and the API rejects unknown codes.

### 4.6 Export contents

| Kind | Contents |
|---|---|
| `annotated_pdf` | A copy of the original PDF page (the original is never modified) with one-colour vector marks around every visible **Include** item and its tag (`tag_bbox`). Tag text is never covered (FR-20). Pixel → PDF-point conversion and derotation per B.6, validated to ≤ 0.085 px (TV1). |
| `csv_all` | One row per visible item. All are Include or Exclude, because approval leaves no Review. |
| `csv_include` | Only the visible Include items |

CSV layout v1 (P5-D7): `file_name, page_no, type, kks, status, x0_pt, y0_pt, x1_pt, y1_pt`.
- `kks` is the effective KKS, or empty if there is none.
- `status` is the final status.
- Boxes are in PDF points of the page, so they match the annotated PDF.
- Hidden ("Not equipment") items never appear in an export.

---

## 5. Workflow and States

### 5.1 Drawing state machine

| From | Action | To | Actor | Guard | Side effects |
|---|---|---|---|---|---|
| – | Upload | Queued | API (E1) | All files valid | Job deferred in the same transaction; `queued` event |
| Queued | Job starts | Processing | Worker | The row still exists and is Queued | `pipeline_run` created; `processing_started` event |
| Processing | Pipeline finishes | In review | Worker | The row still exists | Items stored; `latest_run_id` set |
| Processing | Exception, watchdog time-out, or a stalled worker found by heartbeat | Failed | Worker / recovery task | – | Error code and message; run marked failed; `failed` event |
| Failed | Retry | Queued | API (E14) | – | New job and new run attempt; `retried` event |
| Failed | Manual review | In review | API (E15) | The page image exists | No detected items; `manual_review` event |
| In review | Edits (E9, E10) | In review | API | – | Change log |
| In review | Approve | Approved | API (E12) | Approval gate (E12) | `approved` event with the acknowledgements |
| Approved | First export | Exported | API (E16) | – | Export record; `exported` event |
| Approved / Exported | Reopen | In review | API (E13) | – | Exports → outdated, files deleted; `reopened` event |
| Any | Delete file or session | (removed) | API (E3, E21) / cleanup task | – | Queued job cancelled; a running job discards its result (P5-D14) |

Any other action returns 409 `illegal_transition` with `allowed_actions`. "Saved for later" (FR-17) needs no action: a drawing left In review keeps all saved edits and can be reopened within the session.

### 5.2 Item status lifecycle

- **Detected items** get `initial_*` from the pipeline (stage, rule IDs, reason, missing evidence). These values never change.
- **Current status:** `status`, `rule_ids`, `reason` and `status_source` start as a copy of the initial values with `status_source = system`.
  - A user status change sets `status_source = user`.
  - A type correction re-runs Stages 1–2 and sets `status_source = resuggested`.
  - The rule set version used is stored on the item.
- **User-added items** (Manual Add) have `source = user`, no initial decision, and status Include or Exclude only (A3).
- **Hidden items** ("Not equipment") keep all their values. They are excluded from counts, the approval gate, the overlays and the exports, and they can be restored.
- **Preview styles (FR-16):** colour by `status`; a "user-confirmed" style when `changed_by_user` is true.

### 5.3 Job states (I3)

| Procrastinate job status | Drawing status | Notes |
|---|---|---|
| `todo` | Queued | Waiting in the `drawings` queue |
| `doing` | Processing | One job at a time (N = 1, PR-5) |
| `succeeded` | In review | Also when Stages 2–3 were skipped (items left Review, FR-08) |
| `failed` | Failed | Pipeline exception, watchdog time-out, or a stalled job closed by heartbeat recovery |
| `cancelled` | (drawing deleted) | Queued job cancelled by a deletion |

Users only ever see drawing states. The drawing row is the status source of truth (B.4).

**Task contracts (I3):**

| Task | Arguments | Queue | Schedule / priority | Time limit | Retry |
|---|---|---|---|---|---|
| `process_drawing` | `drawing_id: str` (only the ID; the worker reads everything else from the database) | `drawings` | Fair interleave: a lower priority than that session's jobs already waiting (B.4) | 10 min (watchdog) | None |
| `recover_stalled` | – | `maintenance` | Every 10 s (TV2); queueing lock | – | – |
| `cleanup_expired_sessions` | – | `maintenance` | Hourly; queueing lock | – | – |

### 5.4 End-to-end interaction (basis for the Phase 8 sequence diagram)

**Main path:**
1. The user uploads a PDF. E1 validates it, stores the original, and in one transaction creates the drawings and defers their jobs.
2. The UI polls E4 every 2 s and shows Queued, then Processing.
3. The worker takes the job, renders the page and records the images (P5-D22). It then runs the AI pipeline and the rule stages, writes the `PipelineResult` file, and stores the items. The drawing becomes In review.
4. The polling response shows In review with `active = false`, and polling stops.
5. The user opens the review screen (E7, E5, E6, E8) and edits items (E9, E10). After each change the UI re-fetches the item and the drawing counts.
6. The user approves (E12) and creates exports (E16), then downloads them (E18).

**Failure paths:**

| Failure | Behaviour |
|---|---|
| Invalid upload | 413/415/422; nothing is stored (TV2 scenario) |
| Pipeline exception | Drawing Failed with a message; no automatic retry; the user retries (E14) or reviews manually (E15) (TV2) |
| Step hangs | The watchdog marks the drawing Failed ("timed out") and ends the worker; the supervisor restarts it (TV2, Phase 6) |
| Worker crash | At restart, heartbeat recovery marks the drawing Failed (37 s in TV2) |
| Stage 2/3 fails or exceeds its budget | Job still succeeds; affected items stay Review with a reason (FR-08) |
| Approval with Review items left | 409 `approval_blocked` with the item IDs |
| Database down | API 503 `database_unavailable`; the client retries GETs twice, then shows the message; the worker waits and reconnects (TV2) |
| Deletion during processing | Queued job cancelled; a running job finds its drawing gone and discards its result (T3) |

---

## 6. Database Schema (PostgreSQL 18; SQLAlchemy 2.1 ORM, Alembic migrations)

### 6.1 Entities and relationships

| Parent | Child | Cardinality | Foreign key | On parent delete |
|---|---|---|---|---|
| `user_session` | `source_file` | 1–N | `source_file.session_id` | Cascade |
| `source_file` | `drawing` | 1–N (one per page) | `drawing.file_id` | Cascade |
| `user_session` | `drawing` | 1–N | `drawing.session_id` (stored as well, for session-scoped queries) | Cascade |
| `drawing` | `pipeline_run` | 1–N (one per attempt) | `pipeline_run.drawing_id` | Cascade |
| `version_set` | `pipeline_run` | 1–N | `pipeline_run.version_set_id` | Restrict (version sets are never deleted) |
| `drawing` | `item` | 1–N | `item.drawing_id` | Cascade |
| `pipeline_run` | `item` | 1–N (null for user-added items) | `item.pipeline_run_id` | Set null |
| `item` | `change_log` | 1–N | `change_log.item_id` | Cascade |
| `drawing` | `drawing_event` | 1–N | `drawing_event.drawing_id` | Cascade |
| `drawing` | `export` | 1–N | `export.drawing_id` | Cascade |
| `drawing` | `pipeline_run` (latest) | N–1 | `drawing.latest_run_id` | Set null |
| `drawing` | Procrastinate job | N–1 | `drawing.job_id` (no foreign key: library-owned table) | – |

Deleting a `user_session` row removes everything the session owns in one cascade. Only `version_set` is shared across sessions, and it holds no drawing content.

### 6.2 Tables

Common conventions:
- UUID primary keys, generated by the application.
- `timestamptz` columns default to `now()`.
- Status fields are `text` with a CHECK constraint (easier to migrate than PostgreSQL enums).
- Boxes are `integer[4]` with a CHECK on the array length.

**`user_session`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | `session_id` |
| `token_hash` | char(64) NOT NULL UNIQUE | SHA-256 of the cookie token; the token itself is never stored (ADR-008) |
| `created_at`, `last_activity` | timestamptz NOT NULL | Index on `last_activity` for the cleanup task |

**`source_file`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | Also the stored file name |
| `session_id` | uuid NOT NULL FK | Indexed |
| `original_name` | text NOT NULL | Metadata only; confidential |
| `stored_path` | text NOT NULL | Relative to `<data_root>`, UUIDs only |
| `sha256` | char(64) NOT NULL | |
| `size_bytes`, `page_count` | integer NOT NULL | |
| `uploaded_at` | timestamptz NOT NULL | |

**`drawing`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | |
| `session_id` | uuid NOT NULL FK | |
| `file_id` | uuid NOT NULL FK | |
| `page_no` | integer NOT NULL | UNIQUE (`file_id`, `page_no`) |
| `status` | text NOT NULL | CHECK in (Queued, Processing, Failed, In review, Approved, Exported) |
| `error_code`, `error_message` | text NULL | Set when Failed |
| `job_id` | bigint NULL | Procrastinate job ID; indexed (used by stalled-job recovery) |
| `render_dpi`, `width_px`, `height_px` | integer NULL | Set at render (P5-D22) |
| `canonical_path`, `overview_path` | text NULL | Relative paths |
| `canonical_sha256`, `overview_sha256` | char(64) NULL | Used as ETags |
| `overview_scale` | real NULL | |
| `latest_run_id` | uuid NULL FK | |
| `created_at`, `updated_at` | timestamptz NOT NULL | |

Index: (`session_id`, `status`) for polling.

**`version_set`** (FR-25, NFR-10)

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | |
| `detector`, `major_detector`, `exemplars`, `ocr`, `rule_set`, `config`, `pipeline_code` | text NOT NULL | Each `identifier@revision#sha256` (Phase 3 §4.3) |
| `set_hash` | char(64) NOT NULL UNIQUE | Hash of all fields. Runs with the same versions share one row. |
| `created_at` | timestamptz NOT NULL | |

**`pipeline_run`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | |
| `drawing_id` | uuid NOT NULL FK | |
| `attempt` | integer NOT NULL | UNIQUE (`drawing_id`, `attempt`) |
| `version_set_id` | uuid NOT NULL FK | |
| `status` | text NOT NULL | CHECK in (running, succeeded, failed) |
| `started_at`, `finished_at` | timestamptz | |
| `timings` | jsonb | Seconds per pipeline step |
| `skipped_steps` | jsonb | For example `[{"step": "stage3", "reason": "time budget exceeded"}]` |
| `error` | text NULL | |
| `result_path`, `result_sha256` | text / char(64) NULL | The `PipelineResult` JSON file (P5-D12) |

**`item`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | |
| `drawing_id` | uuid NOT NULL FK | |
| `pipeline_run_id` | uuid NULL FK | Null for user-added items |
| `source` | text NOT NULL | CHECK in (detected, user) |
| `detected_type`, `corrected_type` | text NULL | |
| `score` | real NULL | |
| `bbox_original`, `bbox_user` | integer[4] NULL | |
| `kks_ocr` | text NULL | |
| `kks_ocr_score` | real NULL | |
| `kks_ambiguous` | boolean NOT NULL DEFAULT false | |
| `kks_user` | text NULL | |
| `tag_bbox` | integer[4] NULL | |
| `text_evidence` | jsonb NULL | Linked text tokens used by Stage 2 (instrument code, "not installed", filter text), so the API can re-suggest without the AI |
| `initial_status`, `initial_stage`, `initial_rule_ids`, `initial_reason`, `initial_missing_evidence` | text / smallint / text[] / text / text[] NULL | Never updated |
| `status` | text NOT NULL | CHECK in (Include, Exclude, Review) |
| `status_source` | text NOT NULL | CHECK in (system, resuggested, user) |
| `stage`, `rule_ids`, `reason`, `missing_evidence` | smallint / text[] / text / text[] | |
| `rule_set_version` | text NULL | |
| `hidden` | boolean NOT NULL DEFAULT false | |
| `changed_by_user` | boolean NOT NULL DEFAULT false | |
| `created_at`, `updated_at` | timestamptz NOT NULL | |

Constraints:
- CHECK (`source = 'detected'` OR `status <> 'Review'`): a user-added item is never Review (A3).
- CHECK (`source = 'user'` OR (`bbox_original` IS NOT NULL AND `initial_status` IS NOT NULL)).
- CHECK (`bbox_original` IS NOT NULL OR `bbox_user` IS NOT NULL).

Indexes:
- (`drawing_id`)
- partial (`drawing_id`, `status`) WHERE NOT `hidden`, for the approval gate and the counts

**`change_log`** (FR-15)

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial PK | |
| `item_id` | uuid NOT NULL FK | Indexed |
| `drawing_id` | uuid NOT NULL | Copied from the item for counters and study timing |
| `field` | text NOT NULL | CHECK in (created, status, bbox, type, kks, hidden) |
| `old_value`, `new_value` | jsonb NULL | For example `"Exclude"` → `"Include"`, or the box arrays |
| `at` | timestamptz NOT NULL | |

Index: (`drawing_id`, `at`).

**`drawing_event`**

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial PK | |
| `drawing_id` | uuid NOT NULL FK | |
| `kind` | text NOT NULL | CHECK in (queued, processing_started, failed, retried, manual_review, review_opened, approved, reopened, exported) |
| `details` | jsonb NULL | Acknowledgements and warning counts for `approved`; error code for `failed`; export kind for `exported` |
| `at` | timestamptz NOT NULL | |

Index: (`drawing_id`, `at`).

**`export`**

| Column | Type | Notes |
|---|---|---|
| `id` | uuid PK | |
| `drawing_id` | uuid NOT NULL FK | |
| `kind` | text NOT NULL | CHECK in (annotated_pdf, csv_all, csv_include) |
| `status` | text NOT NULL | CHECK in (current, outdated) |
| `file_path` | text NULL | Null once outdated (file deleted) |
| `file_name` | text NOT NULL | Download name |
| `sha256` | char(64) NOT NULL | |
| `size_bytes`, `item_count` | integer NOT NULL | |
| `csv_layout_version` | smallint NULL | Null for PDFs |
| `created_at`, `outdated_at` | timestamptz | |

Index: UNIQUE (`drawing_id`, `kind`) WHERE `status = 'current'` — at most one current export of each kind.

**Procrastinate tables** (`procrastinate_jobs`, `procrastinate_events`, `procrastinate_periodic_defers`, `procrastinate_workers`) are created and migrated by the library's own schema scripts, applied as an Alembic revision. The application never writes to them directly.

**Compatibility with TV2.** The TV2 tables `user_session`, `drawing`, `item` and `change_log` are a subset of this schema. Column names differ where the design now separates system and user values (for example, `system_status`/`final_status` → `initial_status`/`status`).

### 6.3 Isolation and locking

- The isolation level is READ COMMITTED (the PostgreSQL default).
- Edits and exports lock the drawing row `FOR SHARE`. Approve, reopen, retry and the worker's result storage lock it `FOR UPDATE`.
- These locks guarantee two things: no edit is committed between the approval check and the state change, and an export never reads a drawing that is being reopened.
- Item rows are not version-checked (P5-D1).

---

## 7. Transactions, Data Flow, Storage and Retention

### 7.1 Data categories

| Category | Contents | Location | Written by | Read by |
|---|---|---|---|---|
| **Raw** | Uploaded PDFs, never modified | `<data_root>/sessions/<session_id>/originals/<file_id>.pdf` | API (E1) | Worker; export (annotated PDF copies the page) |
| **Processed** | Canonical PNG, overview PNG, one `PipelineResult` JSON per run | `<data_root>/sessions/<session_id>/processed/<drawing_id>/` | Worker | API (E6); evaluation harness format |
| **Operational** | Sessions, files, drawings, runs, items, change log, events, export records, version sets | PostgreSQL | API, worker | API |
| **Output** | Annotated PDFs and CSVs | `<data_root>/sessions/<session_id>/exports/<export_id>.<pdf\|csv>` | API (E16) | User (E18) |
| **Reference** | Model weights, exemplar crops, rule set, configuration | Model and exemplar directories outside `<data_root>` (not in Git, confidential crops); rules, configuration and the exemplar manifest in Git (C8) | Operator | Worker; API (rule engine) |
| **Evaluation** | Rule-development and held-out drawing pairs, reference marks, metrics | Evaluation directory outside `<data_root>`; never uploaded through the UI; only metrics are committed to Git (P4-D5) | Operator, evaluation harness C9 | C9 |
| **Training** | None. No model is trained or fine-tuned (ADR-015). | – | – | – |

The exact root paths and their environment variables are set in Phase 6.

### 7.2 Data flow

| Step | Data | Transformation and validation | Store |
|---|---|---|---|
| 1. Source | PDF from the user's browser | – | – |
| 2. Validate | Upload | Count, size, `%PDF-` signature, PyMuPDF open, page count (E1) | Memory and temp file |
| 3. Store raw | PDF | Written once under a UUID name; SHA-256 recorded | Raw |
| 4. Render | Page | PyMuPDF at min(native, 300) DPI, grayscale canonical PNG plus overview (ADR-022, B.6) | Processed |
| 5. AI pipeline | Canonical image | Detection, OCR, KKS parsing, tag association, Stages 1–3 (Phase 3 §3); every output validated by its Pydantic schema | Memory |
| 6. Result file | `PipelineResult` | Serialised with `schema_version` and versions; SHA-256 recorded | Processed |
| 7. Items | Decisions | Mapped to `item` rows with initial values | Operational |
| 8. Review | User edits | Validated (Section 3.1); one change-log row per changed field | Operational |
| 9. Approve | Drawing | Gate check | Operational |
| 10. Export | Items + original page | Pixel → PDF point; Include items marked; CSV layout v1 | Output |
| 11. Retrieve | Images and exports | Served only through session-checked endpoints (E6, E18), never by file path | – |

### 7.3 Transaction boundaries

| # | Operation | Inside one database transaction | Outside the transaction | On failure |
|---|---|---|---|---|
| T1 | Upload (E1) | INSERT `source_file` rows, one `drawing` per page (Queued), defer each job on the same connection (TV2, OQ15), store `job_id`, INSERT `queued` events | Before: validate all files; write each original to `<file_id>.pdf.tmp` and rename after validation | Rollback; delete the written files. Files without a database row are removed by the cleanup task. |
| T2 | Job start | `UPDATE drawing SET status = 'Processing' WHERE id = :id AND status = 'Queued'`; INSERT `pipeline_run` (attempt + 1, running); event | – | 0 rows updated (deleted or not Queued) → the job ends without work |
| T2b | Render done (P5-D22) | UPDATE `drawing` image fields | Before: write the PNGs | Drawing missing → delete the PNGs and stop |
| T3 | Job success | Lock `drawing FOR UPDATE`; INSERT items; INSERT or reuse `version_set`; finish the run; set `latest_run_id`; status In review | Before: write the `PipelineResult` JSON | Drawing missing → delete the run's files and stop (P5-D14) |
| T4 | Job failure | Run failed; drawing Failed with code and message; `failed` event | – | The watchdog and heartbeat recovery use the same update (TV2) |
| T5 | Edit / Manual Add (E9, E10) | Lock `drawing FOR SHARE` and check In review; UPDATE or INSERT the item; INSERT change-log rows | – | Rollback; no partial edit |
| T6 | Approve (E12) | Lock `drawing FOR UPDATE`; count visible Review items and Include items without KKS; check the acknowledgements; status Approved; `approved` event | – | Rollback; 409 |
| T7 | Reopen (E13) | Lock `drawing FOR UPDATE`; status In review; current exports → outdated (`file_path` null); `reopened` event | After commit: delete the outdated export files | Leftover files removed by the cleanup task |
| T8 | Export (E16) | Lock `drawing FOR SHARE` and check Approved/Exported; INSERT `export`; Approved → Exported; `exported` event | Before: generate the file to `.tmp` and rename | Rollback and delete the file; the drawing is unchanged |
| T9 | Retry / manual review (E14, E15) | Lock `drawing FOR UPDATE`; check Failed; Queued and defer on the same connection (or In review); event | – | 409 |
| T10 | Delete file / session / expired session (E3, E21, cleanup) | Cancel the `todo` jobs of the affected drawings through Procrastinate on the same connection; DELETE the `source_file` or `user_session` row (cascade) | After commit: delete the directories | Directories with no database row are removed by the hourly cleanup task |

**Rule for files.** Files are written before the transaction that references them and deleted only after the transaction that removes the reference. This order leaves only orphan files, never rows that point to missing files, and the hourly cleanup task removes the orphans.

### 7.4 Retention and deletion

| Artifact | Delete file (E3) | Delete my data (E21) | 7 days idle (cleanup) | Reopen (E13) |
|---|---|---|---|---|
| Original PDF | Deleted | Deleted | Deleted | Kept |
| Page images and `PipelineResult` files | Deleted | Deleted | Deleted | Kept |
| Drawings, runs, items | Deleted | Deleted | Deleted | Kept |
| Change log and events | Deleted | Deleted | Deleted | Kept |
| Export file | Deleted | Deleted | Deleted | **Deleted** (P5-D3) |
| Export record | Deleted | Deleted | Deleted | Kept as `outdated` |
| Session row | Kept | Replaced by a new empty session | Deleted | Kept |

Other retention rules:
- **Procrastinate job rows:** finished rows are deleted by the cleanup task after 7 days. They contain only drawing IDs.
- **Version sets:** kept permanently. They contain only model, rule and configuration identifiers.
- **Study data:** deleted with the session like everything else. The owner downloads it with E20 before the 7-day limit (P5-D15).
- **Evaluation data and reference data:** outside the application's retention. They are managed by the operator and never stored under a session.
- **Logs:** contain IDs, timings and error codes only, never file names, KKS values or images (format in Phase 6).
- **The operator** can delete any session at any time with an operator command that runs T10 (FR-23; details in Phase 6).

### 7.5 Data versioning

| What | How it is versioned |
|---|---|
| AI models, exemplars, OCR, rule set, configuration, pipeline code | One `version_set` row per unique combination, referenced by every `pipeline_run` (FR-25, NFR-10) |
| Re-suggested decisions | `item.rule_set_version` |
| `PipelineResult` files | `schema_version` field, plus SHA-256 in `pipeline_run` |
| CSV exports | `csv_layout_version` in the record and the file name |
| Database schema | Alembic revisions in Git |
| API | `/api/v1` (Section 3.6) |

### 7.6 Sensitive data

| Data | Classification | Protection |
|---|---|---|
| Original PDFs, page images, `PipelineResult` files, exports | Confidential company data | Stay on the host (NFR-07). Stored under UUID paths in the session's directory. Served only after the session check. Never in logs or Git. |
| Original file names, KKS values, OCR text | Confidential | Stored in the database for the owning session only; excluded from logs and the study export |
| Session token | Secret | Only its SHA-256 hash is stored; the cookie is `HttpOnly` |
| OCR text and AI output | Untrusted | Validated by Pydantic schemas; matched only against fixed patterns; never executed or used as instructions (Phase 3 §6.2). User-entered KKS is length-limited and always rendered as text. |
| Exemplar crops | Confidential | Outside Git and outside session storage (Phase 3 §5.2) |

---

## 8. Requirement Coverage

| Requirement | Endpoints | Tables / transactions |
|---|---|---|
| FR-01, FR-02 | E1 | `source_file`, `drawing`; T1 |
| FR-03 | E4 (polling) | `drawing.status`; T2–T4 |
| FR-04, FR-05 | E8 | `item` (score, boxes, KKS); `PipelineResult` |
| FR-06, FR-07, FR-08 | E8 | `item.initial_*`, `stage`, `rule_ids`, `reason`; `pipeline_run.skipped_steps` |
| FR-09 | E10 (`status`) | `item.status`, `initial_status`; T5 |
| FR-10 | E9 | `item.source = user`; T5 |
| FR-11 | E10 (`bbox_px`) | `item.bbox_user`, `bbox_original` |
| FR-12 | E10 (`hidden`) | `item.hidden` |
| FR-13 | E10 (`type`) | `item.corrected_type`, `status_source = resuggested` |
| FR-14 | E10 (`kks`), E9 | `item.kks_user`, `kks_ocr` |
| FR-15 | E11 | `change_log` |
| FR-16 | E5, E8 (re-fetch after every change) | `item.status`, `changed_by_user` |
| FR-17 | – (In review persists) | `drawing.status` |
| FR-18 | E12 | T6; `drawing_event` (approved) |
| FR-19 | E13, E17 | T7; `export.status` |
| FR-20 | E16, E18 | `export`; T8 |
| FR-21 | E14, E15 | T9 |
| FR-22 | E21 (and E3) | T10 |
| FR-23 | – (`cleanup_expired_sessions`) | T10; `user_session.last_activity` |
| FR-24 | E19 | `change_log`, `item` (computed) |
| FR-25, NFR-10 | E5 (`latest_run.versions`) | `version_set`, `pipeline_run`, `item.rule_set_version` |
| NFR-05 | All (session check, 404) | `session_id` on `source_file` and `drawing`; cascade |
| NFR-06 | E4, E14, E15 | T4; error codes |
| NFR-08 | E3, E21 | Section 7.4 |
| NFR-09 | E10, E16 | T5, T8; CSV and PDF rules in Section 4.6 |

---

## 9. Open Questions for Later Phases

| ID | Question | Phase |
|---|---|---|
| OQ23 | CSRF protection beyond `SameSite=Lax` (for example, requiring a custom request header on all write requests) | 6 |
| OQ24 | Ports, TLS on the local network, and how the UI is served (built files served by FastAPI or by a separate static server) | 6 |
| OQ25 | Database and file-store backup, and how backups respect the 7-day deletion | 6 |
| OQ26 | Log and metric format, including the request ID used in `internal_error` | 6 |
| OQ27 | The operator command for deleting a session (FR-23) | 6 |
| OQ28 | How the study timing data is turned into total time and correction time | 7 |

---

## 10. Decision Log (2026-10-27)

P5-D1 last write wins · P5-D2 six drawing states, Exported after the first export · P5-D3 reopen keeps export records, deletes files · P5-D4 diagrams in Phase 8 · P5-D5 per-drawing exports · P5-D6 one item table · P5-D7 minimal CSV · P5-D8 no idempotency keys · P5-D9 per-file delete · P5-D10 re-suggested status applied · P5-D11 `/api/v1` and one error body · P5-D12 `PipelineResult` as a file · P5-D13 whole upload rejected on any invalid file · P5-D14 deletion during processing allowed · P5-D15 study timing events and export · P5-D16 to P5-D22 assistant proposals, approved by the owner. Phase 5 approved 2026-10-27.
