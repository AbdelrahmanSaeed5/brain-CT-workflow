# Proposed persistent model and workflow states

This is the target application design. The small executable demonstrator stores
one JSON encounter aggregate per SQLite row and does not implement this schema yet.

```mermaid
erDiagram
    PATIENT ||--o{ ENCOUNTER : has
    ENCOUNTER ||--o{ IMAGING_REQUEST : requests
    IMAGING_REQUEST ||--o{ IMAGING_STUDY : receives
    IMAGING_STUDY ||--o{ AI_RUN : analyzes
    AI_RUN ||--o{ SEGMENTATION_VERSION : produces
    SEGMENTATION_VERSION ||--o{ REVIEW : receives
    IMAGING_STUDY ||--o{ RADIOLOGY_REPORT : describes
    SEGMENTATION_VERSION o|--o{ RADIOLOGY_REPORT : optionally_used
    RESEARCH_ASSET ||--o{ DEMO_ASSOCIATION : supplies
    IMAGING_STUDY ||--o| DEMO_ASSOCIATION : marks_simulation
    USER ||--o{ REVIEW : records
    USER ||--o{ AUDIT_EVENT : acts
```

Core keys: immutable UUIDs, foreign keys and UTC timestamps. ResearchAsset stores
dataset/release/source subject and artifact hashes. ImagingStudy owns a validated
modality manifest; AIRun stores model/configuration hashes, status and safe errors.
SegmentationVersion owns immutable mask/measurements. Review binds a user decision
to that exact version. Report records whether a specific reviewed mask was used.
An edited or rerun mask creates a new version and needs a new review; approved reports
are immutable and corrected through an explicit amendment.

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Imported : validated study
    Imported --> Queued : model run requested
    Queued --> Running
    Running --> Failed
    Failed --> Queued : controlled retry
    Running --> Completed : immutable output saved
    Completed --> Reviewed : exact version accepted or rejected
    Reviewed --> ReportApproved : manual or accepted-output report
    ReportApproved --> DoctorReviewed
```

Each write checks ownership and current version inside a transaction. A queue retry
cannot create a second encounter. Rejection never forces inclusion of AI output.
The production workflow is separate from the demo reference-review state machine.
