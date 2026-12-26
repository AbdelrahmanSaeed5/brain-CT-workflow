# Brain Tumor Imaging Workflow — System Architecture

**Editorial Architecture Suite (Dual-Modality CT & MRI):**
[01 System Architecture (HTML)](design/editorial/01-system-architecture.html) · [02 Imaging & Review Pipeline (HTML)](design/editorial/02-imaging-pipeline.html) · [03 Data & Provenance Model (HTML)](design/editorial/03-data-model.html)

**Proposed CT activity:** [04 Doctor–radiology activity (HTML)](design/editorial/04-doctor-radiology-activity.html) · [Current system design book (PDF)](design/System_Design_2026-12-16.pdf)

**Proposed CT sequences for encounter `E-01`:** [05 CT analysis](design/editorial/05-ct-analysis-sequence.html) · [06 Report approval](design/editorial/06-report-approval-sequence.html)

**Proposed CT actors and objects:** [07 Use cases](design/editorial/07-ct-use-cases.html) · [08 State machines](design/editorial/08-ct-state-machines.html) · [09 Domain class model](design/editorial/09-ct-domain-class-model.html)

**Detailed Technical Specifications:** [Editable draw.io](design/CT-System-Architecture.drawio) ·
[13-Page Technical PDF](design/CT-System-Architecture.pdf) ·
[CT dataset and annotation shortlist](ct-datasets.md) ·
[ADR 0005: Dual-Modality CT & MRI](decisions/0005-dual-modality-ct-and-mri.md).

**Graduation project architecture for supervisor review**

![01 — Local MRI demo architecture and planned clinical services](design/editorial/01-system-architecture.png)

![02 — Built MRI reference-mask workflow and planned CT and MRI model pipelines](design/editorial/02-imaging-pipeline.png)

![03 — Built SQLite session storage and planned relational provenance](design/editorial/03-data-model.png)

The planned system gives the referring doctor and radiology team one encounter through which they can document a consultation, request brain imaging, review an AI result and exchange an approved report. The proposed imaging pipelines analyze supported CT or MRI studies independently. The optional consultation assistant would turn consented speech into an evidence-linked draft note.

The local FastAPI, SQLite and NiiVue prototype demonstrates a fictional encounter, MRI reference-mask review and report approval using the supplied `BRATS_087` annotation. CT intake, CT and MRI model inference, production authentication and live consultation processing are planned. The technical sections below describe the proposed CT system. Its first experiment uses one 3D planning head CT volume and a single tumor foreground whose exact definition, CT protocol, dataset and model must be agreed together. Dose calculation and treatment delivery are outside the project scope.

## 1. System context and service architecture

```mermaid
flowchart LR
  D[Referring doctor] --> W[React and NiiVue]
  R[Radiology reviewer] --> W
  A[Technical administrator] --> W
  W -->|HTTPS API and consultation stream| G[Same-origin web gateway]
  G --> F[FastAPI modular backend]
  F -->|Ownership and transactions| DB[(PostgreSQL)]
  F -->|Authorized access| S[(Private CT and result storage)]
  DB -->|Committed outbox events| O[Dispatcher]
  O -->|Run IDs| Q[Redis and Celery]
  Q --> M[PyTorch and MONAI worker]
  M -->|Claim and publish results| DB
  M -->|Read CT and write artifacts| S
  F -->|Consented audio| V[Streaming speech adapter]
  V -->|Transcript events| F
  F -->|Finalized transcript segments| X[Structured extraction adapter]
  X -->|Evidence-linked draft facts| F
```

| Component | Responsibility |
|---|---|
| React, TypeScript, Vite, Tailwind | Encounter workspace, worklists, recording controls, review and reporting |
| NiiVue | Multiplanar CT navigation, window and level, overlays and supported measurements |
| FastAPI and Pydantic | Sessions, authorization, validation, orchestration, review and audit |
| PostgreSQL, SQLAlchemy, Alembic | Authoritative records, migrations, revisions, job state and outbox |
| Private artifact storage | Original CT series or supplied volumes, normalized input, results and manifests under immutable keys |
| Redis and Celery | CT job delivery to an independent Linux worker |
| DICOM reader, NiBabel and NumPy | Read supported inputs, validate geometry and preserve intensity scaling and provenance |
| PyTorch and MONAI | Candidate tooling for the CT model once the task and dataset are selected |
| Speech and extraction adapters | Replaceable providers for streaming transcription and structured facts |

## 2. Shared data and ownership

