> Historical MRI implementation details. See the [current CT architecture](../architecture.md) for CT-specific rules.

# Design implementation notes

Status: proposed. The current demo's fixed-case SQLite aggregate is not this target schema.

## 1. Service boundaries

Use a modular monolith for patient/encounter, imaging, review/report, authorization and
audit services inside FastAPI. Keep long model execution in an independent worker.
The web application must not wait synchronously for inference. PostgreSQL owns the
case and job state; Redis only carries work notifications. Image bytes live in private
file/object storage, referenced by server-generated immutable artifact keys.

One clinic/radiology context is the initial scope. Assignment relationships restrict
doctor and radiology visibility. Administrator is a technical role and does not
implicitly grant permission to interpret images or approve reports.

## 2. Data dictionary and ownership

| Record | Keys and purpose | Important constraint |
|---|---|---|
| Patient | UUID id; synthetic marker; display identifier | Synthetic context is explicit in demonstrations. |
| Encounter | patient_id; assigned doctor; narrative; opened_at | Patient identity is derived through this relationship. |
| ImagingRequest | encounter_id; requester; radiology assignment; status | Only authorized encounter users can create a request. |
| ImagingStudy | request_id; validation state; modality manifest | Four supported modalities from one prepared exam. |
| ResearchAsset | dataset, release, subject ID; original manifest; terms | Research identity is separate from fictional application identity. |
| DemoAssociation | unique study_id; research_asset_id; simulated marker | One study has at most one such source association. |
| AIRun | study_id; model/config/adapter IDs; state; idempotency key | A completed logical run publishes at most one initial output version. |
| SegmentationVersion | study_id; nullable run_id; nullable parent_version_id; source_kind; artifact ID | Prediction or external correction is a new immutable version. References remain separately identified research assets. |
| Artifact | study_id; kind; storage key; SHA-256; bytes; format | Every artifact has one study ownership context. Cross-study references fail. |
| ReviewEvent | exact version_id; reviewer; accepted/rejected; reason; UTC time | Append-only; no acceptance can migrate to another version. |
| RadiologyReport | study_id; optional result_version_id and review_event_id; revision; approver; optional amends_id | Manual reports can omit a result. Approved content is immutable. |
| User and Assignment | server identity; granted roles; encounter/request scopes | Role plus relationship, checked by the API. |
| OutboxEvent | run_id; dispatch state; delivery attempts | Inserted atomically with a new run, never before commit. |
| RunAttempt | run_id; attempt number; claim token; start/end; safe error | Duplicate tasks do not create duplicate logical clinical records. |
| AuditEvent | actor/service; action; object IDs; time; safe change summary | No raw MRI, credentials or full patient narrative in operational logs. |
| ReportAcknowledgment | report ID/revision; doctor ID; timestamp | Doctor review is separate from report approval. |

Core diagrams intentionally omit secondary foreign-key edges for readability.
All report/version/artifact associations must resolve to the same study in a transaction.
User identity is taken from the authenticated server session, never a role/user ID
trusted from the browser. Use DB constraints for local uniqueness and foreign keys;
use transactional service checks for relationships spanning several tables.

## 3. Suggested production API contracts

These are planned domain endpoints, separate from the implemented `/api/sessions` demo.

| Endpoint | Actor and effect | Important response |
|---|---|---|
| POST /encounters | Doctor creates an assigned encounter | 201 with encounter ID and revision |
| POST /encounters/{id}/imaging-requests | Doctor requests MRI in that context | 201; derive patient ID on server |
| POST /imaging-requests/{id}/studies | Assigned radiology imports a prepared study | 201 after validation or explicit validation state |
| POST /studies/{id}/ai-runs | Assigned radiology chooses an allowlisted model/config | 202 with run ID and status URL |
| GET /ai-runs/{id} | Authorized study user reads database state | State, attempt, safe error and published output IDs |
| GET /studies/{id}/artifacts/{artifact_id} | Authorized user retrieves a same-study file | File/stream after object-level authorization |
| POST /segmentation-versions/{id}/reviews | Assigned reviewer appends an exact-version decision | 201 with review event ID |
| POST /studies/{id}/reports | Reviewer creates a draft | Draft revision and explicit AI-use flag |
| POST /reports/{id}/approve | Reviewer approves a current draft revision | Frozen report with cited source/review IDs |
| POST /reports/{id}/amendments | Reviewer creates a new draft amendment | New report ID; prior approved text remains unchanged |
| POST /reports/{id}/acknowledgments | Assigned doctor records review | Acknowledgment of the exact approved revision |

Unauthenticated requests return 401; forbidden actions return 403. For out-of-scope
object lookups use a consistent 404 policy to avoid exposing case existence. Stale
revisions, key reuse with a changed request, and invalid transitions return 409.
Unsupported or invalid prepared images return a documented 422 error. An unavailable
worker need not reject a committed run: keep dispatch pending and report the problem.

Run creation uses a client idempotency key scoped to actor and study. The same key
and same request returns the existing run; a changed payload with the same key fails.
A deliberate rerun uses a new key, run ID and result. Reports and review decisions
do not move to that new result automatically.

