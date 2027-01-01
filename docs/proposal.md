# AI-assisted brain imaging and consultation reporting

[Standalone Word proposal](proposal/CT-MRI-project-proposal.docx) · [Standalone PDF proposal](proposal/CT-MRI-project-proposal.pdf)

We are building a brain imaging and consultation prototype for referring doctors and radiology reviewers. Radiology will review synthetic images, class predictions and tumor masks from CT or MRI studies. With the patient's consent, the consultation assistant will transcribe the visit and draft a report. The referring doctor checks the patient's history in that draft and uses the approved note and imaging findings in the assessment.

![Encounter context and the two reviewed reports](proposal/system-context.svg)

## Imaging research tasks

![Model inputs, outputs and review for synthesis, classification and segmentation](proposal/imaging-tasks.svg)

| Task | Proposed experiment and evidence |
| --- | --- |
| Image synthesis | Specify what images the model receives and what it should generate. Select a suitable reference and assess fidelity and anatomical artifacts on held-out patients. Keep generated images identifiable throughout review. |
| Image classification | Define the prediction unit, classes and source of reference labels before training. Report patient-level split membership, class counts, a confusion matrix and per-class recall on the reserved set. |
| Tumor segmentation | Compare the predicted mask with the verified reference on the source grid. Report Dice, HD95 and volume error for the selected cohort. The initial CT experiment is described below. |

Detailed activity diagrams follow each model output through review.

- [Image synthesis activity](design/diagrams/20-image-synthesis-activity.svg)
- [Image classification activity](design/diagrams/21-image-classification-activity.svg)
- [Image segmentation activity](design/diagrams/22-image-segmentation-activity.svg)

See the [use case diagram](design/diagrams/07-ct-use-cases.svg) for actor responsibilities.

The synthesis direction, classification labels and any dependency between the three models are open design decisions.

## Consultation report and diagnostic support

![Conversation capture, extraction and doctor approval](proposal/consultation-evidence.svg)

The assistant drafts the presenting complaint, symptom timeline, patient-reported history, medications, allergies and the doctor's stated assessment or plan. Each item links to the finalized transcript segment that supports it. The draft distinguishes a symptom the patient denied from one the doctor never asked about. The doctor can check the wording, clarify missing details and approve the report in the patient's encounter.

We will test the assistant on scripted fictional visits. A reviewer will compare each draft with a clinician-reviewed reference note and count missing history, unsupported statements, speaker mix-ups and changes in meaning such as a dropped negative. We will also record the corrections the doctor makes before approval.

## Initial segmentation experiment

How closely do the CT model’s predicted contours match the reference contours in the selected planning CT cohort? Start with a binary tumor mask. Ask the supervisor whether the cohort’s gross tumor volume (GTV) contours include postoperative cavities. Confirm contrast protocol, anatomy, pathology and
acquisition criteria before combining cases. Follow the [CT dataset shortlist](ct-datasets.md)
and [evaluation plan](evaluation-plan.md).

## Proposed workflow and implementation

1. The doctor opens an encounter and requests a brain CT.
2. Radiology imports a supported scan and selects the source series.
3. The API validates geometry, intensity scale and acquisition compatibility. A background
   worker generates a mask and records the exact source and model versions.
4. The reviewer inspects the aligned overlay and volume and records a decision against the
   exact result. The final report is approved separately.
5. The doctor views the approved revision in the original encounter.

The planned stack is React/TypeScript with NiiVue, FastAPI with PostgreSQL, private
artifact storage and a separate Linux inference worker. See the [system architecture](architecture.md).
The proposed live consultation module transcribes consented scripted dialogues first and
drafts notes with supporting transcript references. The CT model consumes only the CT volume.

## Feasibility and project evidence

The largest uncertainty is whether the team can assemble sufficiently consistent,
properly aligned CT–tumor reference pairs. CFB-GBM and RFUds answer different research
questions. Choose one primary cohort after checking a scan and its reference contour together in the viewer.
Measure GPU memory and runtime on the intended hardware before committing to a training
schedule. The existing local MRI demo illustrates the workflow only.

The four owners cover imaging/architecture, AI and evaluation, backend and data, and
frontend and workflow. The [work plan](first-month-plan.md) lists the first four weekly deliverables. The [previous MRI proposal](proposal-mri-archive.md) remains available for history.

## Proposal review figures

![First-month Gantt chart](proposal/first-month-gantt.svg)

![First-month milestones](proposal/milestones.svg)

![Who delivers each part](proposal/work-packages.svg)

![What counts as evidence](proposal/evaluation-evidence.svg)

![What could stop the project](proposal/risks.svg)

The four-week schedule covers the first CT experiment. Dates for synthesis, classification and consultation-model evaluation depend on reference data and supervisor agreement.

[Edit the planning figures and three model activities in draw.io](proposal/proposal-planning.drawio) · [Edit the system architecture](design/CT-System-Architecture.drawio) · [Browse the system diagrams](design/atlas.md)

### Basis for figure selection

The proposal uses a timeline and named handoffs to show how the team will deliver its first experiment. COMSATS asks for a Gantt chart, and a Kansas student proposal shows tasks alongside owners and dates. [COMSATS Lahore](https://lahore.comsats.edu.pk/cs/fyp/index.aspx) · [University of Kansas student example](https://people.eecs.ku.edu/~davidojo/capstone2021/Capstone%202021-2022/Team-13%20-%20Musa/1-Team%2013%20Project%20Proposal%20Report.pdf)

The evaluation and risk figures show what evidence the team needs and what it will do if an assumption fails. Cambridge emphasizes evaluation criteria, while Australian National University asks teams to plan milestones, work packages and risks. [Cambridge project proposals](https://www.cl.cam.ac.uk/teaching/projects/project-proposal.html) · [ANU capstone assessment](https://eng.anu.edu.au/engage/capstone-design-project/information-students/assessment-guide-capstone-project)
