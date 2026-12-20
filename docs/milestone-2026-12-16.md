> Historical December 16 evidence for the MRI demo. The [current proposal](proposal.md) defines the CT scope.

# Brain MRI Workflow
## Documentation and feasibility milestone
16 December 2026. Enawy graduation project. Working title; final branding remains open.

We propose a doctor-radiology platform that keeps patient encounters, MRI requests, imaging studies, segmentation outputs and reviewed reports connected. The AI task is adult glioma segmentation on supported prepared MRI. The project combines image processing, a controlled AI experiment and traceable software workflow.

### Current position
The documentation baseline and an executable local feasibility demo are ready for supervisor review. The demo renders real MRI and supplied reference masks, calculates physical region volumes, and persists a fictional request-to-report handoff. An AI model has not yet been run.

| Area | Evidence today | Next gate |
|---|---|---|
| Data | Verified MSD cohort and image/mask geometry | Freeze patient-level research split |
| Imaging | Four sequences, three planes, reference overlays and measurements | Independent Slicer comparison |
| Workflow | Persisted fictional encounter, review and report | Authenticated multi-user integration |
| AI | Task, adapter and evaluation plan specified | Pinned inference and GPU benchmark |
| Delivery | Repository, checks and presentation walkthrough | Supervisor feedback and assigned dates |

### Scope and intended users
The referring doctor creates the encounter and requests MRI. A radiology user imports the study, examines outputs and approves a report. The assessed core excludes pharmacy dispensing, patient accounts, thyroid analysis and hospital DICOM archive integration. Autonomous diagnosis and treatment selection are outside the project scope.

The immediate goal is a coherent documentation milestone and a small demonstrable technical foundation. The proposed technical schedule remains an effort estimate until the university deadline is confirmed.

<!-- page -->
## 1. Connected workflow and responsibilities
The software must preserve the same case as work passes between the doctor and radiology. A report may use an accepted model output or explicitly exclude a rejected one. A revised output requires a fresh review; approval is not a permanent property of a patient.

![Target workflow, including the planned AI worker](evidence/workflow.png)

| User | Main responsibility |
|---|---|
| Referring doctor | Open encounter, request MRI and review the approved report. |
| Radiology reviewer | Import supported imaging, inspect exact outputs and complete the report. |
| Administrator | Manage users, roles and technical configuration in the integrated application. |

### Application record versus research image
A fictional patient is connected to an encounter and imaging request. A separate research asset preserves the source dataset and subject identifier. Their association is explicitly simulated; it does not create an authentic matched electronic health record. The MRI model consumes image sequences, not the fictional narrative.

Target ownership: Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion. Report references the study and exact result used. The proposed entity model is recorded in docs/design-schema.md; the demo currently persists a smaller encounter aggregate in SQLite.

