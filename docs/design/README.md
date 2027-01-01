# System design — Unified Editorial Diagram Suite

All twenty-four system design views share one editorial visual system (`Instrument Serif`, `Geist`, `Geist Mono` on warm `#f5f5f5` paper, solid cards for built/concrete components, dashed cards for planned architecture, and coral focal boundaries for clinical safety invariants).

Every view is available as self-contained interactive **HTML** (inline accessible SVG), crisp `@2x` **PNG** for GitHub preview and slides, standalone **SVG**, and inside the compiled **[Unified System Design Book (PDF)](System_Design_2026-12-16.pdf)**.

---

## Part I · Foundation, Intake & Evaluation (Built vs. Planned)

- **[01 System architecture](diagrams/01-system-architecture.html)** ([PNG](diagrams/01-system-architecture.png) · [SVG](diagrams/01-system-architecture.svg)) — Local FastAPI, SQLite, and NiiVue demonstrator today vs. the planned authenticated React/TypeScript, PostgreSQL, Redis/Celery, and PyTorch/MONAI platform.
- **[02 Imaging and radiologist review](diagrams/02-imaging-pipeline.html)** ([PNG](diagrams/02-imaging-pipeline.png) · [SVG](diagrams/02-imaging-pipeline.svg)) — Working `BRATS_087` reference-mask workflow today vs. independent CT (`GTV`) and 4-sequence MRI (`WT / TC / ET`) inference tracks feeding shared version-specific review.
- **[03 Encounter data and provenance](diagrams/03-data-model.html)** ([PNG](diagrams/03-data-model.png) · [SVG](diagrams/03-data-model.svg)) — Current single-row SQLite `sessions(id, payload)` table vs. the 7 core relational provenance entities.
- **[10 CT and MRI intake and preprocessing](diagrams/10-ct-and-mri-intake.html)** ([PNG](diagrams/10-ct-and-mri-intake.png) · [SVG](diagrams/10-ct-and-mri-intake.svg)) — Single-channel CT Hounsfield Unit calibration (`L40 / W80` display window) and 4-sequence MRI geometry/channel checks converging on one SHA-256 admission gate.
- **[11 Dataset pairing, patient splits and evaluation](diagrams/11-dataset-pairing-and-evaluation.html)** ([PNG](diagrams/11-dataset-pairing-and-evaluation.png) · [SVG](diagrams/11-dataset-pairing-and-evaluation.svg)) — Offline 3D Slicer pairing QA across `CFB-GBM`, `RFUds v2`, and `MSD Task01`, quarantine manifest, leakage-free patient splits, and `Dice / HD95 / mL` evaluation before worker model registration.

---

## Part II · Clinical Behavior, Sequences & Domain UML

- **[04 Doctor–radiology activity (`04A` & `04B`)](diagrams/04-doctor-radiology-activity.html)** ([PNG](diagrams/04-doctor-radiology-activity.png) · [SVG](diagrams/04-doctor-radiology-activity.svg)) — Two swimlane panels tracing illustrative encounter `E-01` from imaging request, intake validation, and retry policy (`04A`) through exact-mask review, manual fallback, report freeze, and doctor acknowledgment (`04B`).
- **[05 Asynchronous analysis sequence](diagrams/05-ct-analysis-sequence.html)** ([PNG](diagrams/05-ct-analysis-sequence.png) · [SVG](diagrams/05-ct-analysis-sequence.svg)) — Single-transaction `AIRun + OutboxEvent` commit, `202 Accepted`, dispatcher relay, atomic worker claim, and conditional mask publish.
- **[06 Report approval sequence](diagrams/06-report-approval-sequence.html)** ([PNG](diagrams/06-report-approval-sequence.png) · [SVG](diagrams/06-report-approval-sequence.svg)) — Version-specific `ReviewEvent` recording, AI-supported vs. manual report approval, and referring-doctor acknowledgment receipt.
- **[07 Role capabilities and encounter scope](diagrams/07-ct-use-cases.html)** ([PNG](diagrams/07-ct-use-cases.png) · [SVG](diagrams/07-ct-use-cases.svg)) — Authorized capabilities for the referring doctor, radiology reviewer, technical administrator, and deferred post-report pharmacist.
- **[08 Workflow state machines (`08A` & `08B`)](diagrams/08-ct-state-machines.html)** ([PNG](diagrams/08-ct-state-machines.png) · [SVG](diagrams/08-ct-state-machines.svg)) — Durable `AIRun` lifecycle (`Dispatch pending → Queued → Running → Completed / Failed`) and separate `SegmentationVersion` review + `RadiologyReport` revision states.
- **[09 Domain class model](diagrams/09-ct-domain-class-model.html)** ([PNG](diagrams/09-ct-domain-class-model.png) · [SVG](diagrams/09-ct-domain-class-model.svg)) — Core domain types, multiplicities, and operations from `Encounter` and `ImagingRequest` to `SegmentationVersion`, `ReviewEvent`, and `RadiologyReport`.

