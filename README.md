# Enawy Brain CT Tumor Segmentation

A graduation research project that segments brain tumors on CT and brings the predicted
contour, radiology review and approved report into the same clinical encounter.

**Current scope:** one supported 3D planning head CT volume per run, with a single
defined tumor target for the first experiment. Planning CT provides the research
context. Device control, dose computation and treatment delivery are outside scope.

**Current evidence:** the local demo exercises fictional encounters and image review
with historical MRI reference data. The CT dataset shortlist and architecture are ready
for review. A verified CT case, CT inference and authenticated application are pending.

| Start here | Contents |
|---|---|
| [Proposal](docs/proposal.md) | Confirmed CT scope, research question and team plan |
| [System architecture](docs/architecture.md) | Service boundaries, data ownership, interfaces and workflows |
| [Editable draw.io](docs/design/Enawy-CT-System-Architecture.drawio) | The full 13-page CT architecture |
| [Architecture PDF](docs/design/Enawy-CT-System-Architecture.pdf) | Presentation copy of the CT architecture |
| [CT dataset shortlist](docs/ct-datasets.md) | Open candidates, annotation provenance and pairing checks |
| [Requirements](docs/requirements.md) | Features and acceptance evidence |
| [Work plan](docs/first-month-plan.md) | Ownership, implementation order and integration gates |
| [Defense Q&A (EN)](docs/supervisor-questions.md) | Supervisor presentation talking points and CT Q&A |
| [Defense Q&A (AR)](docs/supervisor-questions-ar.md) | Arabic presentation summary and supervisor decisions |
| [Historical demo guide](docs/demo-guide.md) | Existing MRI reference-overlay software and commands |

The proposed stack uses React, TypeScript and NiiVue for the viewer, FastAPI and PostgreSQL
for records, Redis/Celery for background jobs, and a separate PyTorch/MONAI worker for CT
inference. The consultation assistant remains a separate, proposed feature for
evidence-linked draft notes inside the encounter.

## First CT milestone

1. Confirm the target contour definition and eligible planning CT protocol.
2. Verify one paired CT and reference mask from an accessible dataset.
3. Display it in three planes and compare alignment and volume independently.
4. Produce one real CT prediction, record checkpoint/preprocessing provenance, then freeze
   a patient-level evaluation split before controlled evaluation.

Data, weights, recordings, credentials and identifiable records belong outside Git.
The existing executable demo remains available under `demo/`.
