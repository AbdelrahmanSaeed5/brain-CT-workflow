# First-month CT work plan

Schedule relative to the team's start date. Record actual dates and names with the supervisor.

| Week | Outcome | Acceptance evidence |
|---|---|---|
| 1 | CT dataset and target selected | Verified CT–tumor pair, annotation definition, Slicer overlay and input manifest |
| 2 | CT imaging and workflow prototype | One eligible volume and reference displayed in three planes, geometry checked, encounter linked |
| 3 | Segmentation and result review | One genuine CT inference output, model provenance and measured execution, exact-version review |
| 4 | Evaluation and handoff | Patient-level split, baseline results as available, failure walkthrough and remaining gaps |

Imaging and architecture own CT ingest, geometry and viewer design. AI owns cohort filters,
training and evaluation. Backend owns API, authorization and result state. Frontend owns
the doctor/radiology workflow and optional consultation prototype. Begin with the acquired
pair and contract before investing in the complete training run.