---

## Part III · Extensions, Full Database Schema & Operations

- **[12 Optional Egyptian-Arabic consultation scribe](diagrams/12-consultation-scribe-workflow.html)** ([PNG](diagrams/12-consultation-scribe-workflow.png) · [SVG](diagrams/12-consultation-scribe-workflow.svg)) — Consented bilingual speech capture, timestamped utterance segments, evidence-linked English clinical field extraction, manual fallback, and mandatory doctor edit/approval.
- **[13 Complete relational schema and extensions (23 tables)](diagrams/13-full-database-ownership.html)** ([PNG](diagrams/13-full-database-ownership.png) · [SVG](diagrams/13-full-database-ownership.svg)) — Full PostgreSQL schema grouped into 8 bounded ownership domains around `encounters`, including auth, outbox, optional scribe, and deferred pharmacy (`prescriptions`, `prescription_items`, `dispense_events`).
- **[23 Core clinical, imaging and reporting ERD](diagrams/23-core-clinical-erd.html)** ([PNG](diagrams/23-core-clinical-erd.png) · [SVG](diagrams/23-core-clinical-erd.svg)) — Detailed entity-relationship diagram with `#` PKs, `→` FKs, SQL column types, and cardinalities across `patients`, `encounters`, `imaging_requests`, `imaging_studies`, `storage_artifacts`, `ai_runs` (`synth | cls | seg`), `segmentation_versions`, `review_events`, and `radiology_reports`.
- **[24 Access, consultation scribe and pharmacy ERD](diagrams/24-extensions-and-governance-erd.html)** ([PNG](diagrams/24-extensions-and-governance-erd.png) · [SVG](diagrams/24-extensions-and-governance-erd.svg)) — Companion entity-relationship diagram covering `users`, `encounter_assignments`, `report_acknowledgments`, `consultation_sessions`, `transcript_segments`, `encounter_note_revisions`, `prescriptions`, and `dispense_events` (see [`database-erd.md`](database-erd.md)).
- **[14 Deployment zones and security boundaries](diagrams/14-deployment-and-security.html)** ([PNG](diagrams/14-deployment-and-security.png) · [SVG](diagrams/14-deployment-and-security.svg)) — Client/Edge TLS ingress, FastAPI encounter-ACL policy host, and isolated private data & Linux GPU compute network.
- **[15 Outbox replay, atomic claims and recovery](diagrams/15-failure-and-recovery.html)** ([PNG](diagrams/15-failure-and-recovery.png) · [SVG](diagrams/15-failure-and-recovery.svg)) — Four execution invariants paired with deterministic recovery from Redis outages, duplicate queue deliveries, worker crashes, and late reruns.

---

## Additional activity diagrams

- [Image synthesis activity](diagrams/20-image-synthesis-activity.svg)
- [Image classification activity](diagrams/21-image-classification-activity.svg)
- [Image segmentation activity](diagrams/22-image-segmentation-activity.svg)

- [Study admission activity](diagrams/16-study-admission-activity.svg)
- [Worker publication activity](diagrams/17-worker-publication-activity.svg)
- [Report release activity](diagrams/18-report-release-activity.svg)
- [Consultation note activity](diagrams/19-consultation-note-activity.svg)

