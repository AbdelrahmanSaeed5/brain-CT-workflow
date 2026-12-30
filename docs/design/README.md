# System design — Unified Editorial Diagram Suite

All fifteen system design views share one editorial visual system (`Instrument Serif`, `Geist`, `Geist Mono` on warm `#f5f5f5` paper, solid cards for built/concrete components, dashed cards for planned architecture, and coral focal boundaries for clinical safety invariants).

Every view is available as self-contained interactive **HTML** (inline accessible SVG), crisp `@2x` **PNG** for GitHub preview and slides, standalone **SVG**, and inside the compiled **[Unified System Design Book (PDF)](System_Design_2026-12-16.pdf)**.

---

## Part I · Foundation, Intake & Evaluation (Built vs. Planned)

- **[01 System architecture](editorial/01-system-architecture.html)** ([PNG](editorial/01-system-architecture.png) · [SVG](editorial/01-system-architecture.svg)) — Local FastAPI, SQLite, and NiiVue demonstrator today vs. the planned authenticated React/TypeScript, PostgreSQL, Redis/Celery, and PyTorch/MONAI platform.
- **[02 Imaging and radiologist review](editorial/02-imaging-pipeline.html)** ([PNG](editorial/02-imaging-pipeline.png) · [SVG](editorial/02-imaging-pipeline.svg)) — Working `BRATS_087` reference-mask workflow today vs. independent CT (`GTV`) and 4-sequence MRI (`WT / TC / ET`) inference tracks feeding shared version-specific review.
- **[03 Encounter data and provenance](editorial/03-data-model.html)** ([PNG](editorial/03-data-model.png) · [SVG](editorial/03-data-model.svg)) — Current single-row SQLite `sessions(id, payload)` table vs. the 7 core relational provenance entities.
- **[10 CT and MRI intake and preprocessing](editorial/10-ct-and-mri-intake.html)** ([PNG](editorial/10-ct-and-mri-intake.png) · [SVG](editorial/10-ct-and-mri-intake.svg)) — Single-channel CT Hounsfield Unit calibration (`L40 / W80` display window) and 4-sequence MRI geometry/channel checks converging on one SHA-256 admission gate.
- **[11 Dataset pairing, patient splits and evaluation](editorial/11-dataset-pairing-and-evaluation.html)** ([PNG](editorial/11-dataset-pairing-and-evaluation.png) · [SVG](editorial/11-dataset-pairing-and-evaluation.svg)) — Offline 3D Slicer pairing QA across `CFB-GBM`, `RFUds v2`, and `MSD Task01`, quarantine manifest, leakage-free patient splits, and `Dice / HD95 / mL` evaluation before worker model registration.

---

## Part II · Clinical Behavior, Sequences & Domain UML

- **[04 Doctor–radiology activity (`04A` & `04B`)](editorial/04-doctor-radiology-activity.html)** ([PNG](editorial/04-doctor-radiology-activity.png) · [SVG](editorial/04-doctor-radiology-activity.svg)) — Two swimlane panels tracing illustrative encounter `E-01` from imaging request, intake validation, and retry policy (`04A`) through exact-mask review, manual fallback, report freeze, and doctor acknowledgment (`04B`).
- **[05 Asynchronous analysis sequence](editorial/05-ct-analysis-sequence.html)** ([PNG](editorial/05-ct-analysis-sequence.png) · [SVG](editorial/05-ct-analysis-sequence.svg)) — Single-transaction `AIRun + OutboxEvent` commit, `202 Accepted`, dispatcher relay, atomic worker claim, and conditional mask publish.
- **[06 Report approval sequence](editorial/06-report-approval-sequence.html)** ([PNG](editorial/06-report-approval-sequence.png) · [SVG](editorial/06-report-approval-sequence.svg)) — Version-specific `ReviewEvent` recording, AI-supported vs. manual report approval, and referring-doctor acknowledgment receipt.
- **[07 Role capabilities and encounter scope](editorial/07-ct-use-cases.html)** ([PNG](editorial/07-ct-use-cases.png) · [SVG](editorial/07-ct-use-cases.svg)) — Authorized capabilities for the referring doctor, radiology reviewer, technical administrator, and deferred post-report pharmacist.
- **[08 Workflow state machines (`08A` & `08B`)](editorial/08-ct-state-machines.html)** ([PNG](editorial/08-ct-state-machines.png) · [SVG](editorial/08-ct-state-machines.svg)) — Durable `AIRun` lifecycle (`Dispatch pending → Queued → Running → Completed / Failed`) and separate `SegmentationVersion` review + `RadiologyReport` revision states.
- **[09 Domain class model](editorial/09-ct-domain-class-model.html)** ([PNG](editorial/09-ct-domain-class-model.png) · [SVG](editorial/09-ct-domain-class-model.svg)) — Core domain types, multiplicities, and operations from `Encounter` and `ImagingRequest` to `SegmentationVersion`, `ReviewEvent`, and `RadiologyReport`.

---

## Part III · Extensions, Full Database Schema & Operations

