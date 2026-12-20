> Historical MRI scope. See the [current CT version](proposal.md).

> Current revision: 16 December 2026. See the [milestone report](milestone-2026-12-16.md) for implemented evidence and remaining work. The earlier Word proposal is retained as a historical submission.

# Brain MRI Workflow

Working project name; final branding is undecided.

MRI-Based Brain Glioma Segmentation and an Integrated Doctor–Radiologist Workflow

Graduation Project Proposal

Proposed by a four-member software engineering and artificial intelligence team

16 December 2026

## Abstract

The proposed platform is a web-based research prototype that integrates adult glioma MRI segmentation with a traceable doctor–radiologist workflow. The application will connect patient records, encounters, imaging requests, MRI studies, AI analysis runs and reviewed radiology reports. A supported four-sequence MRI pipeline will generate dataset-defined segmentation masks, estimate regional volumes and display overlays for human inspection. Review decisions will refer to exact result versions so that revised outputs cannot inherit an earlier approval. The proposed data strategy combines authorized, de-identified research imaging with explicitly synthetic clinical records used for workflow demonstration. The AI model will process imaging inputs; fictional clinical histories will not be used to claim genuine multimodal prediction. The system will use React and TypeScript for the frontend, FastAPI and PostgreSQL for application services, and PyTorch/MONAI for segmentation. Evaluation will include a controlled segmentation experiment, physical-geometry verification, end-to-end workflow tests and permission checks. The expected contribution is a reproducible imaging-analysis pipeline and an integrated review process with preserved provenance. The project is intended for research and education; autonomous diagnosis, treatment selection and clinical deployment are outside its scope.

**Keywords:** adult glioma, MRI segmentation, medical image processing, clinical workflow, human review, provenance.



## 1. Introduction and problem statement

Brain MRI analysis produces images, segmentation outputs, measurements and interpretation that must remain associated with the correct patient encounter. A useful software prototype must preserve those relationships and communicate whether an AI result has been reviewed. Displaying an isolated prediction without its imaging request, source study or review state provides an incomplete workflow.

This project proposes a focused application for a specialist clinic working with a radiology service. The referring doctor will manage encounter context and imaging requests. The radiology user will import supported studies, inspect analysis results and prepare a report. The doctor will then review the approved report and record the subsequent plan. This setting defines the project scenario; local clinical requirements and usability assumptions will be discussed with a medical collaborator where available.

The technical AI task is segmentation of supported adult glioma MRI. Segmentation assigns image elements to defined regions, enabling visualization and quantitative measurement. It does not independently establish tumor pathology, select treatment or demonstrate screening performance across all neurological diseases.

### 1.1 Background and existing components