## Requirement Coverage Matrix

| Requirement | Editorial views |
| --- | --- |
| FR-01–04 · Encounter, request, import, CT/MRI validation | [04 Activity](diagrams/04-doctor-radiology-activity.png), [07 Capabilities](diagrams/07-ct-use-cases.png), [10 CT & MRI Intake](diagrams/10-ct-and-mri-intake.png) |
| FR-05–06 · Queued 3D inference, overlays, physical mL volumes | [02 Imaging Pipeline](diagrams/02-imaging-pipeline.png), [05 Analysis Sequence](diagrams/05-ct-analysis-sequence.png), [08 Run States](diagrams/08-ct-state-machines.png) |
| FR-07–09 · Exact-version review, frozen report, acknowledgment | [03 Core Provenance](diagrams/03-data-model.png), [06 Report Sequence](diagrams/06-report-approval-sequence.png), [09 Class Model](diagrams/09-ct-domain-class-model.png) |
| FR-10 · Role, encounter-object access & deferred extensions | [07 Capabilities](diagrams/07-ct-use-cases.png), [12 Arabic Scribe](diagrams/12-consultation-scribe-workflow.png), [13 Full 23-Table Schema](diagrams/13-full-database-ownership.png), [14 Security Zones](diagrams/14-deployment-and-security.png) |
| NFR-01–03 · Reproducibility, provenance & crash recovery | [01 Architecture](diagrams/01-system-architecture.png), [14 Deployment](diagrams/14-deployment-and-security.png), [15 Failure & Recovery](diagrams/15-failure-and-recovery.png) |
| NFR-04 · 3D Slicer reference pairing & patient-split evaluation | [11 Dataset Pairing & Evaluation](diagrams/11-dataset-pairing-and-evaluation.png) and [`evaluation-plan.md`](../evaluation-plan.md) |

---

## Visual Preview Gallery

![01 System architecture](diagrams/01-system-architecture.png)

![02 Imaging and radiologist review](diagrams/02-imaging-pipeline.png)

![03 Encounter data and provenance](diagrams/03-data-model.png)

![04 Doctor–radiology activity](diagrams/04-doctor-radiology-activity.png)

![05 Asynchronous analysis sequence](diagrams/05-ct-analysis-sequence.png)

![06 Report approval sequence](diagrams/06-report-approval-sequence.png)

![07 Role capabilities and encounter scope](diagrams/07-ct-use-cases.png)

![08 Workflow state machines](diagrams/08-ct-state-machines.png)

![09 Domain class model](diagrams/09-ct-domain-class-model.png)

![10 CT and MRI intake and preprocessing](diagrams/10-ct-and-mri-intake.png)

![11 Dataset pairing, patient splits and evaluation](diagrams/11-dataset-pairing-and-evaluation.png)

![12 Optional Egyptian-Arabic consultation scribe](diagrams/12-consultation-scribe-workflow.png)

![13 Complete relational schema and extensions](diagrams/13-full-database-ownership.png)

![14 Deployment zones and security boundaries](diagrams/14-deployment-and-security.png)

![15 Outbox replay, atomic claims and recovery](diagrams/15-failure-and-recovery.png)

![23 Core clinical, imaging and reporting ERD](diagrams/23-core-clinical-erd.png)

![24 Access, consultation scribe and pharmacy ERD](diagrams/24-extensions-and-governance-erd.png)

---

## Editable & Historical Sources

- **Database ERD Specification:** [Full PostgreSQL Entity-Relationship Specification (`database-erd.md`)](database-erd.md)
- **Compiled Vector Books:** [Unified System Design Book (`System_Design_2026-12-16.pdf`)](System_Design_2026-12-16.pdf) · [Technical Architecture Copy (`CT-System-Architecture.pdf`)](CT-System-Architecture.pdf)
- **Editable Source:** [CT-System-Architecture.drawio](CT-System-Architecture.drawio)
- **Editorial atlas:** [Browse all diagrams](index.html) · [Markdown gallery](atlas.md)
