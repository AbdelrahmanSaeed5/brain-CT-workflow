# Database Entity-Relationship Diagram (PostgreSQL Target Schema)

Planned relational Entity-Relationship Diagram (ERD) for the dual-modality **Brain CT & Brain MRI Tumor Imaging Workflow**, expanding the high-level domain map ([View 13](diagrams/13-full-database-ownership.html)) into explicit entities, `#` primary keys, `→` foreign keys, SQL column types, uniqueness constraints, and relationship cardinalities across image synthesis, classification, segmentation, and consultation reporting.

> **Implementation boundary:** The runnable local feasibility demonstrator (`demo/app.py`) intentionally persists encounter state in a single SQLite `sessions(id, payload)` table ([View 03](diagrams/03-data-model.html)). The two paired ERD views below specify the normalized PostgreSQL target schema for the authenticated platform.

---

## 1. Core Clinical, Imaging & Reporting ERD ([View 23](diagrams/23-core-clinical-erd.html))

Traces the authoritative clinical spine from `patients` and `encounters` (the aggregate root) through modality-typed `imaging_requests` (`ct | mri`), validated `imaging_studies`, content-addressed `storage_artifacts`, asynchronous `ai_runs` (`synth | cls | seg`), immutable `segmentation_versions` (versioned AI outputs), append-only `review_events`, and frozen `radiology_reports`.

- **Interactive & Vector Files:** [Standalone HTML](diagrams/23-core-clinical-erd.html) · [2x PNG](diagrams/23-core-clinical-erd.png) · [Standalone SVG](diagrams/23-core-clinical-erd.svg)

![23 — Core clinical, imaging and reporting ERD](diagrams/23-core-clinical-erd.png)

---

## 2. Access, Consultation Scribe & Pharmacy ERD ([View 24](diagrams/24-extensions-and-governance-erd.html))

Connects encounter-scoped role-based access control (`users` ↔ `encounter_assignments`), referring-doctor report receipts (`report_acknowledgments`), the consented **Egyptian-Arabic Consultation Scribe** (`consultation_sessions` → `transcript_segments` → `encounter_note_revisions`), and the deferred post-report **Pharmacist** loop (`prescriptions` → `dispense_events`).

- **Interactive & Vector Files:** [Standalone HTML](diagrams/24-extensions-and-governance-erd.html) · [2x PNG](diagrams/24-extensions-and-governance-erd.png) · [Standalone SVG](diagrams/24-extensions-and-governance-erd.svg)

![24 — Access, consultation scribe and pharmacy ERD](diagrams/24-extensions-and-governance-erd.png)

---

## 3. Operational & Provenance Support Tables

To keep each visual ERD within a readable 9-entity grid without crossing lines, the five operational support tables from the [23-table domain map](diagrams/13-full-database-ownership.html) attach via single foreign keys as follows:

| Table | Primary Key | Foreign Keys & Cardinality | Key Columns & Purpose |
|---|---|---|---|
| `auth_sessions` | `id (uuid)` | `user_id → users.id` (`0..*` per user) | `token_hash (char(64) uq)`, `csrf_secret`, `expires_at`, `revoked_at` — server-side HttpOnly session store |
| `outbox_events` | `id (uuid)` | `ai_run_id → ai_runs.id` (`1..*` per run) | `dispatch_state (pending \| sent)`, `attempts (int)`, `next_retry_at` — ACID transactional outbox relay |
| `ai_run_attempts` | `id (uuid)` | `ai_run_id → ai_runs.id` (`0..*` per run) | `attempt_no (int)`, `claim_token (uuid)`, `worker_host`, `error_code` — `UNIQUE (ai_run_id, attempt_no)` |
| `model_versions` | `id (uuid)` | Referenced by `ai_runs` | `task_kind (synth \| cls \| seg)`, `modality (ct \| mri)`, `weights_sha256`, `held_out_metrics (jsonb)` — pinned model registry |
| `audit_events` & `research_assets` | `id (uuid)` | `encounter_id → encounters.id`; `study_id → imaging_studies.id` | Append-only security/clinical audit trail (`audit_events`) and de-identified public dataset provenance (`CFB-GBM`, `RFUds v2`, `MSD Task01`) |

---

## 4. Relational Integrity & Service-Enforced Invariants

1. **Composite uniqueness:**
   - `UNIQUE (encounter_id, user_id, permitted_role)` on `encounter_assignments`.
   - `UNIQUE (ai_run_id, attempt_no)` on `ai_run_attempts`.
   - `UNIQUE (study_id, revision_no)` on `radiology_reports`.
2. **Non-destructive clinical history (`ON DELETE RESTRICT`):**
   - Clinical encounters, imaging studies, published AI result versions, review events, and approved radiology reports never cascade-delete; corrections append new revisions (`version_no`, `revision_no`).
3. **Exact-version AI report rule:**
   - A `radiology_reports` row in `approved` state either sets `cited_review_id = NULL` (manual report excluding AI outputs and derived measurements) or points to a `review_events` row with `decision = 'accept'` whose parent `ai_runs.study_id` matches the **exact same `study_id`**.
4. **Pharmacist isolation:**
   - `prescriptions` requires a valid `report_ack_id` inside the same `encounter_id`; users granted `permitted_role = 'rx'` can query `prescriptions` and insert `dispense_events`, but have zero foreign-key or API grant to `imaging_studies` or `storage_artifacts`.