- **[12 Optional Egyptian-Arabic consultation scribe](editorial/12-consultation-scribe-workflow.html)** ([PNG](editorial/12-consultation-scribe-workflow.png) · [SVG](editorial/12-consultation-scribe-workflow.svg)) — Consented bilingual speech capture, timestamped utterance segments, evidence-linked English clinical field extraction, manual fallback, and mandatory doctor edit/approval.
- **[13 Complete relational schema and extensions (23 tables)](editorial/13-full-database-ownership.html)** ([PNG](editorial/13-full-database-ownership.png) · [SVG](editorial/13-full-database-ownership.svg)) — Full PostgreSQL schema grouped into 8 bounded ownership domains around `encounters`, including auth, outbox, optional scribe, and deferred pharmacy (`prescriptions`, `prescription_items`, `dispense_events`).
- **[14 Deployment zones and security boundaries](editorial/14-deployment-and-security.html)** ([PNG](editorial/14-deployment-and-security.png) · [SVG](editorial/14-deployment-and-security.svg)) — Client/Edge TLS ingress, FastAPI encounter-ACL policy host, and isolated private data & Linux GPU compute network.
- **[15 Outbox replay, atomic claims and recovery](editorial/15-failure-and-recovery.html)** ([PNG](editorial/15-failure-and-recovery.png) · [SVG](editorial/15-failure-and-recovery.svg)) — Four execution invariants paired with deterministic recovery from Redis outages, duplicate queue deliveries, worker crashes, and late reruns.

---

## Requirement Coverage Matrix

| Requirement | Editorial views |
| --- | --- |
| FR-01–04 · Encounter, request, import, CT/MRI validation | [04 Activity](editorial/04-doctor-radiology-activity.png), [07 Capabilities](editorial/07-ct-use-cases.png), [10 CT & MRI Intake](editorial/10-ct-and-mri-intake.png) |
| FR-05–06 · Queued 3D inference, overlays, physical mL volumes | [02 Imaging Pipeline](editorial/02-imaging-pipeline.png), [05 Analysis Sequence](editorial/05-ct-analysis-sequence.png), [08 Run States](editorial/08-ct-state-machines.png) |
| FR-07–09 · Exact-version review, frozen report, acknowledgment | [03 Core Provenance](editorial/03-data-model.png), [06 Report Sequence](editorial/06-report-approval-sequence.png), [09 Class Model](editorial/09-ct-domain-class-model.png) |
| FR-10 · Role, encounter-object access & deferred extensions | [07 Capabilities](editorial/07-ct-use-cases.png), [12 Arabic Scribe](editorial/12-consultation-scribe-workflow.png), [13 Full 23-Table Schema](editorial/13-full-database-ownership.png), [14 Security Zones](editorial/14-deployment-and-security.png) |
| NFR-01–03 · Reproducibility, provenance & crash recovery | [01 Architecture](editorial/01-system-architecture.png), [14 Deployment](editorial/14-deployment-and-security.png), [15 Failure & Recovery](editorial/15-failure-and-recovery.png) |
| NFR-04 · 3D Slicer reference pairing & patient-split evaluation | [11 Dataset Pairing & Evaluation](editorial/11-dataset-pairing-and-evaluation.png) and [`evaluation-plan.md`](../evaluation-plan.md) |

---

## Visual Preview Gallery

![01 System architecture](editorial/01-system-architecture.png)

![02 Imaging and radiologist review](editorial/02-imaging-pipeline.png)

![03 Encounter data and provenance](editorial/03-data-model.png)

![04 Doctor–radiology activity](editorial/04-doctor-radiology-activity.png)

![05 Asynchronous analysis sequence](editorial/05-ct-analysis-sequence.png)

![06 Report approval sequence](editorial/06-report-approval-sequence.png)

![07 Role capabilities and encounter scope](editorial/07-ct-use-cases.png)

![08 Workflow state machines](editorial/08-ct-state-machines.png)

![09 Domain class model](editorial/09-ct-domain-class-model.png)

![10 CT and MRI intake and preprocessing](editorial/10-ct-and-mri-intake.png)

![11 Dataset pairing, patient splits and evaluation](editorial/11-dataset-pairing-and-evaluation.png)

![12 Optional Egyptian-Arabic consultation scribe](editorial/12-consultation-scribe-workflow.png)

![13 Complete relational schema and extensions](editorial/13-full-database-ownership.png)

![14 Deployment zones and security boundaries](editorial/14-deployment-and-security.png)

![15 Outbox replay, atomic claims and recovery](editorial/15-failure-and-recovery.png)

---

## Editable & Historical Sources

- **Compiled Vector Books:** [Unified System Design Book (`System_Design_2026-12-16.pdf`)](System_Design_2026-12-16.pdf) · [Technical Architecture Copy (`CT-System-Architecture.pdf`)](CT-System-Architecture.pdf)
- **Editable Source:** [CT-System-Architecture.drawio](CT-System-Architecture.drawio)
- **Historical MRI Archive (pre-pivot):** [Legacy HTML Atlas](index.html) · [Archived MRI PDF](MRI_System_Design_2026-12-16.pdf) · [Mermaid Archive](atlas.md) · [ERD Notes](database-erd.md) · [Implementation Notes](implementation-notes.md) · [Traceability](traceability.md)
