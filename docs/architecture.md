# Brain Tumor Imaging Workflow — System Architecture

**System diagrams:**
- **Foundation & Pipelines:** [01 System Architecture](design/diagrams/01-system-architecture.html) · [02 Imaging & Review Pipeline](design/diagrams/02-imaging-pipeline.html) · [03 Core Provenance](design/diagrams/03-data-model.html) · [10 CT & MRI Intake](design/diagrams/10-ct-and-mri-intake.html) · [11 Dataset Pairing & Evaluation](design/diagrams/11-dataset-pairing-and-evaluation.html)
- **Clinical Behavior & UML:** [04 Doctor–Radiology Activity](design/diagrams/04-doctor-radiology-activity.html) · [05 Analysis Sequence](design/diagrams/05-ct-analysis-sequence.html) · [06 Report Approval Sequence](design/diagrams/06-report-approval-sequence.html) · [07 Role Capabilities](design/diagrams/07-ct-use-cases.html) · [08 State Machines](design/diagrams/08-ct-state-machines.html) · [09 Domain Class Model](design/diagrams/09-ct-domain-class-model.html)
- **Extensions, 3-Sheet ERD & Operations:** [12 Arabic Consultation Scribe](design/diagrams/12-consultation-scribe-workflow.html) · [13 Full 26-Table Map](design/diagrams/13-full-database-ownership.html) · [23 Clinical & CT/MRI Series ERD](design/diagrams/23-core-clinical-erd.html) · [24 Synthesis, Classification & Segmentation ERD](design/diagrams/24-ai-imaging-tasks-erd.html) · [25 AI Conversation & Pharmacy ERD](design/diagrams/25-consultation-and-access-erd.html) · [14 Deployment & Security Zones](design/diagrams/14-deployment-and-security.html) · [15 Outbox & Failure Recovery](design/diagrams/15-failure-and-recovery.html)
- **Compiled Books & Specs:** [Database ERD Spec](design/database-erd.md) · [Unified System Design Book (PDF)](design/System_Design_2026-12-16.pdf) · [Diagram Index](design/README.md) · [CT Datasets](ct-datasets.md) · [ADR 0005: Dual-Modality CT & MRI](decisions/0005-dual-modality-ct-and-mri.md)

**Graduation project architecture for supervisor review**

The [expanded proposal](proposal.md) maps image synthesis, classification, segmentation and consultation reporting to their inputs, outputs and review responsibilities.

![01 — Local MRI demo architecture and planned clinical services](design/diagrams/01-system-architecture.png)

![02 — Built MRI reference-mask workflow and planned CT and MRI model pipelines](design/diagrams/02-imaging-pipeline.png)

![03 — Built SQLite session storage and planned relational provenance](design/diagrams/03-data-model.png)

The planned system gives the referring doctor and radiology team one encounter through which they can document a consultation, request brain imaging, review an AI result and exchange an approved report. The proposed imaging pipelines analyze supported CT or MRI studies independently. The planned consultation assistant would turn consented speech into an evidence-linked draft note.

The local FastAPI, SQLite and NiiVue prototype demonstrates a fictional encounter, MRI reference-mask review and report approval using the supplied `BRATS_087` annotation. CT intake, CT and MRI model inference, production authentication and live consultation processing are planned. The technical sections below describe the proposed CT system. Its first experiment uses one 3D planning head CT volume and a single tumor foreground whose exact definition, CT protocol, dataset and model must be agreed together. Dose calculation and treatment delivery are outside the project scope.

## 1. System context and service architecture

![07 — Role capabilities and encounter scope](design/diagrams/07-ct-use-cases.png)

![14 — Deployment zones and security boundaries](design/diagrams/14-deployment-and-security.png)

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

![13 — Complete relational schema and extensions (26 PostgreSQL tables)](design/diagrams/13-full-database-ownership.png)

![23 — Encounter, CT/MRI series and reporting ERD](design/diagrams/23-core-clinical-erd.png)

![24 — Synthesis, classification & segmentation ERD](design/diagrams/24-ai-imaging-tasks-erd.png)

![25 — AI conversation, consultation & pharmacy ERD](design/diagrams/25-consultation-and-access-erd.png)

![09 — Domain class model](design/diagrams/09-ct-domain-class-model.png)

The API derives the patient through the authorized encounter. A demonstration study retains the research dataset, release and subject ID alongside an explicit simulated association. Each extracted fact references the transcript segment revision that supports it. A report that includes AI output stores the exact segmentation version and the applicable accepted review event. Approval checks that these records belong to the same study. Notes and reports have separate approval records.

## 3. CT and MRI intake, inference and reporting

![10 — CT and MRI intake and preprocessing](design/diagrams/10-ct-and-mri-intake.png)

![04 — Doctor–radiology encounter activity](design/diagrams/04-doctor-radiology-activity.png)

