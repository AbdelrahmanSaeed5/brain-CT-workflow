> Historical design before the CT pivot. See the [CT entity model](../architecture.md).

# Proposed database ERD

Conceptual design, not a deployed schema or migration. The two curated entity views
in the design book are easier to present; this expanded source is for implementation
review. Not every user/audit edge is drawn. UUIDs and UTC timestamps are planned.

```mermaid
erDiagram
    USER ||--o{ ENCOUNTER : assigned_doctor
    PATIENT ||--o{ ENCOUNTER : has
    ENCOUNTER ||--o{ IMAGING_REQUEST : requests
    IMAGING_REQUEST ||--o{ REQUEST_ASSIGNMENT : grants
    USER ||--o{ REQUEST_ASSIGNMENT : radiology_scope
    IMAGING_REQUEST ||--o{ IMAGING_STUDY : receives
    RESEARCH_ASSET ||--o{ DEMO_ASSOCIATION : source
    IMAGING_STUDY ||--o| DEMO_ASSOCIATION : simulated_source
    IMAGING_STUDY ||--o{ ARTIFACT : owns
    IMAGING_STUDY ||--o{ AI_RUN : analyzes
    AI_RUN ||--o{ OUTBOX_EVENT : dispatches
    AI_RUN ||--o{ RUN_ATTEMPT : attempts
    AI_RUN o|--o| SEGMENTATION_VERSION : initially_publishes
    SEGMENTATION_VERSION o|--o{ SEGMENTATION_VERSION : derived_version
    ARTIFACT ||--o| SEGMENTATION_VERSION : immutable_mask
    SEGMENTATION_VERSION ||--o{ REVIEW_EVENT : receives
    USER ||--o{ REVIEW_EVENT : authors
    IMAGING_STUDY ||--o{ RADIOLOGY_REPORT : reports
    SEGMENTATION_VERSION o|--o{ RADIOLOGY_REPORT : optionally_used
    REVIEW_EVENT o|--o{ RADIOLOGY_REPORT : optionally_cited
    RADIOLOGY_REPORT o|--o{ RADIOLOGY_REPORT : amendment_of
    RADIOLOGY_REPORT ||--o{ REPORT_ACKNOWLEDGMENT : acknowledged
    USER ||--o{ REPORT_ACKNOWLEDGMENT : doctor_review

    PATIENT {
        uuid id PK
        string display_id
        boolean is_synthetic
    }
    USER {
        uuid id PK
        string account_status
        string granted_roles
    }
    ENCOUNTER {
        uuid id PK
        uuid patient_id FK
        uuid assigned_doctor_id FK
        string clinical_context
        int revision
    }
    IMAGING_REQUEST {
        uuid id PK
        uuid encounter_id FK
        uuid requesting_user_id FK
        string status
    }
    REQUEST_ASSIGNMENT {
        uuid request_id FK
        uuid user_id FK
        string permitted_role
    }
    IMAGING_STUDY {
        uuid id PK
        uuid request_id FK
        string validation_status
        json modality_manifest
    }
    RESEARCH_ASSET {
        uuid id PK
        string dataset_release
        string source_subject_id
        json source_manifest
        string terms_reference
    }
    DEMO_ASSOCIATION {
        uuid id PK
        uuid study_id FK,UK
        uuid research_asset_id FK
        string association_kind
    }
    ARTIFACT {
        uuid id PK
        uuid study_id FK
        string storage_key UK
        string kind
        string sha256
        bigint byte_count
    }
    AI_RUN {
        uuid id PK
        uuid study_id FK
        string model_config_adapter_hashes
        string state
        string idempotency_key
        uuid claim_token
    }
    OUTBOX_EVENT {
        uuid id PK
        uuid run_id FK
        string dispatch_state
        int delivery_attempts
    }
    RUN_ATTEMPT {
        uuid id PK
        uuid run_id FK
        int attempt_number
        uuid claim_token
        string safe_error_code
    }
    SEGMENTATION_VERSION {
        uuid id PK
        uuid study_id FK
        uuid run_id FK,UK "Nullable for external correction"
        uuid parent_version_id FK "Nullable for initial result"
        uuid mask_artifact_id FK,UK
        string source_kind
    }
    REVIEW_EVENT {
        uuid id PK
        uuid version_id FK
        uuid reviewer_user_id FK
        string decision
        string rationale
    }
    RADIOLOGY_REPORT {
        uuid id PK
        uuid study_id FK
        uuid result_version_id FK "Nullable if result excluded"
        uuid review_event_id FK "Nullable if result excluded"
        uuid approved_by FK "Nullable while draft"
        uuid amends_id FK "Nullable for initial report"
        int revision
        string state
    }
    REPORT_ACKNOWLEDGMENT {
        uuid id PK
        uuid report_id FK
        uuid doctor_user_id FK
        int report_revision
    }
```

Enforce composite uniqueness for request/user assignment, run attempt number within
a run, and actor/study/idempotency key. A report includes both a result and its cited
review, or explicitly excludes the result. Check study equality through all cited
records during approval. These multi-record invariants require service transactions;
foreign keys alone do not establish them. Authentication session storage and a general
audit-event schema are additional technical records, omitted from this core ERD.

Use role-grant rows or a constrained role representation during actual schema design;
the conceptual `granted_roles` field is not a free-text authorization implementation.
All authorized reviewers also need the request assignment relationship.
