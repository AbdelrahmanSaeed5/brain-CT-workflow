# API contract and implementation boundary

## Historical MRI demo API

Open http://127.0.0.1:8765/docs after starting the demo for its generated schema.

| Method and path | Behavior |
|---|---|
| GET /api/health | Data readiness; explicitly reports no AI and no authentication |
| GET /api/imaging | Validated reference metadata and regional volumes |
| GET /api/files/{key} | Allowlisted FLAIR, T1w, T1ce, T2w or reference-mask artifact |
| POST /api/sessions | Create an independent fictional encounter |
| GET /api/sessions/{id} | Retrieve the persisted aggregate |
| POST /api/sessions/{id}/actions | Apply a checked state transition atomically |

Action body: action, expected_version, optional report_text (maximum 3,000 characters).
Actions: request, import, accept, reject, approve_report, doctor_review.
Stale versions and invalid transitions return 409; missing IDs/artifacts return 404;
blank reports return 422; missing dataset configuration returns 503. Cross-origin
browser writes are rejected. Role labels are simulation, not authorization.

## Planned production boundaries

The [CT architecture](architecture.md) carries the current proposed endpoint table
and workflow. An analysis request names the selected CT series and pinned model contract
within the authorized study. Persist its verified input hash and provisional label schema.
The earlier [implementation notes](design/implementation-notes.md) describe shared
transaction patterns from the historical MRI design.

The architecture's encounter/request/study/run/report endpoints remain the intended
domain boundaries. Add authenticated role/object access, typed response schemas,
CSRF/session controls, upload validation, idempotency and migrations before integrating
real records. Background inference needs an independent worker and durable run IDs.
Do not expose the local demonstrator to a network as a production API.
