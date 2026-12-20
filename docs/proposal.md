# AI-Assisted Brain Tumor Segmentation on CT

The Enawy graduation project will build a research prototype that segments a defined
intracranial tumor target in a supported 3D head CT series. The proposed initial setting
is radiotherapy planning CT, with a reviewer inspecting the contour and a referring
doctor receiving the approved report in the original encounter.

## Problem and contribution

The project links the source scan, model result, review and approved report so the
clinical team can trace exactly which output was considered. The assessed contribution
combines a CT-specific imaging pipeline, a controlled model evaluation and a working
human review workflow. The scope covers a research software prototype. Treatment
selection, dose calculation, machine integration and delivery are excluded.

## Research question

How well can a reproducible CT-only segmentation model recover a specified reference
tumor target within the agreed planning CT cohort? Start with a binary foreground and
background definition after the supervisor reviews the cohort's GTV semantics, including
postoperative cavities where present. Confirm contrast protocol, anatomy, pathology and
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
questions. Choose one primary cohort after the initial pairing and visualization gate.
Measure GPU memory and runtime on the intended hardware before committing to a training
schedule. The existing local MRI demo illustrates the workflow only.

The four owners cover imaging/architecture, AI and evaluation, backend and data, and
frontend and workflow. The [work plan](first-month-plan.md) defines the first integration
gates. The [previous MRI proposal](proposal-mri-archive.md) remains available for history.