```mermaid
erDiagram
  PATIENT ||--o{ ENCOUNTER : has
  ENCOUNTER ||--o{ CONSULTATION_SESSION : records
  CONSULTATION_SESSION ||--o{ TRANSCRIPT_SEGMENT : contains
  CONSULTATION_SESSION ||--o{ NOTE_REVISION : produces
  NOTE_REVISION ||--o{ EXTRACTED_FACT : contains
  ENCOUNTER ||--o{ CT_REQUEST : requests
  CT_REQUEST ||--o{ STUDY : receives
  STUDY ||--|{ CT_SERIES : contains
  CT_SERIES ||--o{ AI_RUN : selected_input_for
  RESEARCH_ASSET o|--o{ STUDY : supplies_demo_source
  STUDY ||--o{ ARTIFACT : owns
  STUDY ||--o{ AI_RUN : analyzes
  AI_RUN ||--o{ RUN_ATTEMPT : executes
  AI_RUN ||--o| SEGMENTATION_VERSION : publishes
  SEGMENTATION_VERSION ||--o{ REVIEW_EVENT : receives
  STUDY ||--o{ RADIOLOGY_REPORT : has
  REVIEW_EVENT o|--o{ RADIOLOGY_REPORT : cited_by
  RADIOLOGY_REPORT ||--o{ ACKNOWLEDGMENT : receives
```

The API derives the patient through the authorized encounter. A demonstration study retains the research dataset, release and subject ID alongside an explicit simulated association. Each extracted fact references the transcript segment revision that supports it. A report that includes AI output stores the exact segmentation version and the applicable accepted review event. Approval checks that these records belong to the same study. Notes and reports have separate approval records.

## 3. CT intake, inference and reporting

1. The doctor creates a brain CT request under an assigned encounter. Radiology imports a de-identified DICOM study of a supported type or a prepared 3D NIfTI research volume with a manifest. The reviewer confirms the input series when the study has multiple series.
2. The backend groups DICOM instances by study and series IDs, checks CT modality and supported acquisition metadata, and validates orientation, slice positions and spacing. For the initial single-frame stack, order slices using their position along the stack normal. Exclude scouts and reject missing, duplicate, inconsistent or unsupported geometry. For NIfTI, validate the 3D geometry and require a manifest giving intensity units, source series provenance and preprocessing. Unknown scan protocol, contrast status or calibration blocks model execution whenever the pinned input contract requires it. A failed import shows the issue and leaves the request available for correction.
3. The API creates an analysis run and an outbox event in one PostgreSQL transaction. The dispatcher delivers the run ID. The worker claims it atomically and records an attempt.
4. The worker consumes the single selected CT volume and applies the pinned model's preprocessing. For supported original DICOM CT, apply the modality value transformation and verify output units. For a research NIfTI already in HU, consume the provided intensity scale once. Display windowing must not modify the stored input or silently change the inference tensor. Record preprocessing and geometry transforms, return label masks to the validated source grid with nearest-neighbor interpolation where needed, and stage outputs.
5. Publication records immutable artifact IDs, input and output hashes, model and adapter versions, runtime and geometry. Only a current worker claim can commit the completed result. Duplicate delivery must leave one published result per run.
6. Radiology reviews the exact overlay version and records acceptance or rejection. The reviewer can approve a manual report that excludes a rejected output. A deliberate rerun creates a new run and requires fresh review. The doctor acknowledges the approved report inside the original encounter.

