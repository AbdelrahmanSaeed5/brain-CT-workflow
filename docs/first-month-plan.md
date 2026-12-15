# First-month delivery plan

Status update, 16 December: acquisition and a reference-imaging/workflow demo are
complete; genuine model inference and GPU measurement remain the next gate.
Use the [current milestone](milestone-2026-12-16.md) for evidence. The remaining
week-one work is not satisfied by showing the supplied reference mask.

Planning window: four working weeks, starting 15 December 2026. The exact university
presentation date is still to be confirmed. A working slice is a target, not an achieved
milestone. Preserve the one-month documentation/presentation commitment if a data or
hardware dependency forces a technical scope adjustment.

| Week | Documentation | Technical target | Gate |
|---|---|---|---|
| 1 | Scope, requirements, architecture, dataset terms and responsibilities. | Authorized prepared case, exact GPU/VRAM inventory, compatible inference environment. | A real mask runs and aligns, or a documented fallback is agreed. |
| 2 | Data dictionary, API contracts, wireframes and input manifest. | Synthetic encounter/request/study records plus first protected viewer integration. | Correct source and encounter association is visible. |
| 3 | Model/inference card and version/review rules. | Connect inference status, result artifacts, regional volumes and persisted review/report. | One connected imaging-to-report journey. |
| 4 | Evidence, limitations, slides and reproducible demo instructions. | Error/access scenarios, clean setup and rehearsal. | Normal journey plus invalid-upload and unauthorized-access checks. |

## Team ownership

1. AI owner: data access, environment, inference and later experiments.
2. Imaging owner: file/geometry validation, viewer and measurements.
3. Backend owner: database, authorization, queue, report versions and audit.
4. Frontend owner: worklists, encounter context, UI states and demonstration.

Assign actual team members before work starts. All four review integration and documentation.

## Scope cuts if blocked

Keep advanced editing, elaborate 3D, pharmacy and patient accounts deferred. Prioritize
one supported input protocol. If live inference cannot be completed, label any saved
model run as previously computed; reference-mask visualization remains a separate,
clearly labeled inspection tool, not a substitute prediction.
