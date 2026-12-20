> Historical MRI architecture atlas. See the [current CT draw.io design](Enawy-CT-System-Architecture.drawio).

# Design atlas

Proposed design, not a claim of implemented production features.

## 1. System context

One clinic-to-radiology case, supported by a defined research imaging task.

![System context](diagrams/01-context.svg)

Core: doctor + radiology. Research MRI and fictional patient context have separate origins. Patient accounts, pharmacy and DICOM archives remain deferred.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    doctor["Referring doctor<br/>Assigned encounters<br/>MRI requests<br/>Approved report review"]
    system["Brain MRI Workflow<br/>Encounter and study ownership<br/>Validated imaging and AI runs<br/>Exact-version review and reports"]
    radiology["Radiology reviewer<br/>Assigned requests<br/>Study import and output review<br/>Report approval"]
    dataset["Research imaging<br/>MSD Task01 BrainTumour<br/>De-identified MRI and masks<br/>Source case IDs retained"]
    admin["Administrator<br/>Users and technical settings<br/>Operational audit<br/>No implicit clinical access"]
    doctor -->|"request / approved result"| system
    radiology -->|"import / review"| system
    dataset -->|"authorized research import"| system
    admin -->|"technical operations"| system
```

</details>

## 2. Container architecture

A modular backend and separate worker; no unnecessary microservices.

![Container architecture](diagrams/02-containers.svg)

Planned Linux/WSL2 or Linux-container worker, subject to GPU compatibility tests. Database, queue and storage are private. The current demo is localhost-only.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    browser["Web application<br/>React / TypeScript / NiiVue<br/>Worklists and case workspace<br/>No direct storage credentials"]
    api["FastAPI application<br/>Sessions + object authorization<br/>Import and workflow services<br/>Reports + audit + artifact access"]
    db["PostgreSQL<br/>Ownership and review state<br/>Runs + transactional outbox<br/>Authoritative records"]
    dispatch["Outbox dispatcher<br/>Reads committed work<br/>Enqueues run IDs; delivery may repeat"]
    redis["Redis / Celery<br/>Task delivery, not the record<br/>No MRI bytes or patient history"]
    worker["MONAI worker<br/>Claim run + read MRI<br/>Infer, measure, publish"]
    storage["Private artifact storage<br/>Validated MRI and outputs<br/>Immutable keys + SHA-256<br/>Temporary outputs isolated"]
    browser -->|"same-origin HTTPS"| api
    api -->|"SQL transaction"| db
    api -->|"authorize before file delivery"| storage
    dispatch -->|"claim committed outbox"| db
    dispatch -->|"enqueue run ID"| redis
    redis -->|"consume"| worker
    worker -->|"MRI read / result publication"| storage
    worker --> db
```

</details>

## 3. Clinical workflow swimlane

Separate the clinical handoff from the technical job status.

![Clinical workflow swimlane](diagrams/03-workflow.svg)

A reviewer can reject a segmentation and approve a manual report that explicitly excludes it. An approved report stays linked to the original encounter.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    encounter["Open encounter<br/>Fictional record in demonstrations"]
    request["Request MRI<br/>Request belongs to this encounter"]
    import["Import study<br/>Supported sequences + source identity"]
    analyze["Validate and analyze<br/>Reject invalid input; track AI run"]
    review["Review exact output<br/>Inspect all planes and volumes<br/>Accept or reject this version"]
    report["Approve report<br/>Accepted result or explicit exclusion"]
    save["Freeze report version<br/>Preserve review, source and author"]
    doctor_read["Read approved report<br/>Record doctor acknowledgment"]
    encounter --> request
    request --> import
    import --> analyze
    analyze -->|"completed output"| review
    review --> report
    report --> save
    save --> doctor_read
```

</details>

## 4. Imaging and inference pipeline

The MSD data contract is explicit at every boundary.

![Imaging and inference pipeline](diagrams/04-imaging.svg)

Current demo: reference mask -> measurements / viewer. Planned inference: MRI only. Never pass reference masks to the model or confuse their encoding with predictions.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    input["Original MSD MRI<br/>4D channel order:<br/>FLAIR, T1w, T1ce, T2w"]
    validate["Validate inputs<br/>4 sequences; 3D geometry<br/>Affine, units and finite values"]
    adapter["Model input adapter<br/>Bundle role order:<br/>T1ce, T1w, T2w, FLAIR<br/>MSD channel indices [2,1,3,0]"]
    infer["Pinned inference<br/>Model + config + adapter IDs<br/>Measured sliding-window setup"]
    output["Output adapter<br/>Map regions by meaning<br/>Restore reference geometry<br/>Check nested-region policy"]
    measure["Physical measurements<br/>WT={1,2,3}; TC={2,3}<br/>ET={3}; units verified<br/>Voxel count x affine determinant"]
    publish["Publish artifacts<br/>Immutable mask + measurements<br/>Study ID, run ID and hashes<br/>Only then mark completed"]
    viewer["Human review<br/>NiiVue: 3 planes and overlays<br/>Prediction / reference labels<br/>No automatic diagnosis"]
    reference["Reference annotations: separate path<br/>Training / evaluation / explicitly labeled reference viewing"]
    evaluate["Controlled evaluation (planned)<br/>Frozen subject splits; Dice, HD95 and volume error; record checkpoint overlap"]
    input --> validate
    validate --> adapter
    adapter --> infer
    infer --> output
    output --> measure
    measure --> publish
    publish --> viewer
    reference -.->|"never a model input"| evaluate
```

