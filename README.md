# Brain MRI Workflow

**AI-assisted glioma segmentation and a connected doctor–radiologist review workflow.**

An Enawy graduation project bringing patient context, brain MRI analysis, regional
measurements and reviewed reports into one traceable case. The platform is designed
for a specialist clinic working with a radiology service.

**Stage: documentation plus an executable local imaging/workflow feasibility demo.**
The verified MSD cohort, NiiVue reference-overlay viewer, physical measurements and
SQLite encounter/report handoff are ready. AI inference and authenticated production
services are still pending. The repository name is temporary.

**For the doctor:** [current milestone](docs/milestone-2026-12-16.md),
[presentation guide](docs/demo-guide.md), [defense notes](docs/supervisor-questions.md).

[Progress report - Word](docs/proposal/doctor-progress-2026-12-16.docx) ·
[Progress report - PDF](docs/proposal/doctor-progress-2026-12-16.pdf)

**System design:** [12-view design atlas](docs/design/README.md) ·
[Design PDF](docs/design/System_Design_2026-12-16.pdf) ·
[Editable layouts and workflows](docs/design/atlas.md).
The offline HTML book includes search, navigation, zoom and the three proposed screen wireframes.

![Real MRI viewer with supplied reference annotation](docs/evidence/imaging-workspace.png)

[Project proposal](docs/proposal.md) · [Architecture](docs/architecture.md) ·
[First-month plan](docs/first-month-plan.md) · [Task backlog](docs/backlog.md) ·
[Contributing](CONTRIBUTING.md)

## What we are building

The doctor opens a patient encounter and requests an MRI. Radiology imports a supported
study, runs AI segmentation and reviews the resulting overlays and measurements.
The approved report returns to the doctor within the same encounter.

The AI component focuses on **adult glioma segmentation**: identifying dataset-defined
regions within a supported MRI study. Human review, patient association and result
provenance are part of the core workflow.

This is an educational research prototype. Autonomous diagnosis, treatment selection
and clinical deployment are outside its current scope.

## The patient journey

```mermaid
flowchart TD
    A[Doctor opens a patient encounter] --> B[Doctor requests brain MRI]
    B --> C[Radiology imports a supported study]
    C --> D{Input validation}
    D -->|Pass| E[AI segmentation and regional measurements]
    D -->|Fail| F[Explain the issue and correct the import]
    F --> C
    E --> G[Radiology reviews the exact result version]
    G --> H[Approved report with AI use recorded explicitly]
    H --> I[Doctor reviews the report and records the plan]
```

Segmentation acceptance and report approval are separate decisions. A reviewer may
reject an AI mask and issue a manually authored report that explicitly excludes it.
A revised mask or new analysis run requires a fresh review.

## Core capabilities planned

- **Encounter management:** keep patient context, imaging requests and reports linked.
- **Validated MRI import:** require supported T1, post-contrast T1, T2 and FLAIR volumes.
- **Background analysis:** track queued, running, completed and failed inference jobs.
- **Imaging review:** display aligned overlays in axial, coronal and sagittal views.
- **Regional measurements:** estimate WT, TC and ET volumes using physical image geometry.
- **Versioned reporting:** preserve the exact output, reviewer decision and approved report.
- **Controlled access:** enforce role and object permissions on APIs and image downloads.

The assessed core serves doctors and radiology users. Patient accounts, pharmacy
dispensing, thyroid analysis, advanced mask editing and DICOM archive integration
are deferred extensions. See the [scope](docs/scope.md) and
[requirements](docs/requirements.md).

## How the data fits together

| Data | Source | Purpose |
|---|---|---|
| MRI volumes and reference masks | Authorized, de-identified research dataset | Imaging research, evaluation and permitted demonstrations |
| Patient identity and clinical narrative | Clearly fictional seed records | Demonstrate encounters and professional handoffs |
| Predictions and measurements | A documented model execution | Display, evaluation and human review |

The selected cohort is **MSD Task01 BrainTumour**: 484 labeled MRI cases and 266
unlabeled test scans, acquired and checksum-verified. Raw research files remain outside
Git. The exact modality order, region mapping and limitations are in the [data plan](docs/data-plan.md).

Research imaging and fictional clinical history remain separately identified. Their
association creates a simulated demonstration case, not an authentic matched medical
record. The segmentation model consumes MRI sequences, not invented patient histories.

The application will preserve this ownership chain:

```text
Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion
```

The report references the study and the exact segmentation version used, if any.
The [data plan](docs/data-plan.md) defines source identifiers, manifests, hashes and
patient-level splits. Research images, credentials and model weights stay outside Git;
see the [data policy](data/README.md).

## Planned technology stack

| Layer | Technologies | Responsibility |
|---|---|---|
| Web application | React, TypeScript, Vite, Tailwind CSS | Worklists, encounter pages, import forms and reporting |
| MRI viewer | NiiVue | Multiplanar images and segmentation overlays |
| API | Python, FastAPI, Pydantic | Validated contracts, authorization and workflow rules |
| Persistence | PostgreSQL, SQLAlchemy, Alembic | Linked records, transactions and schema migrations |
| Background processing | Celery, Redis | Dispatch inference tasks on a supported Linux runtime |
| Segmentation | PyTorch, MONAI, SegResNet baseline | Initial inference proof and later controlled experiments |
| Image processing | NiBabel, NumPy, SimpleITK where required | Volume loading, geometry checks and measurements |
| Deployment | Docker Compose after the feasibility spike | Reproducible application, database and worker services |

