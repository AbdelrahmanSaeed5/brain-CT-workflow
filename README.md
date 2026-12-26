# Brain Tumor Imaging Workflow

**AI-assisted 3D brain tumor segmentation across CT and MRI, integrated into a traceable doctor–radiologist clinical workflow.**

[![Documentation and demo checks](https://github.com/AbdelrahmanSaeed5/brain-CT-workflow/actions/workflows/checks.yml/badge.svg)](https://github.com/AbdelrahmanSaeed5/brain-CT-workflow/actions/workflows/checks.yml)

A four-member software engineering and artificial intelligence graduation project uniting patient encounters, brain **CT & MRI** study validation, asynchronous 3D tumor segmentation, physical volume measurements (mL), and versioned radiology reporting in one auditable case record.

> **Research prototype notice:** Built for academic research and workflow engineering using de-identified public imaging cohorts and explicitly fictional clinical encounters. Autonomous clinical diagnosis, treatment selection, and radiotherapy dose computation are outside project scope.

![Multiplanar NiiVue imaging workspace with reference overlay](docs/evidence/imaging-workspace.png)

---

## Quick Navigation

- **Proposals & Scope:** [CT Proposal](docs/proposal.md) · [MRI Archive Proposal](docs/proposal-mri-archive.md) · [Scope](docs/scope.md) · [Requirements](docs/requirements.md)
- **System Design:** [System Architecture](docs/architecture.md) · [Editorial Diagram Suite](docs/design/README.md) · [Current System Design Book (PDF)](docs/design/System_Design_2026-12-16.pdf) · [Editable CT draw.io](docs/design/CT-System-Architecture.drawio)
- **Data & Evaluation:** [CT Datasets](docs/ct-datasets.md) · [CT Data Plan](docs/data-plan.md) · [MRI Data Record](docs/data-plan-mri-archive.md) · [Evaluation Plan](docs/evaluation-plan.md)
- **Delivery & Defense:** [First-Month Plan](docs/first-month-plan.md) · [Backlog](docs/backlog.md) · [Local Demo Guide](docs/demo-guide.md) · [Defense Q&A (EN)](docs/supervisor-questions.md) · [Defense Q&A (AR)](docs/supervisor-questions-ar.md) · [ADRs](docs/decisions/README.md)

---

## What We Are Building

Brain tumor care relies on complementary 3D imaging: **multiparametric MRI** provides high soft-tissue contrast for diagnostic tumor subregions, while **3D head CT** supports rapid assessment and radiotherapy target planning (`GTV`). In both settings, segmentation masks and volume estimates are only useful when linked to the right patient encounter and explicitly reviewed by a human specialist.

Our platform connects the referring doctor and the radiology reviewer around one shared encounter while routing **Brain CT** and **Brain MRI** studies through dedicated, modality-aware validation and AI pipelines ([ADR 0005](docs/decisions/0005-dual-modality-ct-and-mri.md)):

```mermaid
flowchart TD
    A[Doctor opens patient encounter] --> N[Optional: consented consultation transcript & draft note]
    A --> B[Doctor requests Brain CT or Brain MRI]
    B --> C[Radiology imports study & selects series]
    C --> D{Modality-specific validation}
    D -->|CT: DICOM/NIfTI, HU scale, slice spacing| E1[1-channel 3D CT segmentation & GTV mL volume]
    D -->|MRI: 4 aligned sequences FLAIR/T1/T1c/T2| E2[4-channel 3D MRI segmentation & WT/TC/ET mL volumes]
    D -->|Invalid geometry or missing data| F[Reject safely with actionable error]
    F --> C
    E1 --> G[Radiology inspects 3-plane + 3D overlay in NiiVue]
    E2 --> G
    G --> H{Accept or reject exact output version}
    H -->|Accepted| I[Approve report citing exact segmentation version]
    H -->|Rejected| J[Approve manual report explicitly excluding AI mask]
    I --> K[Doctor reviews & acknowledges frozen report in encounter]
    J --> K
```

### Core Engineering Principles
- **AI suggests, humans decide:** Model completion never implies clinical approval. Mask acceptance and report approval are separate, append-only decisions.
- **Versioned provenance:** Re-running a model or revising a mask creates a new `SegmentationVersion` with SHA-256 hashes; an earlier approval can never silently carry over.
- **Modality-honest geometry:** Physical volume is computed from verified spatial headers (`voxel_count × |det(affine)| / 1000` mL), never assuming `1 mm³` isotropic voxels.
- **Non-blocking inference:** 3D GPU inference is dispatched via a PostgreSQL transactional outbox to Redis/Celery workers so web requests never block.

---

## Dual-Modality Imaging Pipelines (CT & MRI)

Rather than forcing every patient to have co-registered CT and MRI at inference time, each study runs through its own validated contract while sharing the same database ownership, NiiVue workspace, and review rules:

| Dimension | Brain CT Pipeline | Brain MRI Pipeline |
|---|---|---|
| **Clinical Setting** | Radiotherapy planning head CT & rapid structural review | Diagnostic & pre-operative multiparametric glioma review |
| **Required Input** | Single 3D head CT series (DICOM stack or HU-verified NIfTI) | Four aligned 3D NIfTI volumes (`FLAIR, T1w, T1ce, T2w`) |
| **Validation Contract** | Slice ordering, gap check, `HU = pixel × slope + intercept`, spacing | All 4 modalities present, matching shapes/affines, finite values |
| **Viewer Controls** | Axial / Coronal / Sagittal + 3D, **Brain (`L40 W80`) & Bone HU windows** | Axial / Coronal / Sagittal + 3D, **4-sequence switcher & opacity** |
| **Target Regions** | Defined Gross Tumor Volume (`GTV`) foreground in mL | Nested subregions: `WT {1,2,3}`, `TC {2,3}`, `ET {3}` in mL |
| **Model Baseline** | Single-channel 3D `SegResNet` / `nnU-Net` (PyTorch & MONAI) | Four-channel 3D `SegResNet` with explicit channel/label adapters |
| **Research Datasets** | **CFB-GBM** (TCIA, CC BY 4.0) & **RFUds v2** (Zenodo, CC BY 4.0) | **MSD Task01 BrainTumour** (484 labeled cases, CC BY-SA 4.0, MD5 verified) |
| **Independent Check** | **3D Slicer** (`RTSTRUCT` rasterization, HU & volume cross-check) | **3D Slicer** (`Segment Statistics` orientation & volume cross-check) |

---

## System Architecture & Data Ownership

```mermaid
flowchart LR
    UI[React + TypeScript + NiiVue] -->|Same-origin HTTPS| API[FastAPI modular backend]
    API -->|Transactions + Outbox| DB[(PostgreSQL)]
    API -->|Authorized file streams| Store[(Private artifact storage)]
    DB -->|Committed run IDs| Disp[Outbox dispatcher]
    Disp --> Q[Redis / Celery]
    Q --> W[PyTorch / MONAI GPU worker]
    W -->|Read scans & stage immutable masks| Store
    W -->|Atomic claim & result commit| DB
    API -.->|Optional consented stream| Scribe[Speech & structured note adapters]
```

Every clinical record follows a strict server-enforced ownership chain:

```text
Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion → ReviewEvent → RadiologyReport
```

- **De-identified research scans** (`ResearchAsset`) and **fictional clinical narratives** retain separate provenance linked only via an explicit `DemoAssociation` record.
- **Reference annotations** are strictly isolated for training, evaluation (`Dice`, `HD95`, volume error in mL), and clearly badged reference inspection—never passed as model inputs.

### Technology Stack

| Layer | Technologies | Responsibility |
|---|---|---|
| **Frontend** | React, TypeScript, Vite, Tailwind CSS | Role workspaces, worklists, encounter timeline, review & report forms |
| **Medical Viewer** | NiiVue (pinned local bundle) | In-browser multiplanar NIfTI rendering, CT windowing, 3D & mask overlays |
| **Backend API** | Python, FastAPI, Pydantic | Session/CSRF security, object authorization, study validation, workflow rules |
| **Persistence** | PostgreSQL, SQLAlchemy 2.x, Alembic | Authoritative relational state, immutable versions, transactional outbox |
| **Async Queue** | Celery, Redis (Linux runtime) | Durable background job delivery and idempotent GPU worker claims |
| **AI & Imaging** | PyTorch, MONAI, NiBabel, SimpleITK, NumPy, pydicom | DICOM/NIfTI geometry & HU validation, 3D segmentation, mL measurements |
| **Verification** | 3D Slicer, `unittest`, Playwright | Independent anatomical/volume checks, API state tests, headless WebGL smoke tests |

---

## Current Project Status

| Milestone Area | Current Evidence in Repository | Next Engineering Gate |
|---|---|---|
| **Workflow & Viewer Demo** | Runnable local FastAPI + SQLite + NiiVue slice (`demo/`), 5 unit tests & headless WebGL browser check | Port into authenticated React/TypeScript + PostgreSQL services |
| **MRI Pipeline** | 484 MSD cases checksum/geometry-verified; 4-sequence viewer & `WT/TC/ET` mL math tested (`BRATS_087`) | Run pinned 4-channel MONAI inference & record GPU runtime/VRAM |
| **CT Pipeline** | 13-page CT architecture, HU/DICOM intake contract & open dataset shortlist (`CFB-GBM`, `RFUds v2`) | Verify first paired CT–GTV case in 3D Slicer & train 1-channel baseline |
| **Consultation Scribe** | Proposed event sequence, schema & Egyptian-Arabic/English note-drafting scope documented | Optional post-core prototype using scripted fictional dialogues |

---

## Getting Started

### 1. Clone and Run Repository Checks

With Python 3.12+:

```sh
git clone https://github.com/AbdelrahmanSaeed5/brain-CT-workflow.git
cd brain-CT-workflow

# Validate all relative Markdown documentation links
python scripts/check_docs.py

# Install pinned demo & design-check dependencies
python -m pip install -r demo/requirements-lock.txt -r docs/design/requirements.txt

# Validate architecture design specification and run unit tests
python scripts/build_designs.py --check
python -m unittest discover -s tests -v
```

### 2. Run the Local Feasibility Demonstrator

The local demonstrator runs strictly on `127.0.0.1:8765` and exercises the full request → import → multiplanar NiiVue review → accept/reject → frozen report → doctor acknowledgment loop (currently loaded with a prepared reference case; see the [demo guide](docs/demo-guide.md)):

```sh
python scripts/setup_viewer.py
python scripts/prepare_demo.py --dataset /path/to/Task01_BrainTumour --output /path/to/BRATS_087
python scripts/start_demo.py --data /path/to/BRATS_087 --open-browser
```

> **Data policy:** Never commit medical scans, NIfTI/DICOM archives, segmentation masks, model weights, audio recordings, or credentials to Git. See [`data/README.md`](data/README.md).

---

## Repository Structure

```text
brain-CT-workflow/
├── ai/                   Model adapters, inference and evaluation boundary
├── backend/              FastAPI, PostgreSQL, authorization and workflow boundary
├── frontend/             React, TypeScript and NiiVue workspace boundary
├── demo/                 Runnable local FastAPI + SQLite + NiiVue workflow demonstrator
├── docs/
│   ├── decisions/        Architecture Decision Records (ADR 0001–0005)
│   ├── design/           13-page CT draw.io/PDF architecture & interactive HTML design atlas
│   ├── evidence/         Automated validation outputs and UI screenshots
│   ├── proposal/         Supervisor submission documents and milestone reports
│   └── ...               Scope, requirements, CT/MRI data plans, evaluation & defense Q&A
├── data/                 Local storage policy (all imaging datasets stay external)
├── scripts/              Link validator, design builder and local demo utilities
└── tests/                Analytical volume unit tests, workflow state tests & browser checks
```

---

## Team Responsibilities

| Role | Primary Focus | Shared Responsibility |
|---|---|---|
| **Imaging & Visualization** | CT/MRI input validation, HU & affine geometry, NiiVue viewer, mL measurements & 3D Slicer checks | Code review, end-to-end integration, verification gates & academic documentation |
| **AI & Evaluation** | Dataset filtering, patient-level splits, MONAI 3D training/inference & Dice/HD95/volume metrics | Code review, end-to-end integration, verification gates & academic documentation |
| **Backend & Data** | FastAPI services, PostgreSQL schema/migrations, RBAC/object permissions, outbox & Celery queue | Code review, end-to-end integration, verification gates & academic documentation |
| **Frontend & Workflow** | Doctor & radiology worklists, encounter workspace, report versioning UI & consultation prototype | Code review, end-to-end integration, verification gates & academic documentation |

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for branching, review, and verification rules. Third-party libraries, datasets, and pretrained checkpoints retain their own licenses and attribution terms; see [`docs/research-sources.md`](docs/research-sources.md).