</details>

## 5. Entity model: clinical ownership

Core relationships. IDs are UUIDs; arrows label parent-to-child cardinality.

![Entity model: clinical ownership](diagrams/05-clinical-data.svg)

Derive patient identity through request -> encounter -> patient. Never accept independent patient IDs on an analysis/report write. A study has at most one simulated source association.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    patient["Patient<br/>id PK<br/>is_synthetic<br/>display_id<br/>created_at"]
    encounter["Encounter<br/>id PK; patient_id FK<br/>assigned_doctor_id FK<br/>opened_at<br/>clinical_context (synthetic in demo)"]
    request["ImagingRequest<br/>id PK; encounter_id FK<br/>requesting_user_id FK<br/>assigned_radiology_scope<br/>status + requested_at"]
    research["ResearchAsset<br/>id PK<br/>dataset + release + subject_id<br/>original manifest + hashes<br/>terms + citation"]
    association["DemoAssociation<br/>id PK; study_id FK UNIQUE<br/>research_asset_id FK<br/>association_kind=simulated<br/>no authentic EHR match implied"]
    study["ImagingStudy<br/>id PK; request_id FK<br/>manifest + geometry + units<br/>validation_status<br/>immutable imported artifacts"]
    patient -->|"1 : many"| encounter
    encounter -->|"1 : many"| request
    request -->|"1 : many"| study
    research -->|"1 : many"| association
    study -->|"1 : 0..1"| association
```

</details>

## 6. Entity model: analysis and review

Store output provenance and the exact review decision used by a report.

![Entity model: analysis and review](diagrams/06-result-data.svg)

Report approval checks study equality, accepted exact version and cited review event in one transaction. Rejection can produce a manual report with result_version_id=NULL.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    study["ImagingStudy<br/>id PK; request_id FK<br/>See clinical ownership diagram<br/>Validated input manifest<br/>Immutable imported MRI"]
    run["AIRun<br/>id PK; study_id FK<br/>model / config / adapter hashes<br/>state + claim_token<br/>idempotency_key + attempt history"]
    version["SegmentationVersion<br/>id PK; study_id FK<br/>run_id FK (nullable for correction)<br/>parent_version_id FK (nullable)<br/>mask_artifact_id FK + source_kind"]
    artifact["Artifact<br/>id PK; study_id FK<br/>kind + immutable storage_key<br/>SHA-256 + bytes + format<br/>geometry + units where applicable"]
    report["RadiologyReport<br/>id PK; study_id FK<br/>result_version_id FK (nullable)<br/>review_event_id FK (nullable)<br/>revision + approved_by + amends_id"]
    review["ReviewEvent<br/>id PK; version_id FK<br/>reviewer_user_id FK<br/>accepted / rejected + rationale<br/>UTC time; append-only event"]
    study -->|"1 : many"| run
    run -->|"1 : 0..1"| version
    version -->|"1 : many"| review
    review -->|"1 : many"| report
    study -->|"1 : many"| artifact
```

</details>

## 7. Asynchronous analysis sequence

Proposed transaction + outbox design. Repeated delivery must be safe.

![Asynchronous analysis sequence](diagrams/07-sequence.svg)

A publisher crash must not lose a committed job. Duplicate delivery is handled by atomic run claims; a stale worker cannot publish using an expired claim token.

<details><summary>Editable Mermaid source</summary>

```mermaid
sequenceDiagram
    autonumber
    participant a0 as Browser
    participant a1 as FastAPI
    participant a2 as PostgreSQL
    participant a3 as Dispatcher
    participant a4 as Redis
    participant a5 as Worker
    participant a6 as Artifact store
    a0->>a1: POST study AI run + idempotency key
    a1->>a2: Transaction: run + pending outbox
    a2->>a1: Commit before dispatch
    a1->>a0: 202 Accepted + run ID
    a3->>a2: Claim pending outbox
    a3->>a4: Publish run ID, record delivery
    a4->>a5: Task delivery may repeat
    a5->>a2: Atomic claim + attempt / lease
    a5->>a6: Read validated MRI, write staged outputs
    a5->>a6: Publish immutable files after validation
    a5->>a2: Commit completed state + artifact rows
    a0->>a1: GET run status
    a1->>a2: Read authoritative state
    a1->>a0: State + authorized artifact references
```