These are selected implementation directions. Dependencies will be tested and pinned
during the first feasibility milestone. The [architecture document](docs/architecture.md)
describes service boundaries, API operations and result ownership.

## First-month demonstration

**Target:** one fictional clinical case linked to an authorized research MRI, from
request to reviewed report and doctor review.

| Week | Focus | Target evidence |
|---|---|---|
| 1 | Data access and imaging feasibility | One genuine model output, verified alignment and GPU benchmark |
| 2 | Encounter, request and study integration | Correct patient/source associations and an initial viewer |
| 3 | Analysis and reporting | Connected job status, overlays, measurements and persisted review |
| 4 | Verification and presentation | Repeatable demonstration, failure scenarios and documentation |

The initial proof may use a documented pretrained checkpoint. Later model research
will use a controlled experiment and a reserved patient-level test subset. Pretrained
results on potentially overlapping public cases will not be claimed as independent
evaluation. Reference masks and model predictions will always be distinguished.

Track delivery through the [four-week plan](docs/first-month-plan.md),
[initial backlog](docs/backlog.md) and [demo acceptance checklist](docs/demo-acceptance.md).
The [evaluation plan](docs/evaluation-plan.md) covers regional Dice, HD95, volume error,
runtime and software verification; no performance results are claimed yet.

## Repository structure

```text
brain-mri-workflow/
├── demo/                 Executable local reference-imaging feasibility demo
├── tests/                Measurement and workflow checks
├── frontend/             Web interface and viewer implementation boundary
├── backend/              API, persistence and workflow implementation boundary
├── ai/                   Inference and later training/evaluation boundary
├── docs/
│   ├── proposal/         Supervisor-facing Word proposal
│   ├── decisions/        Architecture decision records
│   └── ...               Scope, requirements, data, evaluation and delivery plans
├── data/                 Data policy only; scans remain external
├── scripts/              Documentation validation
└── .github/              Issue and pull-request templates
```

## Get started

With repository access and Git installed, clone the project:

```sh
git clone https://github.com/AbdelrahmanSaeed5/brain-mri-workflow.git
cd brain-mri-workflow
```

Read the [proposal](docs/proposal.md), agree the [requirements](docs/requirements.md)
and assign the first [backlog items](docs/backlog.md). Each implementation directory
describes its first milestone: [frontend](frontend/README.md),
[backend](backend/README.md) and [AI](ai/README.md).

To check local documentation links with Python 3.9 or newer:

```sh
python scripts/check_docs.py
```

Run the local demonstrator after preparing the case:

```sh
python -m pip install -r demo/requirements.txt
python scripts/start_demo.py --data /path/to/BRATS_087
```

Open http://127.0.0.1:8765. See the [complete setup and walkthrough](docs/demo-guide.md).
The demo uses a supplied reference mask, plain JavaScript and SQLite; the target
React/PostgreSQL/MONAI system remains the next implementation phase.

Run software checks with `python -m unittest discover -s tests -v` after installing
the demo dependencies and `httpx==0.29.0`.

## Documentation

| Document | What it covers |
|---|---|
| [Formal proposal](docs/proposal.md) | Objectives, methodology, design and academic contribution |
| [Supervisor proposal — Word](docs/proposal/supervisor-proposal-2026-12-13.docx) | Submission document using the earlier working title NeuroCare AI |
| [Scope](docs/scope.md) | Intended users, core deliverable and deferred extensions |
| [Requirements](docs/requirements.md) | Functional requirements and verification evidence |
| [Architecture](docs/architecture.md) | Services, ownership chain and API boundaries |
| [Data plan](docs/data-plan.md) | Imaging inputs, source provenance and research partitions |
| [Evaluation plan](docs/evaluation-plan.md) | Model and software assessment |
| [Research sources](docs/research-sources.md) | Dataset and implementation references |
| [Decision records](docs/decisions/README.md) | Design choices and unresolved questions |

## Working as a team

| Responsibility | Main focus |
|---|---|
| AI and evaluation | Data access, inference, experiments and metric interpretation |
| Imaging and visualization | Input validation, geometry, overlays and physical measurements |
| Backend and data | Database, permissions, jobs, provenance and report versions |
| Frontend and workflow | Worklists, encounter context, UI states and integrated demonstration |

Actual member assignments are still to be recorded. All four members contribute to
integration, review and documentation. Use small reviewed changes and demonstrate
the connected workflow each week. See [CONTRIBUTING.md](CONTRIBUTING.md).

Repository owner: [AbdelrahmanSaeed5](https://github.com/AbdelrahmanSaeed5).
The team has not selected a source-code license; third-party components, datasets and
checkpoints retain their own terms and attribution requirements.
