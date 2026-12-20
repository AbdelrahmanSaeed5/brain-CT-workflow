# Requirements baseline

Status: proposed; review with the supervisor before expanding scope.

| ID | Requirement | Evidence |
|---|---|---|
| FR-01 | Create a synthetic patient and encounter. | Persist/retrieve the same encounter. |
| FR-02 | Create a brain CT request under that encounter. | Radiology worklist resolves the correct case. |
| FR-03 | Import a supported brain CT study and select one volume. | CT series ID, acquisition protocol and source manifest are stored. |
| FR-04 | Validate the CT input before inference. | Missing slices, corrupt data, incompatible geometry or unresolved intensity units are rejected where required by the model. |
| FR-05 | Run inference asynchronously. | Run ID, progress and safe errors are visible. |
| FR-06 | Show an aligned brain tumor overlay and physical volume with CT window and level. | Three-plane checks, clear source annotation versus prediction, and known-volume calculation. |
| FR-07 | Review an exact segmentation version. | New output cannot inherit previous acceptance. |
| FR-08 | Approve a report independently of mask acceptance. | A manual report can explicitly exclude a rejected mask. |
| FR-09 | Show approved report to the doctor. | Correct encounter and provenance remain visible. |
| FR-10 | Enforce role/object permissions. | Direct unauthorized API/file requests fail. |
| NFR-01 | Reproduce setup and demonstration. | Fresh setup follows documented instructions. |
| NFR-02 | Preserve source and result provenance. | Dataset/model/configuration/hash records exist. |
| NFR-03 | Handle failure/retry without duplicate clinical records. | Controlled worker-failure scenario. |
| NFR-04 | Preserve traceable CT reference pairs for evaluation. | Documented source contour, CT series match and patient-level split. |

Model-quality and runtime thresholds are not yet established. Record measured baseline
results before proposing numeric acceptance targets.
