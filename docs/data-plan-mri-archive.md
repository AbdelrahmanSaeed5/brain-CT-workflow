> Historical MRI scope. See the [current CT version](data-plan.md).

# Verified data and imaging contract

Updated 16 December 2026. The selected cohort is **Medical Segmentation Decathlon
Task01 BrainTumour**, obtained anonymously from the MONAI-managed public AWS bucket.
[Official source and CC BY-SA 4.0 license](https://registry.opendata.aws/msd/).

## Acquisition evidence

| Item | Verified value |
|---|---|
| Archive | Task01_BrainTumour.tar |
| Archive bytes | 7,608,266,240 |
| Official archive MD5 | 240a19d752f0d9e9101544901065d872 |
| Training MRIs / paired reference masks | 484 / 484 |
| Additional test MRIs | 266; reference labels are not supplied |
| Local cohort | E:/BrainMRI-Data/MSD/Task01_BrainTumour |
| Local example | E:/BrainMRI-Data/Viewer-Starter/BRATS_087 |

The archive was streamed to disk, checksum-verified and extracted without retaining
a duplicate TAR. A local manifest records per-file SHA-256 hashes. All 484 training
pairs passed NIfTI readability, modality-count and affine/shape checks; all 266 test
MRI headers were checked. These checks do not establish annotation or clinical quality.
Machine-specific paths are examples, not hardcoded deployment requirements.

## Exact dataset adapter

Each original MRI is 4D. Its last axis is **FLAIR, T1w, T1gd/T1ce, T2w**.
The reference mask is 3D and pairs by identical filename in imagesTr/labelsTr.
The prepared example splits the four sequences without changing voxel values or geometry.

| Raw label | Meaning | Regional membership |
|---|---|---|
| 0 | Background | None |
| 1 | Edema | WT |
| 2 | Non-enhancing tumor | WT and TC |
| 3 | Enhancing tumor | WT, TC and ET |

**WT={1,2,3}; TC={2,3}; ET={3}.** These nested volumes must not be summed.
This replaces the earlier proposed BraTS 2023 mapping; label numbers cannot be
transferred between releases without a semantic adapter. A MONAI checkpoint may
expect another channel order and save older 0/1/2/4 labels. Map anatomical meanings,
not merely label numbers, and test the adapter before claiming inference integration.

## Demonstration versus research

BRATS_087 is permanently a demonstration/pilot case and must be excluded from a
claimed untouched final test set. No complete research split has been frozen yet.
Choose splits by source subject, record any known source overlap or repeated exams,
and freeze training/validation/final-test manifests before tuning.
The 266 unlabeled files cannot provide Dice or HD95 without reference annotations.
Do not invent labels or claim independent performance for a pretrained model that
may have encountered these public subjects.

Use clearly fictional clinical records for application scenarios. Their association
with research imaging is simulated; it is not an authentic matched EHR. The model
consumes MRI, not invented patient history. This cohort contains glioma research
cases; it is not a healthy-control screening dataset or a general tumor-type classifier.

## Storage and provenance

Keep raw images and weights outside Git. Record source dataset/subject, modality roles,
file hashes, affine, units, transformations, model/configuration IDs and split.
The backend stores artifact references, ownership and state; image files remain in
protected storage. Slicer inspects/exports files; it is not embedded in the web page.
The web viewer loads the same NIfTI geometry through a controlled file endpoint.

No extra cohort is required for the current imaging feasibility milestone.
Revisit additional data only to answer a specific research question after the baseline.