**CT input contract.** Start with one supported 3D head CT series per run. Version the accepted scan protocol, contrast status, spacing limits and CT-specific labels with the task and model. For original single-energy non-localizer CT that meets the DICOM conditions, apply `HU = stored value × Rescale Slope + Rescale Intercept`. Verify units for other objects before using them. [DICOM CT Image Module](https://dicom.nema.org/medical/Dicom/current/output/chtml/part03/sect_C.8.2.html)

Train against verified tumor masks or one explicitly selected gross tumor volume contour definition. Convert RTSTRUCT contours on the referenced CT grid and verify all three planes. Distinguish contour provenance and postoperative cavity handling from tumor tissue labels. On a validated regular millimetre grid, report volume as `label voxel count × abs(det(spatial affine)) / 1000` mL. Each result records the selected series, input hash, label schema, transform history and model version. Reference annotations support training and evaluation. Inference consumes the CT volume alone. The earlier MSD cohort remains historical MRI evidence.

## 4. Live consultation assistant

```mermaid
sequenceDiagram
  actor D as Doctor
  participant U as Encounter UI
  participant A as Consultation API
  participant S as Speech adapter
  participant E as Extraction adapter
  D->>U: Record consent and start
  U->>A: Open authorized encounter session
  U->>A: Stream audio while recording is active
  A->>S: Forward audio
  S-->>A: Partial and finalized transcript events
  A-->>U: Show transcript revisions
  A->>E: Send finalized or corrected segments
  E-->>A: Facts with source segment IDs
  A-->>U: Update draft summary
  D->>U: Stop, correct and approve
  U->>A: Approve expected note revision
```

The proposed assistant extracts documented symptoms, duration, pertinent negatives, relevant history, medications, allergies and the doctor's stated plan. Each fact carries evidence, subject and assertion status such as reported, denied, uncertain or not discussed. Speaker roles remain unknown until established. The transcription can update as speech arrives. Extraction uses finalized segments so unstable partial text does not repeatedly change persisted facts. Edits after approval create a new draft revision.

The MVP uses scripted fictional consultations. The provider, transport details, audio retention policy and latency targets remain design decisions. A replay adapter supports integration while the team tests real streaming, Egyptian Arabic mixed with English, overlap and corrections. The consultation feature is scoped to documentation and clinician review.

## 5. Interfaces and states

| Interface | Proposed action |
|---|---|
| `POST /encounters/{id}/imaging-requests` | Create a request using the encounter's ownership |
| `POST /imaging-requests/{id}/studies` | Import a supported CT study and enumerate its series |
| `GET /studies/{id}/series` | List available CT series and validation status for the authorized study |
| `POST /studies/{id}/ai-runs` | Validate the chosen series and model contract, then create an idempotent job |
| `GET /ai-runs/{id}` | Read authoritative progress and available result IDs |
| `GET /studies/{id}/artifacts/{artifact_id}` | Serve an authorized artifact under its owning study |
| `POST /segmentation-versions/{id}/reviews` | Record the review decision on one immutable version |
| `POST /reports/{id}/approve` | Freeze a checked draft at its expected revision |
| `POST /encounters/{id}/consultations` | Attach a consultation and its consent state |
| Authorized consultation stream | Carry audio and ordered, revisioned transcript and summary events |
| `POST /consultations/{id}/notes/approve` | Approve the expected draft-note revision |

CT job states are dispatch pending, queued, running, completed and failed. Review and report approval have their own states. Consultation capture can be active, paused, stopped or failed, independently of whether the note is draft or approved. Stale writes return a conflict. Retryable failures retain attempt history and leave prior approved results intact.

## 6. Deployment, security and recovery

Deploy one same-origin HTTPS application, a private PostgreSQL database, private artifact storage and a separate Linux inference worker. Keep database and broker ports private. Begin with one measured worker and add capacity after benchmarking. The local demonstration remains a separate development entry point.

Check user role and case assignment on every record and artifact request. Use server sessions and CSRF protection for browser writes. Keep model and provider credentials on the server. Limit recording to an explicitly started session, make capture visible and keep sensitive content out of operational logs. Use test data until institutional approval and applicable data handling arrangements are established.

The outbox supports recovery after dispatch failure. Expired worker claims and incomplete outputs remain unpublished. A consultation disconnect displays the interrupted state and preserves finalized segments already committed. Back up PostgreSQL and referenced artifacts together and test restoration. Track queue age, inference duration, failures and final-segment-to-summary latency.

## 7. Implementation and verification gates

| Gate | Evidence to show |
|---|---|
| CT intake | Confirm selected series, position-based slice ordering, geometry, units and protocol. Exercise an unsupported or inconsistent series. |
| CT inference | One genuine pinned CT model output, CT label verification, three-plane alignment, measured GPU memory and runtime |
| CT evaluation | Confirm target labels and verified patient-level splits. If the task is segmentation, report regional overlap and volume error where supported by the reference. |
| Records and permissions | The same encounter owns the request and study, and direct cross-case record and file requests are denied |
| Job recovery | Duplicate dispatch and stale worker claims cannot publish competing results |
| Human review | A new mask requires review, a rejected mask can be excluded, and an approved report remains traceable |
| Consultation pilot | Scripted speech or labeled replay produces evidence-linked facts, preserves negation and subject, and keeps approved text stable after corrections |
| Final integration | A doctor completes an encounter, requests imaging and receives a reviewed report, with each prototype or live capability labeled accurately |

**Design decisions for supervisor review.** Brain tumor segmentation on CT is confirmed. Set the initial disease cohort, annotation definition, contrast protocol, eligible CT–mask pairs and evaluation split before locking the model. Confirm which DICOM objects the prototype will accept and whether prepared NIfTI is the initial demo input. The consultation scope remains evidence-linked note drafting.
