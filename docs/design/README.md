# System design

## Dual-Modality Editorial Architecture Suite (CT & MRI)

- **[01 System Architecture](editorial/01-system-architecture.html)** ([PNG](editorial/01-system-architecture.png) · [SVG](editorial/01-system-architecture.svg)) — Unified clinical workspace, FastAPI core, PostgreSQL outbox, Redis/Celery queue, MONAI 3D GPU worker, artifact store, 3D Slicer QA and optional consultation scribe.
- **[02 Dual-Modality Imaging & Review Pipeline](editorial/02-imaging-pipeline.html)** ([PNG](editorial/02-imaging-pipeline.png) · [SVG](editorial/02-imaging-pipeline.svg)) — Modality-specific CT (`HU` / `L40 W80`) and 4-sequence MRI (`FLAIR, T1, T1c, T2`) validation gate, physical mL measurement and radiologist decision flow.
- **[03 Encounter & Version Provenance Data Model](editorial/03-data-model.html)** ([PNG](editorial/03-data-model.png) · [SVG](editorial/03-data-model.svg)) — Relational ownership and immutable `SegmentationVersion` lineage across CT and MRI.

## Detailed CT Sequence & Intake Specifications

Use the **[editable CT draw.io architecture](CT-System-Architecture.drawio)**
and its **[13-page PDF](CT-System-Architecture.pdf)** for sequence-level CT intake, recovery and authorization views.
The [technical narrative](../architecture.md) explains CT intake, tumor-reference
pairing, inference, review, reporting, and the optional consultation module.

## Historical design atlas

The [previous HTML atlas](index.html), [previous PDF](System_Design_2026-12-16.pdf),
[Mermaid views](atlas.md), [ERD](database-erd.md), [implementation notes](implementation-notes.md)
and [traceability table](traceability.md) predate the CT pivot. They preserve the MRI
prototype design and are useful for background on shared workflow concepts.
