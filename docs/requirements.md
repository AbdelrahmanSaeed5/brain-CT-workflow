# Requirements baseline

Status: proposed; review with the supervisor before expanding scope.

| ID | Requirement | Evidence |
|---|---|---|
| FR-01 | Create a synthetic patient and encounter. | Persist/retrieve the same encounter. |
| FR-02 | Create an MRI request under that encounter. | Radiology worklist resolves the correct case. |
| FR-03 | Import a supported study into a selected request. | Modality manifest and source IDs are stored. |
| FR-04 | Validate before inference. | Missing/corrupt/incompatible input is rejected. |
| FR-05 | Run inference asynchronously. | Run ID, progress and safe errors are visible. |
| FR-06 | Show aligned overlays and regional volumes. | Three-plane checks and known-volume calculation. |
| FR-07 | Review an exact segmentation version. | New output cannot inherit previous acceptance. |
| FR-08 | Approve a report independently of mask acceptance. | A manual report can explicitly exclude a rejected mask. |
| FR-09 | Show approved report to the doctor. | Correct encounter and provenance remain visible. |
| FR-10 | Enforce role/object permissions. | Direct unauthorized API/file requests fail. |
| NFR-01 | Reproduce setup and demonstration. | Fresh setup follows documented instructions. |
| NFR-02 | Preserve source and result provenance. | Dataset/model/configuration/hash records exist. |
| NFR-03 | Handle failure/retry without duplicate clinical records. | Controlled worker-failure scenario. |

Model-quality and runtime thresholds are not yet established. Record measured baseline
results before proposing numeric acceptance targets.
