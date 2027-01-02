# CT implementation backlog

Convert these into issues after repository ownership and team assignments are agreed.
No remote issues or invitations have been created by this document.

Current priority is A02 for the [CT dataset](ct-datasets.md), then A04 and A03.
The historical MRI reference demo supplies workflow evidence. CT acquisition, verified
pairing and genuine CT inference remain open. The [local NIfTI pair check](ct-datasets.md#check-one-local-nifti-pair)
provides the grid, hash and reference-volume evidence for A02 and A04.

| ID | Item | Owner role | Done when |
|---|---|---|---|
| A01 | Confirm scope and university milestone | All | Supervisor comments and actual date are recorded. |
| A02 | Obtain an eligible planning CT and tumor annotation | AI | Release, source, target definition and CT–mask hashes recorded. |
| A03 | Benchmark environment and one inference | AI | Actual run, peak memory, latency and provenance saved. |
| A04 | Verify CT geometry, intensity units and reference alignment | Imaging | Selected source series documented and overlays checked in three planes. |
| A05 | Agree ERD and API schemas | Backend + frontend | Ownership chain and sample contracts reviewed. |
| A06 | Implement patient/encounter/request | Backend | Persistence and cross-reference checks work. |
| A07 | Build worklist and encounter UI | Frontend | Real API state and visible encounter context. |
| A08 | Implement protected study ingestion | Imaging + backend | Supported input validates; invalid input fails safely. |
| A09 | Implement queued inference adapter | AI + backend | Worker result and safe retry link to one study. |
| A10 | Implement viewer and volumes | Imaging + frontend | Authorized artifacts align and units are correct. |
| A11 | Implement review and approved report | Backend + frontend | Acceptance/report states and versions are independent. |
| A12 | Verify access and error scenarios | All | Direct unauthorized and worker-failure checks pass. |
| A13 | Finish documentation and defense assets | All | Proposal, evidence, limitations and rehearsal complete. |

A02–A04 are the feasibility critical path. Do not spend the first weeks polishing
dashboards before resolving the imaging pipeline.
