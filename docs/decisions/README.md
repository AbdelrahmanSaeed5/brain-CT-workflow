# Architecture decision records

For each material decision, add a dated Markdown file containing context, decision,
alternatives considered, consequences and evidence. Retain superseded records.

The starting decisions were: one monorepo; doctor/radiologist core; prepared NIfTI first;
one FastAPI backend and separate worker; synthetic clinical records with preserved research-image
provenance; patient/pharmacy extensions deferred. [ADR 0004](0004-brain-ct-tumor-segmentation.md)
changes the primary imaging task from four-sequence MRI to 3D planning head CT tumor segmentation,
retaining the local MRI demo as historical workflow evidence.

Still open: actual team assignments, exact deadline, GPU compatibility, dependency versions, source-code license and final product name.

- [ADR 0002: MSD cohort and local demo](0002-msd-and-local-demo.md)
- [ADR 0003: Target design baseline and durable analysis dispatch](0003-design-baseline.md)
- [ADR 0004: Brain tumor segmentation on CT](0004-brain-ct-tumor-segmentation.md)
- [ADR 0005: Dual-modality brain CT and MRI workflow](0005-dual-modality-ct-and-mri.md)