</details>

## 8. State transitions and review invariants

Analysis, segmentation review and reporting have separate lifecycles.

![State transitions and review invariants](diagrams/08-states.svg)

A rerun creates a new AIRun and output version. Previous approvals remain attached to the older artifact/report; they never migrate to a new result automatically.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    pending["Dispatch pending<br/>Committed run + outbox"]
    queued["Queued<br/>Await worker claim"]
    running["Running<br/>Attempt + claim token"]
    completed["Completed<br/>Artifacts safely published"]
    failed["Failed<br/>Reason + retry policy"]
    reviewpending["Review pending<br/>Exact version + checksum"]
    decision["Accept or reject<br/>Append a review event"]
    draft["Draft report<br/>Use accepted exact result<br/>or exclude it explicitly"]
    approved["Approved report<br/>Freeze text, author, source<br/>and cited review event"]
    ack["Doctor acknowledgment<br/>Separate read/review record"]
    pending --> queued
    queued --> running
    running -->|"success"| completed
    running --> failed
    failed -->|"new attempt"| pending
    reviewpending --> decision
    decision --> draft
    draft --> approved
    approved --> ack
```

</details>

## 9. Access, deployment and recovery

Proposed controls to implement and verify, not claims about the current demo.

![Access, deployment and recovery](diagrams/09-access.svg)

Current demo role labels are not security. The target API must authorize every record and file access, including guessed URLs. No clinical certification is claimed.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    boundary["Trust boundaries<br/>Browser -&gt; session / CSRF checks<br/>API -&gt; object ownership checks<br/>Files -&gt; authorized study context"]
    deploy["Minimal deployment<br/>Same-origin HTTPS edge<br/>API + PostgreSQL + private files<br/>Linux queue / GPU worker"]
    recover["Failure recovery<br/>Outbox replay + idempotent claim<br/>Staged files never shown as final<br/>Consistent DB/file restore rehearsal"]
```

</details>

## 10. Doctor workspace wireframe

Lead with the encounter and professional handoff, not an isolated prediction.

![Doctor workspace wireframe](diagrams/10-doctor-wireframe.svg)

Proposed screen. Fictional patient identity and research source remain visibly distinct. No patient portal, prescription engine or pharmacy workflow is included in the assessed core.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    context["Encounter context<br/>Fictional narrative and reason for request<br/>Assigned referring doctor<br/>One patient / encounter ownership chain"]
    requestaction["Request brain MRI<br/>Supported protocol explanation<br/>Create request under this encounter"]
    requests["Imaging requests<br/>REQ-001 | Requested -&gt; Imported -&gt; Analysis -&gt; Report<br/>Study source: MSD / BRATS_087<br/>Analysis state and review state shown separately<br/>Open assigned study or approved report"]
    report["Latest approved report<br/>Report revision and reviewer<br/>AI result used: yes / no<br/>Exact source version and time<br/>[Open report] [Mark reviewed]"]
```

</details>

## 11. Radiology review wireframe

Make image context, output provenance and review decisions visible together.

![Radiology review wireframe](diagrams/11-radiology-wireframe.svg)

Concept only: the existing demo already renders real images, but this authenticated multi-user screen and genuine AI prediction mode remain planned.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    summary["Run provenance<br/>Run ID / model / adapter<br/>Output version + checksum<br/>Inference runtime and status<br/>Prediction != reference"]
    review["Review exact version<br/>WT / TC / ET volume in mL<br/>Inspect all planes<br/>[Accept] [Reject] + rationale<br/>Draft report separately"]
    viewercontrols["Viewer controls<br/>T1ce | T1 | T2 | FLAIR     Overlay opacity     Planes / 3D"]
```

</details>

## 12. Report approval wireframe

A reviewed image result and an approved report are two different decisions.

![Report approval wireframe](diagrams/12-report-wireframe.svg)

Approval is a server transaction. A rejected/unreviewed result cannot be included as accepted AI evidence. Manual reporting remains available when AI output is excluded.

<details><summary>Editable Mermaid source</summary>

```mermaid
flowchart LR
    association["Case and provenance<br/>Patient -&gt; encounter -&gt; request -&gt; study | exact result version and review event IDs"]
    draft["Reviewer-authored report<br/>Findings and limitations entered by reviewer<br/>AI used: yes / no<br/>Include only a specifically accepted result<br/>Approved report becomes immutable<br/>[Save draft] [Approve report]"]
    policy["Pre-approval checks<br/>Same study / authorized reviewer<br/>Accepted exact version if used<br/>Expected report revision matches"]
    manual["Rejected result path<br/>Exclude segmentation and volumes<br/>Approve a manual report<br/>Preserve rejection in the audit trail"]
```

</details>
