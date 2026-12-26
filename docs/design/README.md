# System design

## Editorial architecture suite (CT & MRI)

Each diagram marks what the [local demo](../../demo/README.md) implements and what the [dual-modality design](../decisions/0005-dual-modality-ct-and-mri.md) proposes.

The [current system design book](System_Design_2026-12-16.pdf) collects the three overview diagrams, the CT activity and sequences for illustrative encounter `E-01`, and the detailed CT appendix.

- **[01 System architecture](editorial/01-system-architecture.html)** ([PNG](editorial/01-system-architecture.png) · [SVG](editorial/01-system-architecture.svg)) — Local FastAPI, SQLite, and NiiVue today. Authenticated workspaces, PostgreSQL, queued model inference, and the optional consultation scribe are planned.
- **[02 Imaging and review pipeline](editorial/02-imaging-pipeline.html)** ([PNG](editorial/02-imaging-pipeline.png) · [SVG](editorial/02-imaging-pipeline.svg)) — MRI reference-mask validation, measurement, review, and reporting today. CT intake and separate CT and MRI model pipelines are planned.
- **[03 Encounter data and provenance](editorial/03-data-model.html)** ([PNG](editorial/03-data-model.png) · [SVG](editorial/03-data-model.svg)) — A SQLite session payload today. Relational ownership, immutable segmentation versions, and version-specific report provenance are planned.
- **[04 Doctor–radiology activity](editorial/04-doctor-radiology-activity.html)** — Proposed CT workflow in two swimlane panels. It shows invalid-scan correction, inference retry or stop, and a manual report when the reviewer rejects a mask.
- **[05 CT analysis sequence](editorial/05-ct-analysis-sequence.html)** — From the validated study in `E-01` to a durable run, worker execution, success or failure, and status polling.
- **[06 Report approval sequence](editorial/06-report-approval-sequence.html)** — From exact-mask review in `E-01` to a frozen AI-supported or manual report and the doctor’s acknowledgment.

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