<!-- page -->
## 2. Verified dataset and exact imaging contract
The selected cohort is [Medical Segmentation Decathlon Task01 BrainTumour](https://registry.opendata.aws/msd/), managed publicly by MONAI under CC BY-SA 4.0. The original metadata identifies glioma segmentation images and masks. The downloaded archive contains 484 labeled MRI cases and 266 additional MRI cases without supplied reference labels.

| Verification | Result |
|---|---|
| Archive size | 7,608,266,240 bytes |
| Official MD5 match | 240a19d752f0d9e9101544901065d872 |
| Training pairs | 484 MRI files and 484 matching masks |
| Spatial/header checks | All 484 pairs passed; 266 additional MRI headers checked |
| Local storage | E:/BrainMRI-Data/MSD/Task01_BrainTumour |

Original MRIs have four channels in this order: FLAIR, T1w, T1gd (post-contrast T1), T2w. A mask pairs by the identical filename. The prepared BRATS_087 example splits these into four 3D volumes without changing their values or spatial geometry.

| Raw mask value | Meaning | Measurement membership |
|---|---|---|
| 0 | Background | None |
| 1 | Edema | WT |
| 2 | Non-enhancing tumor | WT and TC |
| 3 | Enhancing tumor | WT, TC and ET |

WT={1,2,3}; TC={2,3}; ET={3}. These regions overlap and their volumes must not be added. Raw label numbers vary between BraTS-derived releases. The earlier proposed 2023 mapping has been replaced with this verified MSD mapping.

This cohort does not provide healthy-control screening evidence, every brain tumor type or identifiable patient records. BRATS_087 is a demo/pilot case and is excluded from an untouched final test set. No complete experimental split or segmentation accuracy result is claimed yet.

<!-- page -->
## 3. Architecture and implementation choices
The final design separates workflow records, protected image artifacts and background model execution. PostgreSQL will own relationships and durable state; the queue will dispatch work. [NiiVue](https://niivue.com/docs/) renders NIfTI files in the browser; 3D Slicer supports independent inspection and export. Slicer is not embedded in the website.

![Proposed target architecture](evidence/architecture.png)

| Layer | Planned integrated stack | Current feasibility slice |
|---|---|---|
| Interface | React, TypeScript, Vite, Tailwind, NiiVue | Static JavaScript/CSS and NiiVue 0.69.0 |
| API and persistence | FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic | FastAPI and local SQLite aggregate |
| Imaging | NiBabel, NumPy; SimpleITK if required | Geometry validation and reference volumes |
| Inference | PyTorch, MONAI, SegResNet, Celery/Redis | Not implemented or benchmarked |
| Delivery | Docker Compose after feasibility | Loopback-only local launcher |

The demo accepts only its configured prepared case, validates stage transitions, rejects stale version writes and freezes an approved report. It does not implement secure role/object authorization or arbitrary study upload. It must remain a local research demonstration.

Dependencies and the viewer package are pinned. The NiiVue bundle is stored locally with its license; no runtime CDN is required. The lightweight spike is documented as ADR 0002 and does not silently replace the proposed final architecture.

<!-- page -->
## 4. Requirements and verification evidence
The main functional requirements are an encounter/request/study chain; validated imaging; asynchronous inference; aligned overlays and volumes; exact-version review; independent report approval; doctor access; and server-side role/object permissions. Reproducibility, provenance and controlled recovery are nonfunctional requirements.

| Requirement group | Evidence now | Remaining work |
|---|---|---|
| FR-01 to FR-03: linked records | Fictional encounter, request and fixed study handoff | Full schema, imports and authenticated ownership |
| FR-04 and FR-06: imaging | Shape/affine/unit validation, real overlay and reference measurements | Broader corrupt-input tests and Slicer cross-check |
| FR-05: inference | Planned independent worker and run contract | Genuine model output, queue and runtime evidence |
| FR-07 to FR-09: review/report | Reference acceptance/rejection, report freezing and persisted doctor review | Immutable AI versions, amendments and real reviewer identity |
| FR-10: authorization | Cross-origin write guard in local spike | Server-side roles and object permissions |

Five automated tests exercise analytical volume calculations, unit/geometry handling, rejected-reference reporting, persisted workflow, stale versions, encounter isolation and cross-origin writes. A headless Edge check loads the real viewer, follows the approved-report handoff, refreshes persisted state, switches all four sequences, uses 3D rendering controls and toggles the overlay. Browser evidence is stored with the repository.

Volume is computed as region voxel count × absolute spatial affine determinant, converted from verified units to mL. Analytical checks include 10,000 voxels at 1 mm isotropic = 10 mL and an anisotropic example. The reference BRATS_087 volumes are WT 64.878 mL, TC 19.492 mL and ET 7.838 mL. These describe supplied annotations, not model predictions or clinical findings.

Successful software checks establish the tested behavior only. They do not establish annotation correctness, diagnostic accuracy or clinical effectiveness.

<!-- page -->
## 5. AI research and evaluation plan
The first AI gate is a pinned MONAI inference execution with recorded model/configuration hashes, input order, output encoding, GPU memory and complete-job runtime. The [MONAI brain-tumor tutorial](https://github.com/Project-MONAI/tutorials/blob/main/3d_segmentation/brats_segmentation_3d.ipynb) is an implementation reference, not a substitute for the team's experiment.

The selected pretrained bundle may expect channels ordered T1c, T1, T2, FLAIR and may save older 0/1/2/4 labels. A tested adapter must map anatomical meanings to MSD. The reference mask must never be an inference input. Predictions and reference annotations must remain distinguishable in files, measurements and the interface.

### Controlled comparison
Compare a SegResNet baseline against the same baseline with added intensity perturbation. Freeze patient-level splits, preprocessing, initialization, seed policy, training budget and model selection before evaluating the reserved test subjects. BRATS_087 and other pilot/tuning cases cannot enter that final test subset. Known aliases and repeated scans must remain in the same partition.

Report WT/TC/ET Dice, HD95 in mm, absolute volume error in mL, empty-region counts and measured runtime. Report empty-reference false positives separately and state the policy for undefined HD95. Include failures as well as representative successes. The 266 unlabeled cases cannot supply these supervised metrics by themselves.

Public checkpoints may have seen the same public subjects. Where non-overlap cannot be established, describe their results as integration evidence. Independent performance claims require a documented controlled training and test protocol.

### Available computing resources
The team reports Python/web experience and access to RTX 4060, 5060 and 3060 GPUs. Exact VRAM, RAM, CUDA compatibility, patch size and runtime still need measurement. Separate GPUs across machines do not automatically pool memory. Use a measured patch-based pilot before choosing a full experiment budget. No cloud expenditure or training-duration claim is assumed.

<!-- page -->
## 6. Delivery plan and supervisor decisions
The documentation/idea presentation is due in about one month. The final technical deadline and named member assignments remain to be confirmed. This four-week sequence is relative to the next team planning session.

| Week | Main output | Exit evidence |
|---|---|---|
| 1 | Freeze scope/data contract; run a pinned model and GPU pilot | Real prediction, semantic adapter checks and runtime |
| 2 | Integrate encounter/request/study records and viewer | Correct ownership and authenticated API slice |
| 3 | Add background run status and versioned review/report | Persisted model-to-report scenario and rejection path |
| 4 | Verify, document and rehearse | Fresh setup, known failures and supervisor presentation |

Suggested responsibilities: AI/evaluation; imaging/viewer; backend/data; frontend/workflow. Imaging ownership is assigned; named team assignments remain to be recorded. All four members share integration, review and documentation.

| Risk | Response |
|---|---|
| Label, channel or geometry mismatch | Block output publication until explicit adapter checks pass. |
| Limited GPU memory or time | Benchmark early and choose a measured small configuration. |
| Scope expansion | Keep pharmacy, patient accounts and DICOM outside core acceptance. |
| Public-cohort/checkpoint overlap | Preserve provenance and limit pretrained claims to integration. |
| No medical collaborator | Report technical research evidence; avoid clinical validation claims. |

### Decisions requested from the supervisor
Confirm the glioma task, MSD cohort, comparison experiment, acceptance criteria and technical deadline. Identify a clinical adviser where possible. Branding remains provisional.


<!-- page -->
## 7. Demonstration and source record
The local demo is available at http://127.0.0.1:8765 after running START_DEMO.cmd in the deliverables folder. The full walkthrough and failure/rejection scenario are in docs/demo-guide.md.

1. Create a new fictional demonstration encounter and request MRI.
2. Import the verified case. Show three planes, sequences and the supplied reference overlay.
3. Explain reference volumes; accept or reject the annotation for this exercise.
4. Approve the demonstration report, review it as the doctor and refresh to show persistence.

Say explicitly: these are supplied reference annotations; the project has not yet executed its AI model. Role labels demonstrate handoff, not implemented security.

![Executable local imaging workspace using a supplied reference mask](evidence/imaging-workspace.png)

### Main sources and attribution
The [MSD registry](https://registry.opendata.aws/msd/) and [Antonelli et al. (2022)](https://doi.org/10.1038/s41467-022-30695-9) identify the cohort and attribution. MRI-derived screenshots retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) attribution; they combine rendered research imaging with a fictional interface. Code licenses are separate.

Implementation references: [NiiVue](https://niivue.com/docs/), [FastAPI](https://fastapi.tiangolo.com/), [MONAI](https://github.com/Project-MONAI/MONAI) and the [MONAI model bundle](https://github.com/Project-MONAI/model-zoo/tree/dev/models/brats_mri_segmentation). Source access and local checks were recorded on 16 December 2026. Detailed requirements, API boundaries, proposed entity model and evidence remain versioned in the project repository.