## 4. Imaging contract and conversion

MSD input channels are `[FLAIR,T1w,T1ce,T2w]`. The candidate MONAI bundle documents
`[T1ce,T1w,T2w,FLAIR]`, so the proposed adapter selects indices `[2,1,3,0]`. This is
bundle-specific, not a universal MONAI ordering. Pin the actual bundle and config
before implementing it. [Candidate bundle input/output contract](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/docs/README.md).

The candidate regional outputs are TC, WT and ET; the selected MSD exclusive labels
are 0 background, 1 edema, 2 non-enhancing tumor and 3 enhancing tumor. Do not assume
that changing old ET=4 to 3 is the whole conversion: older encodings may also assign
1/2 to different anatomical regions. Inspect the exact postprocessing, map meanings,
and test simple synthetic examples before export. Require a documented policy for
ET subset TC subset WT, including any hierarchy repair and thresholding.
[Candidate bundle postprocessing](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/configs/inference.json).

Validate actual format, required roles, spatial units, affine/shape compatibility,
finite intensities and resource limits. Prepared research images do not establish
compatibility with arbitrary hospital DICOM. Missing/unknown geometry must fail
explicitly. Record any transform; categorical labels require a documented nearest-
neighbor resampling path if resampling is necessary. Preserve original files.

Reference masks may enter training/evaluation or a labeled reference-view mode,
never an inference input manifest. BRATS_087 stays a pilot case. Freeze subject-level
research splits and investigate source/checkpoint overlap before reporting accuracy.

## 5. Dispatch, retries and publication

1. Validate ownership and the prepared-study contract. Insert AIRun and OutboxEvent
   in one database transaction. Return 202 only with the durable run ID.
2. A dispatcher reads committed pending events and sends run IDs. Repeated delivery
   is possible; do not claim exactly-once task execution.
3. A worker atomically claims a pending/queued run with a new attempt/claim token.
   Duplicate tasks for a running/completed claim exit without creating another result.
4. The dispatcher must never downgrade a worker's RUNNING state back to QUEUED.
   Use compare-and-set transitions; permit a claim if dispatch delivery raced the
   pending-to-queued update.
5. Write temporary files under a run/attempt prefix. Validate shape, labels, units,
   finite values and hashes before publishing immutable artifacts.
6. Commit artifact/version metadata and completed state only while the worker's
   claim token is still current. Files published before a failed DB commit remain
   unreferenced/quarantined; the browser sees only authorized committed artifacts.
7. Retry transient dispatch/worker failures under a bounded policy. Keep attempt
   history. GPU OOM or malformed output is a failed attempt, not a completed result.
   A stale worker cannot publish over a replacement claim.

Lease expiry, heartbeat interval and retry limits are configuration decisions to
measure during the worker spike. Add failure-injection tests before claiming recovery.

## 6. Review and report approval

Approval takes the draft's expected revision and, if output is included, the exact
version and review-event IDs. Within one transaction verify authorization, study
equality, artifact identity, latest applicable accepted decision and unchanged revision.
Reject stale or inconsistent references. A manual report explicitly excludes AI
output and may have null result/review references. Freeze approval metadata and text.

Later review changes do not rewrite a historical report. Any correction uses an
explicit amendment with its own author, source IDs and review. Retain rejected outputs
and reasons as history, with access governed by the study. Student review in the demo
is not a clinical assessment by a qualified radiologist.

## 7. Permissions and minimal deployment

Use same-origin HTTPS, server sessions and CSRF protection for the integrated system.
Check role and case assignment on every API and artifact request; hiding UI controls
does not enforce access. Keep model configurations allowlisted and server-controlled;
do not accept arbitrary Python/pickle/config execution from browser uploads.
[OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

Initial target: one Linux-based application deployment with a same-origin edge,
FastAPI, PostgreSQL, Redis and a separate worker. The Celery FAQ states native Windows
is unsupported; WSL2/Linux containers are deployment options to verify on the actual
hardware, not environments already installed or proven here.
[Celery platform guidance](https://docs.celeryq.dev/en/stable/faq.html#windows).

Expose only the application edge. Keep database/queue ports private, use separate
service credentials and exclude image directories from public static hosting. Store
secrets outside Git. Back up the database and referenced immutable artifacts together,
then rehearse restoration and hash checks. No cloud purchase or OS reconfiguration
is required by these documentation designs.

## 8. Open decisions and implementation sequence

Supervisor: confirm the task, experiment, cohort and university deadline. Team:
record names, freeze patient splits, benchmark model/GPU memory, choose actual pinned
runtime/model versions and define realistic acceptance thresholds. A source-code license
and clinical collaborator remain open; current data and third-party terms stay separate.

Implement in slices: (1) pinned inference/adapter pilot, (2) authenticated encounter-
request-study schema and imports, (3) durable run dispatch and immutable artifacts,
(4) exact-version review/report approval, (5) failure/permission tests and fresh setup.
The 12 boards are reviewable design artifacts, not a claim that those slices are done.
