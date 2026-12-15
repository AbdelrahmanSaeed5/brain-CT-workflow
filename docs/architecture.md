# Architecture and object ownership

```mermaid
flowchart TD
  UI[React application and NiiVue] --> API[FastAPI and authorization]
  API --> DB[(PostgreSQL)]
  API --> Files[Protected image and result storage]
  API --> Queue[Redis and Celery]
  Queue --> Worker[PyTorch / MONAI worker]
  Worker --> Files
  Worker --> DB
```

PostgreSQL is authoritative for ownership and run/report state. The queue delivers
work; it is not the clinical record. Inference must not block the web request.

## Ownership chain

Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion.
RadiologyReport references ImagingStudy and the exact accepted mask when AI is used.
ResearchAsset preserves source dataset/subject identity; DemoAssociation identifies
the artificial connection to the fictional clinical encounter.

The server derives patient identity through these relationships, rather than accepting
independent patient IDs for arbitrary cross-references. Originals and published result
versions stay immutable. Corrections and reruns create new versions.

## Initial API boundaries

- POST /encounters
- POST /imaging-requests
- POST /imaging-requests/{id}/studies
- POST /studies/{id}/ai-runs
- GET /ai-runs/{id}
- POST /reports/{id}/approve

Schemas and state transitions must be agreed before frontend/backend implementation.
Use a same-origin browser/API arrangement where practical. Proposed authentication is
opaque server-side sessions, cookie controls and CSRF protection; it is not implemented.
Do not accept protected records until access controls have been verified.
