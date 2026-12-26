# System design

## Editorial architecture suite (CT & MRI)

Each diagram marks what the [local demo](../../demo/README.md) implements and what the [dual-modality design](../decisions/0005-dual-modality-ct-and-mri.md) proposes.

The [current system design book](System_Design_2026-12-16.pdf) collects the overview diagrams, the CT workflow views for illustrative encounter `E-01`, and the technical appendix.

- **[01 System architecture](editorial/01-system-architecture.html)** ([PNG](editorial/01-system-architecture.png) · [SVG](editorial/01-system-architecture.svg)) — Local FastAPI, SQLite, and NiiVue today. Authenticated workspaces, PostgreSQL, queued model inference, and the optional consultation scribe are planned.
- **[02 Imaging and review pipeline](editorial/02-imaging-pipeline.html)** ([PNG](editorial/02-imaging-pipeline.png) · [SVG](editorial/02-imaging-pipeline.svg)) — MRI reference-mask validation, measurement, review, and reporting today. CT intake and separate CT and MRI model pipelines are planned.
- **[03 Encounter data and provenance](editorial/03-data-model.html)** ([PNG](editorial/03-data-model.png) · [SVG](editorial/03-data-model.svg)) — A SQLite session payload today. Relational ownership, immutable segmentation versions, and version-specific report provenance are planned.
- **[04 Doctor–radiology activity](editorial/04-doctor-radiology-activity.html)** — Proposed CT workflow in two swimlane panels. It shows invalid-scan correction, inference retry or stop, and a manual report when the reviewer rejects a mask.
- **[05 CT analysis sequence](editorial/05-ct-analysis-sequence.html)** — From the validated study in `E-01` to a durable run, worker execution, success or failure, and status polling.
- **[06 Report approval sequence](editorial/06-report-approval-sequence.html)** — From exact-mask review in `E-01` to a frozen AI-supported or manual report and the doctor’s acknowledgment.
- **[07 CT workflow use cases](editorial/07-ct-use-cases.html)** — Referring doctor and radiology reviewer actions inside the CT application boundary.
- **[08 CT workflow state machines](editorial/08-ct-state-machines.html)** — Durable analysis and retry, exact-mask review, report approval, and the separate acknowledgment record.
- **[09 CT domain class model](editorial/09-ct-domain-class-model.html)** — Proposed object responsibilities and relationships from encounter and request to mask review and reporting.

### Design coverage

The current views cover the [CT requirements](../requirements.md). Implementation evidence and open work are tracked in the [demo guide](../demo-guide.md) and [CT backlog](../backlog.md).

| Requirement | Design views |
| --- | --- |
| FR-01–04 · Encounter, request, import, validation | 04 activity, 07 use cases, technical CT intake |
| FR-05–06 · Queued inference, overlays, volumes | 02 imaging pipeline, 05 analysis sequence, 08 run states |
| FR-07–09 · Exact-version review, report, acknowledgment | 03 provenance, 06 report sequence, 08 review/report states, 09 class model |
| FR-10 · Role and object access | 07 use cases, technical deployment and authorization views |
| NFR-01 · Reproducibility | 01 architecture, local demo guide, technical deployment |
| NFR-02–03 · Provenance and recovery | 03 provenance, 05 analysis sequence, 08 run states, technical recovery |
| NFR-04 · CT reference pairing and evaluation | Technical CT tumor-mask validation and the [CT evaluation plan](../evaluation-plan.md) |

## Detailed CT Sequence & Intake Specifications

Use the **[editable CT draw.io architecture](CT-System-Architecture.drawio)**
and its **[13-page PDF](CT-System-Architecture.pdf)** for sequence-level CT intake, recovery and authorization views.
The [technical narrative](../architecture.md) explains CT intake, tumor-reference
pairing, inference, review, reporting, and the optional consultation module.

## Historical design atlas

The [previous HTML atlas](index.html), [archived MRI PDF](MRI_System_Design_2026-12-16.pdf),
[Mermaid views](atlas.md), [ERD](database-erd.md), [implementation notes](implementation-notes.md)
and [traceability table](traceability.md) predate the CT pivot. They preserve the MRI
prototype design and are useful for background on shared workflow concepts.
