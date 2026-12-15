# Data and imaging plan

## Two independent origins

Use authorized de-identified MRI and reference masks for imaging research. Use fictional
clinical records for workflow testing. Their case association is explicitly simulated;
the fictional history is not the original research subject's medical record.

The model consumes MRI sequences, not invented patient symptoms or medication history.

## Acquisition gate

Proposed primary source: BraTS 2023 Adult Glioma post-challenge GLI data through the
official access route. A team member must obtain access, review current terms, record
citations and verify the actual release. Do not use unofficial mirrors as a shortcut.
The repository contains no dataset and does not claim that access has succeeded.

## Minimum manifest

Record dataset/release, source_subject_id, source_study_id, allowed use/citation,
modality roles, local artifact keys, SHA-256 hashes, spatial units/affines and split.
Do not infer modality order from arbitrary filenames or assume shapes prove alignment.

Require supported prepared T1, T1c, T2 and FLAIR inputs. Verify the selected checkpoint's
actual channel order and output encoding: older examples may save ET as 4 while the
selected 2023 representation uses 3. WT, TC and ET overlap and must not be summed.

Reserve final test patients early. Pilot/demo/training patients must not enter a claimed
independent final test. Check repeated exams, aliases and source-cohort/checkpoint overlap.
Keep reference masks out of inference inputs and identify them clearly in any viewer.

Do not create a progression curve from scans of unrelated research subjects.
