> Historical MRI requirements. Use the [current CT requirements](../requirements.md).

# Requirement-to-design traceability

This table maps proposed design views to verification checks. It does not mark planned
capabilities as implemented. Current executable evidence remains in the milestone report.

| Requirement | Design views | Implementation acceptance evidence |
|---|---|---|
| FR-01 Encounter | 01, 03, 05, 10 | Correct synthetic marker, doctor assignment and persisted patient link |
| FR-02 Request | 03, 05, 10 | Request belongs to the authorized encounter; unrelated user cannot create it |
| FR-03 Study import | 03, 04, 05 | Validated modality/source manifest on the selected request |
| FR-04 Input validation | 04, 07 | Missing sequence, corrupt format, unknown units and incompatible geometry fail safely |
| FR-05 Asynchronous inference | 02, 07, 08 | Durable run ID, genuine output and measured runtime; duplicate delivery creates no duplicate result |
| FR-06 Viewer/volumes | 04, 11 | Three-plane alignment, distinct prediction/reference modes and analytical volume checks |
| FR-07 Exact-version review | 06, 08, 11 | A new result cannot inherit acceptance; decision records cite exact version IDs |
| FR-08 Independent report approval | 03, 06, 08, 12 | Rejected result can be excluded; stale revision and cross-study inclusion are blocked |
| FR-09 Doctor review | 03, 10, 12 | Same encounter displays the approved report; acknowledgment cites its revision |
| FR-10 Permissions | 02, 09 | Direct API and file-URL tests enforce role plus case assignment |
| NFR-01 Reproducibility | 02, 04, 09 | Fresh environment setup, pinned model/adapter and repeatable supported-case walkthrough |
| NFR-02 Provenance | 04, 05, 06 | Source/config/artifact hashes and immutable review/report references |
| NFR-03 Recovery | 02, 07, 08, 09 | Dispatcher crash, worker loss, stale lease and partial publication tests preserve records |

## Design review checklist

- Actor responsibilities agree with the intended clinic/radiology scenario.
- Diagram arrows are labeled; database and queue responsibilities are distinct.
- MSD roles and labels agree with the actual acquired metadata.
- Raw reference labels cannot enter a prediction input manifest.
- The run, review, report and doctor acknowledgment states are separate.
- Every report/result/artifact association resolves to one authorized study.
- Permission controls and failure recovery remain explicitly pending implementation.
- The wireframes do not imply existing clinical validation or a trained student model.
