# Brain MRI Workflow

Enawy graduation project. Repository owner: [AbdelrahmanSaeed5](https://github.com/AbdelrahmanSaeed5).

Working repository name. The final product name is deliberately undecided.

A graduation research prototype for adult glioma MRI segmentation and a connected
doctor–radiologist review workflow.

**Current status: documentation and repository foundation. No application, inference
service, trained model, authentication or clinical validation is implemented yet.**

## First-month goal

Demonstrate one explicitly fictional clinical case linked to an authorized research
MRI: request → study validation → genuine inference → aligned overlay and regional
volumes → reviewer decision → approved report → doctor review.

The first demonstration may use a documented pretrained model. That is an integration
proof, not an independent model evaluation. Reference masks must never be presented
as predictions. See [demo acceptance](docs/demo-acceptance.md).

## Start here

1. Read the [scope](docs/scope.md) and [formal proposal](docs/proposal.md).
2. Agree the [requirements](docs/requirements.md) and [data plan](docs/data-plan.md).
3. Assign the first [backlog items](docs/backlog.md).
4. Follow the [four-week plan](docs/first-month-plan.md).
5. Record architecture changes in [decisions](docs/decisions/README.md).

## Proposed stack

| Area | Selected direction |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind; NiiVue viewer |
| Backend | FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL |
| Background jobs | Celery and Redis on a supported Linux runtime |
| AI | PyTorch, MONAI, SegResNet baseline |
| Imaging | Prepared NIfTI, NiBabel, NumPy; SimpleITK where required |
| Deployment | Local development first; Docker Compose after the feasibility spike |

Package versions will be pinned after the first compatibility test. These are planned
components, not installed services. A second web backend is unnecessary.

## Repository layout

```text
frontend/        frontend implementation boundary
backend/         API and persistence boundary
ai/              inference and later training/evaluation boundary
docs/            requirements, architecture, data, evaluation and milestones
docs/proposal/   supervisor-facing Word proposal
data/            policy only; research scans stay outside Git
scripts/         documentation validation
.github/         contribution and issue/PR templates
```

There are no application startup commands yet. Each implementation boundary contains
its first milestone. When code is added, its pull request must provide working setup
commands and verification evidence.

## Team agreement

Use one monorepo, small reviewed changes and weekly integrated demonstrations.
Keep documentation beside the code it describes. Start with the doctor and radiology
roles. Patient accounts, pharmacy, advanced editing and DICOM archive integration are
extensions. See [CONTRIBUTING](CONTRIBUTING.md).

Do not commit scans, patient records, credentials, model weights or dataset downloads.
See [data policy](data/README.md) and [research sources](docs/research-sources.md).
The team has not selected a source-code license yet.