The BraTS dataset family provides a relevant research setting for multiparametric brain MRI segmentation. The historical BraTS protocol describes T1, post-contrast T1, T2 and FLAIR sequences with prepared images and expert-approved annotations. The exact task, files and label conventions will be fixed for the selected release. ([source](https://www.med.upenn.edu/cbica/brats2021/))

MONAI provides a medical-imaging development framework and training examples, while an official brain-tumor bundle provides a pretrained starting point for pipeline integration. These resources reduce implementation effort; their existence does not establish the reliability of the proposed system or replace evaluation. ([source](https://github.com/Project-MONAI/MONAI))

The project will contribute the application-specific workflow, validated imaging adapters, physical measurements, result provenance, versioned review and controlled experiments. No novel segmentation architecture or improved clinical outcome is claimed in advance.

### 1.2 Related methodological work

Baid et al. describe the BraTS 2021 benchmark for preoperative multiparametric MRI subregion segmentation and a separate radiogenomic classification task. This provides a methodological foundation for the proposed segmentation study; the current data-access route and release-specific label mapping remain separate implementation requirements. ([source](https://arxiv.org/abs/2107.02314))

Myronenko describes a 3D encoder–decoder with autoencoder regularization for brain-tumor segmentation. This is relevant architectural background for the selected residual-network baseline. The proposed MONAI SegResNet experiment will document its actual configuration and will not be presented as reproducing every component of the original autoencoder method. ([source](https://arxiv.org/abs/1810.11654))

## 2. Aim, objectives and research questions

### 2.1 Project aim

To design, implement and evaluate a research prototype that integrates supported adult glioma MRI segmentation with a traceable doctor–radiologist workflow, using de-identified research imaging and explicitly synthetic clinical records.

### 2.2 Measurable objectives

1. Implement patient, encounter, imaging-request, study, analysis-run and report records with relationships verified through predefined end-to-end scenarios.
2. Develop a four-sequence MRI input pipeline with explicit modality, spatial-geometry and provenance checks.
3. Establish a reproducible SegResNet baseline and evaluate whole-tumor, tumor-core and enhancing-tumor regions separately.
4. Display aligned overlays in axial, coronal and sagittal views and verify physical-volume calculations using analytical examples and independent image inspection.
5. Bind the use of AI in an approved report to an immutable segmentation version and require renewed review for revised AI results.
6. Enforce role and object permissions through server-side checks, including direct unauthorized API tests.
7. Measure full-job runtime and scripted workflow completion under a documented hardware/software configuration.

### 2.3 Research and engineering questions

The proposed AI experiment will compare a SegResNet baseline against the same model trained with an added intensity-perturbation strategy. The intervention will apply random intensity scaling and shifting after normalization; initial candidate ranges are 0.9–1.1 for scaling and −0.1 to +0.1 normalized units for shifting. The primary outcome will be region-macro Dice, calculated from the separately reported WT, TC and ET results under a fixed empty-reference policy. Volume error will be a secondary outcome. Final augmentation parameters will be frozen after a training/validation pilot, before the reserved test subset is inspected.

The engineering evaluation will assess whether the platform preserves correct encounter links and review-version relationships during normal processing, failed jobs, retries and revised analysis. A supervised prototype usability exercise may assess task completion and clarity if suitable participants are available. It will not establish clinical effectiveness.

## 3. Intended users, scope and requirements

### 3.1 Intended users

| User | Responsibility | Main interface |
|---|---|---|
| Referring doctor | Manage assigned encounters, request MRI, read approved reports and record the plan. | Patient/encounter workspace and imaging-request form. |
| Radiology user or reviewer | Import a study, inspect AI overlays and measurements, accept or reject a result and complete the report. | Imaging worklist, MRI viewer and review form. |
| Administrator | Manage users, role assignments, technical configuration and audit inspection. | Administration and audit pages with explicitly controlled access. |

Patient records will be managed by authorized staff in the core prototype. A patient-facing account is not required for the initial workflow. Students may represent clinical roles during demonstrations; clinical assessment of radiological correctness requires an appropriately qualified collaborator.

### 3.2 Core scope and boundaries

| Included in the assessed core | Deferred extension |
|---|---|
| One selected adult glioma task and one documented dataset release. | Thyroid analysis and additional tumor tasks. |
| Prepared, supported four-sequence NIfTI input. | General raw hospital DICOM ingestion and missing-modality inference. |
| One reproducible baseline and one controlled comparison. | Multiple large architectures or a claim of state-of-the-art performance. |
| Multiplanar MRI overlays, regional volumes and review/report workflow. | Full browser mask editing, advanced 3D tools and automated reporting. |
| Encounter-linked requests, studies, immutable outputs and audit events. | A complete hospital EHR or multi-institution deployment. |
| Doctor and radiology interfaces with server-side access checks. | Patient self-service, pharmacy dispensing, inventory, payments and delivery. |

### 3.3 Functional and quality requirements

The system shall create and retrieve assigned patient encounters, issue imaging requests and import a study into a selected request. It shall validate supported files before analysis, create an asynchronous AI run, expose processing status and preserve understandable failure information. It shall display the original supported images with the corresponding segmentation, region definitions, volumes and model provenance.

The reviewer shall be able to approve or reject a specific output and complete a versioned report. The doctor shall see whether a result is pending, unreviewed, approved, rejected or superseded. Original scans, model outputs and approved report versions shall remain traceable.

The implementation shall provide reproducible installation, private file access, validated inputs, explicit state transitions and auditable changes. Runtime targets will be established after the feasibility benchmark. No unmeasured accuracy or latency threshold is presented as an achieved result.

## 4. Proposed end-to-end workflow

### 4.1 Normal case progression

1. An authorized user creates or opens a synthetic patient record and starts an encounter containing relevant demonstration history.
2. The doctor creates an MRI request with a clinical reason, priority and supported examination type.
3. Radiology opens the request and imports an authorized research study with explicit sequence roles and source identifiers.
4. The backend validates the study. A valid import becomes eligible for analysis; an invalid import receives a rejection reason.
5. An AI worker processes the study, stores an immutable segmentation and measurement record, and marks the run ready for review.
6. The reviewer inspects the study and the exact output version, records a decision and approves or rejects the report.
7. The doctor reads the approved report in the encounter workspace and records the subsequent plan. The case timeline preserves each handoff.

See the [workflow architecture](architecture.md).

### 4.2 State and approval rules

The application will maintain separate states for imaging requests, study imports, AI runs and reports. An AI run may be QUEUED, RUNNING, SUCCEEDED or FAILED. A successful run does not constitute approval. Segmentation acceptance and report approval will be recorded independently: a reviewer may reject an AI mask and approve a manually authored report that explicitly excludes it. A report will retain its author, approved time and exact segmentation reference when AI was used.

A new model run or imported correction creates a new result version. Earlier approval remains attached to the earlier version and cannot silently approve a replacement. A reviewer may document a report without using AI, provided this is explicit and no unreviewed mask is represented as approved.

Failed jobs will retain their study association and safe error details. A controlled retry will create or resume the appropriate analysis record without duplicating the patient encounter or publishing duplicate approved outputs.

## 5. Dataset and patient-record strategy

### 5.1 Selected and verified imaging source

The selected primary cohort is Medical Segmentation Decathlon Task01 BrainTumour, downloaded from the MONAI-managed public AWS source under CC BY-SA 4.0. The 7,608,266,240-byte archive matched the official MD5. It contains 484 training MRI files with matching reference masks and 266 additional MRI files without supplied test masks. All training pairs passed header/geometry checks. The exact contract and local evidence are recorded in the [data plan](data-plan.md). ([source](https://registry.opendata.aws/msd/))

The original MRI channel order is FLAIR, T1w, T1gd and T2w. This adult glioma segmentation cohort provides no healthy-control screening benchmark or authentic linked patient EHR. BRATS_087 is reserved for the demo/pilot. A patient-level research split remains to be frozen; unlabeled test scans cannot produce supervised segmentation metrics.

### 5.2 Clinical demonstration records

The prototype will use approximately 10–20 internally consistent fictional clinical records for workflow scenarios. These will include encounters, symptoms, relevant history and documented allergies where needed. They will be generated by a controlled seed script and labeled synthetic. No hospital partnership or real patient EHR is assumed for the initial implementation.

Research imaging and synthetic clinical records will retain separate provenance. A DemoAssociation record will connect a research asset to the demonstration encounter. The interface will state that the clinical narrative is fictional and the image originates from de-identified research data.

| Data component | Origin | Use |
|---|---|---|
| MRI sequences and reference masks | Authorized research dataset. | Training, evaluation and permitted demonstrations. |
| Clinical narrative and patient identity | Fictional seed records. | Testing encounter management and professional handoffs. |
| Model prediction and volumes | Versioned pipeline execution. | Overlay display, technical evaluation and review. |
| Review/report actions | Identified demonstration users or qualified collaborators where available. | Workflow evidence; clinical correctness claims require appropriate expert assessment. |

The MRI model will consume imaging sequences. Synthetic history will not be used to claim genuine patient-specific multimodal prediction. Scans from unrelated source subjects will not be presented as longitudinal examinations of one real person. Optional genuine source metadata, if later imported, will remain separately tagged and will be joined only through documented source identifiers.

### 5.3 Data organization and reproducibility

A source manifest will record dataset, release, source subject/study identifiers, modality roles, file hashes, spatial metadata and split assignment. Reference masks will be restricted to training/evaluation paths and excluded from inference inputs. Repeated examinations and known source overlaps will remain within the same patient partition.

Public checkpoints may have been trained on public cases later selected for testing. Their exposure will be documented. When non-overlap cannot be established, pretrained results will be described as a pipeline demonstration; the controlled held-out experiment will use a documented training split and initialization.

## 6. AI and medical image-processing methodology

### 6.1 Input validation and preprocessing

The initial pipeline will require T1, post-contrast T1, T2 and FLAIR volumes from the same supported examination. Validation will check actual file content, dimensions, spatial units, affine/orientation consistency, voxel spacing, finite image values, required modality roles and nonempty image content. Missing or incompatible inputs will be rejected before inference.

Preprocessing will follow the selected model and dataset contract, including channel-wise intensity normalization and required cropping/padding. Already prepared research scans will not undergo unnecessary repeat registration or skull stripping. Any spatial transform will be recorded; categorical masks will use appropriate nearest-neighbor interpolation when resampled.

### 6.2 Segmentation baseline and integration

SegResNet implemented with PyTorch/MONAI is the proposed primary baseline. The official pretrained brain-tumor bundle will support the first integration proof. Its documented inputs are four aligned 1 mm volumes ordered T1c, T1, T2 and FLAIR, and its output channels represent TC, WT and ET. Its training provenance and prepared-input assumptions will be retained. ([source](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/docs/README.md))

The published bundle saves an exclusive mask using older 0/1/2/4 labels. MSD uses edema=1, non-enhancing tumor=2 and enhancing tumor=3. Its channel order also differs from the bundle. Semantic label and modality adapters are required before inference integration. An explicit, tested adapter will normalize output representation, filenames and channel ordering rather than treating these conventions as interchangeable. ([source](https://raw.githubusercontent.com/Project-MONAI/model-zoo/dev/models/brats_mri_segmentation/configs/inference.json))

The controlled experiment will use random initialization under a frozen patient-level split, configuration and compute budget. Both comparison arms will use the same architecture, spatial augmentations, optimization procedure and number of training updates; the added intensity perturbation will be the planned difference. Paired initialization seeds will be used where repeat runs are feasible. A small configuration, initially targeting batch size one and a 96 × 96 × 96 voxel patch, will be benchmarked and adjusted during the pilot if required. Candidate settings include sigmoid regional outputs, Dice-based loss, AdamW optimization and mixed precision. Final settings and seeds will be recorded before the comparison. Sliding-window inference will be used for complete volumes.

### 6.3 Regions and physical measurements

| Evaluation region | Selected MSD label union |
|---|---|
| Whole tumor, WT | Labels 1, 2 and 3. |
| Tumor core, TC | Labels 2 and 3. |
| Enhancing tumor, ET | Label 3; older supported representations use label 4. |

The verified MSD metadata governs these label definitions. WT, TC and ET are nested regions and their volumes will not be added together. The WT definition includes surrounding imaging abnormality and does not imply that every included voxel is histologically proven tumor tissue.

For an orthogonal grid with spacing in millimetres, regional volume in mL equals the region voxel count multiplied by the three voxel spacings and divided by 1,000. A general affine-based calculation will use the absolute spatial determinant after unit verification. For example, 10,000 region voxels at 1 mm isotropic represent 10 mL; this is an analytical verification case, not a patient finding.

Predictions will be displayed in a documented reference space. Selected cases will be compared in an independent image tool to verify orientation and overlay alignment. Original predictions and any later corrections will remain separate versions.

## 7. Frontend, backend and supporting technologies

The proposed stack uses one browser application, one modular backend and a separate AI worker. Exact versions will be selected and locked during the feasibility phase after GPU, library and viewer compatibility checks. The following technologies are selected primary components rather than a list of competing alternatives.

### 7.1 Frontend stack

| Technology | Planned responsibility | Design rationale |
|---|---|---|
| React and TypeScript | Role-specific screens, reusable components and typed application logic. | A shared frontend supports consistent encounter context across professional roles. |
| Vite | Frontend development and production build tooling. | Keeps the client as a focused browser application without a separate server-rendering framework. |
| Tailwind CSS | Layout, spacing and consistent responsive styling. | A compact design system can cover forms, worklists and result states. |
| React Router | Login, worklist, encounter and viewer routes. | Each route resolves to an authorized backend object. |
| TanStack Query | API request state, caching and AI-status polling. | Loading, failure and refresh behavior will be explicit. |
| NiiVue | Multiplanar NIfTI display and segmentation overlays. | Provides the viewer foundation; secure loading and review persistence remain application responsibilities. |

The frontend selection will be implemented against pinned maintainer APIs. NiiVue's current development is in its modern monorepo, which includes the core viewer and React bindings; a compatible release/API will be selected in the initial spike. ([source](https://github.com/niivue/mono))

Main screens will include login; doctor and radiology worklists; patient/encounter workspace; imaging-request form; study import and validation status; MRI viewer and measurements; review/report form; approved report view; and administration/audit pages. The encounter header will remain visible during clinically relevant actions.

### 7.2 Backend and persistence stack

| Technology | Planned responsibility | Design rationale |
|---|---|---|
| Python, FastAPI and Uvicorn | REST APIs, domain services and ASGI application serving. | Aligns backend work with the Python imaging/AI ecosystem. |
| Pydantic | Typed request/response schemas and validation. | Separates API contracts from database persistence. |
| SQLAlchemy 2.x | Database models, relationships and transactions. | Supports explicit ownership chains and integrity rules. |
| Alembic | Versioned database schema migrations. | Allows reproducible setup and controlled schema evolution. |
| PostgreSQL with psycopg | Patients, encounters, requests, runs, reports, access records and sessions. | Structured data remains authoritative in one relational store. |
| Celery and Redis | Dispatch inference tasks and coordinate background processing. | GPU computation is separated from browser request latency. |
| Protected filesystem storage | Original NIfTI, masks and exported reports. | Application-controlled keys and access checks avoid public image directories. |

FastAPI's documentation and its official full-stack template provide useful API and deployment references. The project will use a single SQLAlchemy persistence layer and dedicated Pydantic schemas; SQLModel is not an additional required layer. ([source](https://fastapi.tiangolo.com/features/))

Celery workers will run in a supported Linux environment, using Linux containers or a compatible Linux/WSL2 setup with verified GPU access. Native Windows Celery execution is not the proposed deployment path. ([source](https://docs.celeryq.dev/en/stable/faq.html))

Authentication will use an opaque server-side session with expiry and logout invalidation, an HttpOnly cookie, Secure transport outside local development, an appropriate SameSite policy and CSRF protection for state-changing requests. Passwords will use Argon2 through a maintained password-hashing library. The server will enforce role and object access on API and file endpoints; frontend visibility is not an authorization control. ([source](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html))

### 7.3 AI, imaging, deployment and verification tools

| Component | Proposed tools | Planned use |
|---|---|---|
| Model execution | PyTorch, MONAI and CUDA-compatible environment. | SegResNet training, transforms, inference and regional evaluation. |
| Imaging operations | NiBabel, NumPy and SimpleITK where required. | NIfTI loading, affine/spacing checks, array operations and verified spatial processing. |
| Independent inspection | 3D Slicer or an equivalent established image tool. | Reference checks for orientation, masks and measurements; no custom desktop editor is required. |
| Service deployment | Docker Compose; Nginx when exposed beyond local development. | Reproducible services, same-origin routing and HTTPS termination where configured. |
| Automated checks | Pytest and API tests; TypeScript checking/build; selected Playwright scenarios. | Geometry/unit checks, permissions, state transitions and complete workflow verification. |
| Collaboration | Git, GitHub and a dependency/version register. | Reviewed changes, issue tracking, attribution and reproducibility. |

No external generative-AI API is required for the segmentation workflow. AI-assisted development tools may support implementation, while team members remain responsible for reviewing and explaining the resulting system.

## 8. System architecture, database and interfaces

### 8.1 Application architecture

The React client will communicate with FastAPI through authenticated APIs. PostgreSQL will store structured records and authoritative run state. Protected file storage will contain image and output artifacts. Celery/Redis will dispatch work to the AI process, which will return validated result manifests. The viewer will load only artifacts authorized by the backend.

See the [architecture diagram](architecture.md).

After a validated study is submitted, the API will return a run identifier. The worker will verify input hashes, execute the pinned pipeline and write results to a temporary location. Output validation will precede publication of SUCCEEDED. The client will poll status and expose the review page only when the relevant artifacts are available. Processing errors will remain visible and auditable.

### 8.2 Principal database entities

| Entity | Key relationship or information |
|---|---|
| Patient and Encounter | One patient may have multiple encounters; the encounter stores authored clinical-demo context. |
| ImagingRequest | Belongs to one encounter; records requester, examination, reason, priority and state. |
| ImagingStudy and Series | Study belongs to a request; series store modality roles, file keys, geometry and hashes. |
| ResearchAsset and DemoAssociation | Preserve dataset/release/source identity and the explicitly simulated clinical association. |
| AIRun | Belongs to a study; stores model/checkpoint, preprocessing, inputs, timing, state and errors. |
| SegmentationVersion and Measurement | Preserve output artifacts, label schema, reference geometry and region values with units. |
| RadiologyReport and ReviewDecision | Reference the study and exact output version used; preserve author, decision and revision history. |
| User, RoleAssignment, Session and AuditEvent | Support scoped access, authenticated activity and traceable changes. |

The core ownership chain is Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion → reviewed report. The backend will derive patient context through these relationships and reject inconsistent cross-references. Transactions and unique operation/result keys will prevent partial publication and duplicate results on retry.

FHIR concepts will inform future mappings: Patient, Encounter, ServiceRequest, ImagingStudy, DiagnosticReport and Observation. The prototype does not claim FHIR conformance or require a complete FHIR server; a later export would need version-specific required fields, references and validation. ([source](https://www.hl7.org/fhir/R4/workflow.html))

### 8.3 Illustrative API contracts

| API operation | Intended behavior |
|---|---|
| POST /encounters | Create an encounter under an authorized patient. |
| POST /encounters/{id}/imaging-requests | Create an encounter-linked MRI request. |
| POST /imaging-requests/{id}/studies | Import a study into the selected request and initiate validation. |
| POST /studies/{id}/ai-runs | Create an idempotent analysis operation and return its run identifier. |
| GET /ai-runs/{id} | Return safe status, provenance and permitted result references. |
| POST /reports/{id}/approve | Approve a specific report version after authorization and reference checks. |

These operations illustrate the proposed contract. Final schemas will be generated and documented through the backend. Arbitrary user-supplied filesystem paths will not be accepted as worker inputs.

## 9. Evaluation and acceptance criteria

### 9.1 Segmentation evaluation

The patient-level training/validation/test manifest will be fixed before the final experiment. Repeated examinations, release aliases and known source-cohort overlaps will be checked. Preprocessing, thresholds, label adapters, postprocessing and empty-region rules will be frozen before testing.

The report will present per-region Dice, HD95 in millimetres, absolute volume error in mL, relative volume error for nonzero references, and missed/empty-region counts. It will also report model and complete-job latency on named hardware. Empty-reference behavior and physical spacing will be checked against the pinned metric implementation. ([source](https://monai.readthedocs.io/en/stable/metrics.html))

For the planned Dice summary, a nonempty reference with an empty prediction will score zero. Empty-reference regions will be excluded from the Dice mean, with their count and predicted false-positive volume reported separately. HD95 cases without both nonempty regions will be identified as undefined/missed and reported with explicit counts rather than hidden in an aggregate. This policy will be implemented consistently in both experiment arms.

Patient counts, exclusions, configuration, seeds, checkpoint provenance and representative failures will be documented. A small number of repeat runs will be used where feasible; single-run variability limitations will be stated otherwise. An empty prediction will not be interpreted as absence of tumor, and glioma-only evaluation will not establish general screening specificity.

### 9.2 Software verification and completion criteria

| Requirement | Acceptance evidence |
|---|---|
| Reproducible installation | A documented fresh setup applies migrations and loads fictional seed cases without manual database edits. |
| Correct case association | Normal and failure scenarios preserve the intended patient/encounter/request/study chain. |
| Supported input handling | Missing, corrupt and spatially incompatible inputs are rejected before inference. |
| Geometry and measurements | Overlays align in three planes; analytical volumes and selected independent checks agree. |
| Versioned review | A replacement mask or new run requires a new review and cannot inherit approval. |
| Access control | Direct API tests deny unassigned-case access and unauthorized image/report operations. |
| Reliable background processing | A controlled worker failure is visible; retry does not duplicate clinical records or approved output. |
| Research transparency | Released artifacts identify sources, split, model/configuration and observed results without substituting reference masks for predictions. |

A scripted demonstration will show one complete encounter from MRI request to approved report and doctor review. It will also show an invalid upload and an unauthorized request. If medical collaborators participate in usability review, their role, task and limitations will be recorded separately from the model experiment.

## 10. Security, ethics and limitations

Only authorized, de-identified research imaging and synthetic clinical narratives are assumed for the prototype. Dataset agreements, citation requirements and redistribution restrictions will be recorded before use. Real institutional records would require a separate authorized acquisition process and appropriate oversight.

Uploads will remain outside public web roots. File-content checks, decompressed-size limits, controlled storage keys and private download endpoints will reduce unsafe parsing and exposure. Secrets will remain outside source control. Significant access and changes will be logged without placing clinical content in routine diagnostic logs. Demonstration database and artifact backup/restore will be documented.

The clinical scope remains specialist-reviewed research assistance. No autonomous cancer diagnosis, medication selection, survival estimate or treatment response claim is proposed. Performance on prepared research images will not establish performance on arbitrary clinical scans. A student review action demonstrates workflow behavior and does not constitute radiological validation.

Dependency versions and licenses will be recorded. Reused components, pretrained weights and datasets will be attributed separately from the team's code and experiments. Source-code licenses will not be assumed to cover all referenced data or checkpoints.

## 11. Resources, team and implementation plan

### 11.1 Available resources and feasibility phase

The four-member team has web-development and Python experience and access to RTX 4060, RTX 5060 and RTX 3060 GPUs. Exact VRAM, system RAM, storage and GPU/software compatibility will be verified during the preliminary phase. Separate machines do not provide automatically pooled GPU memory.

The first benchmark will measure a prepared-study inference run and a small training configuration. Patch size, model width and mixed precision will be selected from measured memory/runtime. Local hardware is the initial plan; additional compute will be considered only after a measured requirement and current cost estimate. No fixed training duration or cloud budget is assumed.

### 11.2 Responsibilities

| Member | Primary responsibility | Shared integration responsibility |
|---|---|---|
| 1 | AI data preparation, model configuration, training and evaluation. | Coordinate label/geometry assumptions and result manifests. |
| 2 | MRI validation, viewer integration, overlays and physical measurements. | Verify model-output alignment and review presentation. |
| 3 | Backend, database, authorization, queue and provenance. | Enforce object relationships, transactions and result/version state. |
| 4 | Frontend, worklists, encounter interface and complete demonstration. | Integrate API contracts, failure states and reviewer actions. |

All members will contribute to code review, integration, testing and documentation. Weekly demonstrations will exercise a connected workflow rather than isolated portal features.

### 11.3 Proposal milestone and technical schedule

The immediate documentation and idea-presentation milestone is approximately one month. During that period the team will finalize the scope and prepare the workflow, architecture and evaluation design. Authorized MSD data acquisition and a reference-mask imaging/workflow demonstrator are complete. A genuine aligned inference result and GPU benchmark remain the next feasibility targets. The final test subset will be reserved after acquisition; cases used for environment testing or pilot tuning will be excluded from it.

The following 16-week effort model may overlap that initial month and will be rebased to the university's actual technical deadline. It is a planning estimate rather than a confirmed delivery date.

| Weeks | Planned output and gate |
|---|---|
| 1–2 | Dataset/input contract, initial split with reserved test cases, source manifest, compatible environment, aligned prediction and GPU benchmark. |
| 3–4 | Patient/encounter/request chain, protected import, queued analysis and initial viewer; proposal/idea presentation. |
| 5–6 | Reproducible baseline, split manifest, regional volumes and immutable run/output records. |
| 7–8 | Versioned review/report workflow, authorization checks and the planned comparison experiment. |
| 9–10 | Complete doctor result workspace, encounter timeline and controlled failure/retry behavior. |
| 11–12 | End-to-end verification, selected usability work if available and feature freeze. |
| 13–14 | Frozen final model/procedure, held-out evaluation and failure analysis. |
| 15–16 | Installation package, final report, demonstration assets and defense rehearsal. |

### 11.4 Principal risks and responses

| Risk | Planned response |
|---|---|
| Dataset access or terms prevent intended use. | Resolve before training; select a verified alternative with the supervisor if needed. |
| Model configuration exceeds available memory. | Benchmark early, use a smaller measured patch/model setup and revise the experiment if necessary. |
| Spatial or label adapter errors. | Block publication until geometry, channel order and label mapping checks pass. |
| Public-data/checkpoint overlap. | Use documented controlled training or label pretrained evaluation as an integration demonstration. |
| Scope expansion delays the core workflow. | Keep patient/pharmacy/DICOM extensions outside mandatory completion gates. |
| No qualified medical collaborator is available. | Limit claims to technical research/workflow verification and document that clinical correctness/usability remain unestablished. |

## 12. Expected contribution and deliverables

The anticipated contribution is a reproducible imaging-analysis pipeline and a provenance-preserving workflow connecting an imaging request to a specific model output, human review and approved report. A controlled segmentation experiment will assess one predefined methodological change under a fixed evaluation protocol. The software evaluation will test the integrity of case links, permissions, result versions and failure recovery.

Final deliverables will include the working web application; source code with attribution; environment/deployment configuration; versioned schemas and seed data; model/configuration artifacts where redistribution is permitted; experiment manifests and results; test evidence; user/developer documentation; and a complete demonstration and academic report.

Patient accounts, a limited prescription/dispensing handoff, 3D rendering, controlled external mask correction and DICOM interoperability may be added after the core acceptance criteria are met. OHIF, Orthanc and DICOM SEG tooling are candidate interoperability components, not dependencies of the initial NIfTI prototype.

The proposed scope provides assessable work across artificial intelligence, image processing, database design, backend services and frontend engineering. Completion will be judged by implemented behavior and reproducible evidence, with clinical and research limitations stated explicitly.

## References and implementation resources

The bibliography identifies the primary sources supporting the proposed design and the main reusable components. Documentation and public access guidance were checked on 13 December 2026. Compatibility and performance will be established during implementation.

1. University of Pennsylvania, CBICA. “BraTS 2021: Multimodal Brain Tumor Segmentation Challenge.” [Official protocol and data description](https://www.med.upenn.edu/cbica/brats2021/).
2. BraTS organizers, Synapse. “Data Access.” [Post-challenge access guidance](https://www.synapse.org/Synapse:syn25829067/discussion/threadId=12691).
3. Project MONAI. “MONAI.” [Framework and Apache 2.0 source](https://github.com/Project-MONAI/MONAI).
4. Project MONAI. “3D Brain Tumor Segmentation Tutorial.” [Training example](https://github.com/Project-MONAI/tutorials/blob/main/3d_segmentation/brats_segmentation_3d.ipynb). The example uses the Medical Segmentation Decathlon task and requires adaptation to the selected release.
5. Project MONAI. “BraTS MRI Segmentation.” [Model bundle](https://github.com/Project-MONAI/model-zoo/tree/dev/models/brats_mri_segmentation), [model documentation](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/docs/README.md) and [inference configuration](https://raw.githubusercontent.com/Project-MONAI/model-zoo/dev/models/brats_mri_segmentation/configs/inference.json).
6. NiiVue contributors. “NiiVue Monorepo.” [Viewer, React bindings and BSD 2-Clause source](https://github.com/niivue/mono).
7. FastAPI contributors. [FastAPI documentation](https://fastapi.tiangolo.com/) and [Full Stack FastAPI Template](https://github.com/fastapi/full-stack-fastapi-template). The template is an MIT-licensed reference scaffold; its data layer will be adapted to the proposed design.
8. SQLAlchemy authors. [SQLAlchemy 2.0 documentation](https://docs.sqlalchemy.org/en/20/) and [Alembic documentation](https://alembic.sqlalchemy.org/en/latest/).
9. Celery contributors. [Celery documentation and platform FAQ](https://docs.celeryq.dev/en/stable/faq.html).
10. OWASP Foundation. [Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).
11. HL7 International. [FHIR R4 workflow](https://www.hl7.org/fhir/R4/workflow.html) and [DiagnosticReport](https://www.hl7.org/fhir/R4/diagnosticreport.html).
12. Project MONAI. [Metrics documentation](https://monai.readthedocs.io/en/stable/metrics.html).
13. Frontend maintainers. [React](https://react.dev/learn), [TypeScript](https://www.typescriptlang.org/docs/), [Vite](https://vite.dev/guide/), [Tailwind CSS](https://tailwindcss.com/docs/installation/using-vite), [React Router](https://reactrouter.com/start/declarative/installation) and [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/overview).
14. Baid, Ujjwal, et al. 2021. “The RSNA-ASNR-MICCAI BraTS 2021 Benchmark on Brain Tumor Segmentation and Radiogenomic Classification.” arXiv:2107.02314. [Primary benchmark paper](https://arxiv.org/abs/2107.02314).
15. Myronenko, Andriy. 2018. “3D MRI Brain Tumor Segmentation Using Autoencoder Regularization.” arXiv:1810.11654. [Primary architecture paper](https://arxiv.org/abs/1810.11654).

## Expanded implementation design

The [12-view system design book](design/README.md) specifies context, containers, workflows, entity models, analysis sequence, state rules, permissions and wireframes. The [implementation notes](design/implementation-notes.md) define target API and publication/review invariants; these remain proposed capabilities.
