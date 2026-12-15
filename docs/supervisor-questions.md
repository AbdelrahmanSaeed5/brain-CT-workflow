# Defense notes and supervisor decisions

## Suggested opening
We are building a doctor-radiology workflow around adult glioma segmentation. We now
have a verified volumetric cohort, a precise data contract and a local imaging/workflow
demonstrator. Today the overlays are reference annotations. Next we will integrate and
evaluate an actual model, keeping the same case and review provenance.

| Likely question | Defensible answer |
|---|---|
| Where did patient data come from? | Public research MRI and masks; clearly fictional application identities. They are not genuine matched EHR records. |
| Is this detecting every tumor? | No. The selected task segments dataset-defined glioma regions in supported prepared MRI. |
| What does your AI do today? | Inference is not implemented yet. Today's rendering and measurements use reference masks. |
| Why Slicer and a website? | Slicer provides independent inspection/export; the website reads NIfTI files through NiiVue and our backend. |
| What is your contribution? | Validated adapters, linked workflow, physical measurements, immutable review/report provenance, and a controlled segmentation experiment. |
| Why not just use Slicer? | The project adds a shared encounter/request/report workflow and reproducible AI integration; Slicer remains a useful independent tool. |
| Why no hospital database? | We can demonstrate workflow with fictional records while preserving research-image provenance. Real clinical data needs a separate authorized arrangement. |
| Are the GPUs enough? | They are plausible for a patch-based pilot. VRAM and actual inference/training memory/runtime still require measurement; memories across machines do not pool automatically. |
| How will you measure accuracy? | Patient-level held-out evaluation with regional Dice, HD95, volume error, empty-region policy and source/checkpoint-overlap controls. No scores are claimed yet. |

## Decisions to discuss
Confirm adult glioma segmentation as the assessed AI task; accept MSD as the first
cohort; confirm the comparison experiment and software assessment criteria; identify
a clinical adviser if available; agree the actual technical deadline and team names.
Branding, pharmacy and patient accounts can wait until the core is accepted.
