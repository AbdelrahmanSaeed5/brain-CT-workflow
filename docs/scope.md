# Agreed starting scope

## Product and users

The primary users are a referring doctor and a radiology reviewer in a simulated
specialist-clinic/radiology-service setting. Authorized staff maintain patient records.
A patient-facing account is not needed for the first demonstration.

The AI task is adult glioma MRI segmentation under one explicit four-sequence input
contract. It is not general brain-disease screening or autonomous treatment selection.

## Core

- Synthetic patient record and encounter.
- Encounter-linked MRI request and research-study import.
- Validated T1, T1c, T2 and FLAIR volumes in the supported prepared space.
- Genuine inference, aligned mask display and WT/TC/ET measurements.
- Review decisions linked to immutable result versions.
- Approved report, doctor view and case timeline.
- Server-side role/object permissions before accepting protected user records.

## Extensions

Patient portal, pharmacy dispensing, thyroid analysis, full browser mask editing,
automatic progression interpretation, raw clinical DICOM ingestion and multi-hospital
deployment are outside the first-month commitment.

## Research status

No dataset access, inference execution or GPU benchmark has been completed in this
repository yet. The first proof must resolve these before broader feature development.
