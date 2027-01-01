# Database Entity-Relationship Diagram (PostgreSQL Target Schema)

Complete 3-sheet relational Entity-Relationship Diagram (ERD) for the dual-modality **Brain CT & Brain MRI Tumor Imaging & AI Consultation Workflow**, expanding the [26-table domain map (View 13)](diagrams/13-full-database-ownership.html) into explicit entities, `#` primary keys, `→` foreign keys, SQL column types, uniqueness constraints, and relationship cardinalities across:

1. **Brain CT & Brain MRI Intake** (`ct_and_mri_series` storing CT Hounsfield `hu_slope_intercept`, 4-sequence MRI tags, and `voxel_spacing_mm`).
2. **All Three AI Imaging Tasks** (`synthetic_images` for Image Synthesis, `segmentation_versions` for CT `GTV` & MRI `WT/TC/ET` 3D masks and mL volumes, and `classification_results` for predicted tumor classes & scores), all gated by `ai_review_events`.
3. **The AI Doctor–Patient Conversation Listener** (`consultation_sessions` consented audio capture → `transcript_segments` bilingual Egyptian-Arabic/English utterances → `extracted_clinical_facts` preserving negation & source utterance links → doctor-approved `consultation_reports`).

> **Implementation boundary:** The runnable local feasibility demonstrator (`demo/app.py`) persists encounter state in a single SQLite `sessions(id, payload)` table ([View 03](diagrams/03-data-model.html)). The three paired ERD sheets below specify the normalized PostgreSQL target schema.

---

## Sheet 1 · Clinical Encounter, CT/MRI Series & Reporting ERD ([View 23](diagrams/23-core-clinical-erd.html))

Traces the clinical spine from `patients` and `encounters` (the aggregate root) through modality-typed `imaging_requests` (`ct | mri`, `requested_ai_tasks: synth | cls | seg`), validated `imaging_studies`, `ct_and_mri_series` (explicit CT Hounsfield `hu_slope_intercept` + millimeter spacing), content-addressed `storage_artifacts`, `research_provenance` (`CFB-GBM`, `RFUds v2`, `MSD Task01`), frozen `radiology_reports`, and `report_acknowledgments`.

- **Interactive & Vector Files:** [Standalone HTML](diagrams/23-core-clinical-erd.html) · [2x PNG](diagrams/23-core-clinical-erd.png) · [Standalone SVG](diagrams/23-core-clinical-erd.svg)

![23 — Clinical encounter, CT/MRI series and reporting ERD](diagrams/23-core-clinical-erd.png)

---

## Sheet 2 · Image Synthesis, Classification & CT/MRI Segmentation ERD ([View 24](diagrams/24-ai-imaging-tasks-erd.html))

Models the three AI imaging pipelines side-by-side: validated `ct_and_mri_series` and pinned `model_versions` feed queued `ai_runs` (`synth | cls | seg`), producing dedicated rows in **`synthetic_images`** (permanently badged `is_synthetic_badge = true`), **`segmentation_versions`** (`gtv_or_subregion_ml` physical volumes), or **`classification_results`** (`predicted_class` & `confidence_score`). Every output must receive an explicit `accept | reject` row in **`ai_review_events`** before being linked via `report_result_citations`.

- **Interactive & Vector Files:** [Standalone HTML](diagrams/24-ai-imaging-tasks-erd.html) · [2x PNG](diagrams/24-ai-imaging-tasks-erd.png) · [Standalone SVG](diagrams/24-ai-imaging-tasks-erd.svg)

![24 — Image synthesis, classification and segmentation ERD](diagrams/24-ai-imaging-tasks-erd.png)

---

## Sheet 3 · AI Conversation Listener, Consultation Report & Pharmacy ERD ([View 25](diagrams/25-consultation-and-access-erd.html))

Models the **AI hearing the doctor–patient conversation** alongside encounter RBAC and deferred pharmacy:
- **AI Conversation Listener:** `consultation_sessions` records explicit `patient_consent` and bilingual (`ar-EG + en`) audio capture → `transcript_segments` stores timestamped speaker utterances (`doc | pat | unk`) → **`extracted_clinical_facts`** links every AI-extracted symptom, history item, medication, allergy, or plan directly to `source_segment_id` while preserving `assertion_polarity` (`pos | neg | unc`) → **`consultation_reports`** freezes the doctor-edited and approved consultation report inside the same `encounters` record as the radiology findings.
- **Access & Deferred Pharmacy:** `users` ↔ `encounter_assignments` (`doc | rad | rx`), and `prescriptions` → `dispense_events` after report acknowledgment.

- **Interactive & Vector Files:** [Standalone HTML](diagrams/25-consultation-and-access-erd.html) · [2x PNG](diagrams/25-consultation-and-access-erd.png) · [Standalone SVG](diagrams/25-consultation-and-access-erd.svg)

![25 — AI conversation listener, consultation report and pharmacy ERD](diagrams/25-consultation-and-access-erd.png)

---

## Operational Reliability Tables & Relational Invariants

| Operational Table | Primary Key | Foreign Keys | Key Columns & Purpose |
|---|---|---|---|
| `auth_sessions` | `id (uuid)` | `user_id → users.id` | `token_hash (char(64) uq)`, `csrf_secret`, `expires_at`, `revoked_at` — HttpOnly session store |
| `outbox_events` | `id (uuid)` | `ai_run_id → ai_runs.id` | `dispatch_state (pending \| sent)`, `attempts (int)` — single-transaction outbox relay to Redis/Celery |
| `ai_run_attempts` | `id (uuid)` | `ai_run_id → ai_runs.id` | `attempt_no (int)`, `claim_token (uuid)`, `error_code` — `UNIQUE (ai_run_id, attempt_no)` |
| `audit_events` | `id (uuid)` | `encounter_id → encounters.id` | `actor_user_id`, `action_kind`, `target_table`, `occurred_at` — immutable security & clinical audit log |

1. **Synthetic image safety:** `synthetic_images` enforces `CHECK (is_synthetic_badge = true)` so generated volumes can never be mistaken for acquired clinical CT or MRI series during review or downstream tasks.
2. **Conversation evidence & negation:** Every row in `extracted_clinical_facts` requires a non-null `source_segment_id` FK into `transcript_segments` and an explicit `assertion_polarity` (`pos | neg | unc`), preventing hallucinated or unattributed history and preventing unapproved drafts (`approval_state = 'draft'`) from entering official diagnostic records.
3. **Exact-version radiology sign-off:** `report_result_citations` only accepts `ai_review_events` with `decision = 'accept'` belonging to the exact same `study_id`; rejected masks, rejected synthetic images, and rejected class predictions are excluded from approved findings.