![05 — Asynchronous analysis sequence](design/diagrams/05-ct-analysis-sequence.png)

![06 — Report approval sequence](design/diagrams/06-report-approval-sequence.png)

![11 — Dataset pairing, patient splits and evaluation](design/diagrams/11-dataset-pairing-and-evaluation.png)

1. The doctor creates a brain CT request under an assigned encounter. Radiology imports a de-identified DICOM study of a supported type or a prepared 3D NIfTI research volume with a manifest. The reviewer confirms the input series when the study has multiple series.
2. The backend groups DICOM instances by study and series IDs, checks CT modality and supported acquisition metadata, and validates orientation, slice positions and spacing. For the initial single-frame stack, order slices using their position along the stack normal. Exclude scouts and reject missing, duplicate, inconsistent or unsupported geometry. For NIfTI, validate the 3D geometry and require a manifest giving intensity units, source series provenance and preprocessing. Unknown scan protocol, contrast status or calibration blocks model execution whenever the pinned input contract requires it. A failed import shows the issue and leaves the request available for correction.
3. The API creates an analysis run and an outbox event in one PostgreSQL transaction. The dispatcher delivers the run ID. The worker claims it atomically and records an attempt.
4. The worker consumes the single selected CT volume and applies the pinned model's preprocessing. For supported original DICOM CT, apply the modality value transformation and verify output units. For a research NIfTI already in HU, consume the provided intensity scale once. Display windowing must not modify the stored input or silently change the inference tensor. Record preprocessing and geometry transforms, return label masks to the validated source grid with nearest-neighbor interpolation where needed, and stage outputs.
5. Publication records immutable artifact IDs, input and output hashes, model and adapter versions, runtime and geometry. Only a current worker claim can commit the completed result. Duplicate delivery must leave one published result per run.
6. Radiology reviews the exact overlay version and records acceptance or rejection. The reviewer can approve a manual report that excludes a rejected output. A deliberate rerun creates a new run and requires fresh review. The doctor acknowledges the approved report inside the original encounter.

**CT input contract.** Start with one supported 3D head CT series per run. Version the accepted scan protocol, contrast status, spacing limits and CT-specific labels with the task and model. For original single-energy non-localizer CT that meets the DICOM conditions, apply `HU = stored value × Rescale Slope + Rescale Intercept`. Verify units for other objects before using them. [DICOM CT Image Module](https://dicom.nema.org/medical/Dicom/current/output/chtml/part03/sect_C.8.2.html)

Train against verified tumor masks or one explicitly selected gross tumor volume contour definition. Convert RTSTRUCT contours on the referenced CT grid and verify all three planes. Distinguish contour provenance and postoperative cavity handling from tumor tissue labels. On a validated regular millimetre grid, report volume as `label voxel count × abs(det(spatial affine)) / 1000` mL. Each result records the selected series, input hash, label schema, transform history and model version. Reference annotations support training and evaluation. Inference consumes the CT volume alone. The earlier MSD cohort remains historical MRI evidence.

## 4. Live consultation assistant

![12 — Optional Egyptian-Arabic consultation scribe](design/diagrams/12-consultation-scribe-workflow.png)

The proposed assistant extracts documented symptoms, duration, pertinent negatives, relevant history, medications, allergies and the doctor's stated plan. Each fact carries evidence, subject and assertion status such as reported, denied, uncertain or not discussed. Speaker roles remain unknown until established. The transcription can update as speech arrives. Extraction uses finalized segments so unstable partial text does not repeatedly change persisted facts. Edits after approval create a new draft revision.

The MVP uses scripted fictional consultations. The provider, transport details, audio retention policy and latency targets remain design decisions. A replay adapter supports integration while the team tests real streaming, Egyptian Arabic mixed with English, overlap and corrections. The consultation feature is scoped to documentation and clinician review.

## 5. Interfaces and states

![08 — Analysis run, mask review and report state machines](design/diagrams/08-ct-state-machines.png)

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

![15 — Outbox replay, atomic claims and recovery](design/diagrams/15-failure-and-recovery.png)

Deploy one same-origin HTTPS application, a private PostgreSQL database, private artifact storage and a separate Linux inference worker. Keep database and broker ports private. Begin with one measured worker and add capacity after benchmarking. The local demonstration remains a separate development entry point.

Check user role and case assignment on every record and artifact request. Use server sessions and CSRF protection for browser writes. Keep model and provider credentials on the server. Limit recording to an explicitly started session, make capture visible and keep sensitive content out of operational logs. Use test data until institutional approval and applicable data handling arrangements are established.

The outbox supports recovery after dispatch failure. Expired worker claims and incomplete outputs remain unpublished. A consultation disconnect displays the interrupted state and preserves finalized segments already committed. Back up PostgreSQL and referenced artifacts together and test restoration. Track queue age, inference duration, failures and final-segment-to-summary latency.

## 7. Implementation and verification checks

| Check | Evidence to show |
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
