# Brain CT tumor segmentation datasets

The task is to segment a defined intracranial tumor target from a brain CT volume. In a radiotherapy dataset, **GTV** means gross tumor volume. Use the cohort's documented definition and review it with the supervisor, especially for postoperative cases. **CTV** and **PTV** are different targets. The model takes only CT as input even when experts used registered MRI to create the reference annotation.

| Collection | Annotation and population | Access and role |
|---|---|---|
| [CFB-GBM, TCIA](https://www.cancerimagingarchive.net/collection/cfb-gbm/) | 264 glioblastoma subjects in the overall collection. TCIA lists **195 baseline CTs** and **261 baseline GTVs** separately. These are availability counts, not a count of paired CTs and tumor masks. | **CC BY 4.0**. The mixed NIfTI package is about **208 GB** and the publisher lists IBM Aspera Connect. Best open candidate for the original glioblastoma scope. Verify the baseline CT–GTV intersection and reference geometry before accepting cases. |
| [RFUds v2, Zenodo](https://zenodo.org/records/14525197) | **44 subjects with brain metastases**. Contains planning CT in NIfTI and delineated structure volumes. The authors describe drawing structures on MRI and transferring them into CT space. Their paper describes preprocessed CT and alignment, so preserve that provenance and verify the tumor structures and usable scan–mask pairs. | **CC BY 4.0**. **7.8 GB** ZIP. A practical candidate for validating the CT viewer and mask pipeline or running a separate metastases study. [Data descriptor](https://arxiv.org/html/2412.16568v1#S4.SS4) |
| [GLIS-RT, TCIA](https://www.cancerimagingarchive.net/collection/glis-rt/) | Post-surgical glioma collection with **230 subjects**, planning CT, MRI, registrations and clinician-delineated GTV/CTV contours in DICOM RTSTRUCT. | Publisher lists **NIH controlled access**. Kept for context and excluded from the open-download shortlist. |
| [Burdenko GBM Progression, TCIA](https://www.cancerimagingarchive.net/collection/burdenko-gbm-progression/) | **180 subjects** with glioblastoma. Planning CT and DICOM RTSTRUCT include GTV, CTV and PTV. | Publisher lists **NIH controlled access** for the images and RT files. Excluded from the open-download shortlist. |

The shortlist is based on publisher documentation. Image archives and individual pairs have not been downloaded or inspected as part of this revision.

The [CFB-GBM augmentation paper](https://www.melba-journal.org/pdf/2026%3A038.pdf) describes a baseline T1-Gd reference space and model-generated GTVs added to fill gaps. For validation against clinician contours, identify the annotation origin per file and exclude generated labels from the clinician-reference test set. Where available, use the verified original clinician annotations, with a documented transform to the released CT space when needed.

## Pair acceptance for the first case

1. Confirm the permitted use, subject ID, study or time point, CT protocol and exact tumor annotation. Verify the primary glioblastoma workflow on CFB-GBM when a suitable pair is available. Treat any RFUds pilot as a distinct metastasis case.
2. For NIfTI, inspect dimensions, affine, orientation and units. Check provenance even when dimensions agree. If the publisher confirms the same reference space with different sampling, resample a categorical mask using nearest neighbor. If volumes belong to different physical frames, obtain a documented registration and independently verify alignment first.
3. For RTSTRUCT, select the specific GTV region and resolve its referenced study, CT series and relevant frame of reference. Rasterize on that CT grid. Preserve the original contour and document any transfer from MRI.
4. Inspect the overlay in axial, coronal and sagittal views in Slicer or another independent viewer. Record the reference volume in mL, input and mask hashes, exact annotation meaning and data split. Quarantine ambiguous or incompatible pairs.
5. Freeze patient-level train, validation and test partitions. Keep pilot cases and repeat sessions together outside the final test set. Record the eligible-pair count after filtering. Keep source images, masks and model weights outside Git.

### Check one local NIfTI pair

Install the [demo dependencies](../demo/requirements.txt). From the repository root, run
the [pair checker](../scripts/check_ct_pair.py) on a planning CT and its binary target mask.

```sh
python scripts/check_ct_pair.py planning-ct.nii.gz gtv-mask.nii.gz
```

On success the command prints JSON with the file hashes, grid dimensions, spacing in
millimeters, scaled CT intensity range, foreground count and reference volume in mL.
It requires finite CT values, a nonempty 0/1 target, and matching volume boundaries
within 0.01 mm after converting spatial units. A failed check exits with a nonzero status.

Save the JSON with the research case outside Git. Confirm the subject, time point, source
series, HU calibration and annotation origin from the source records, then inspect the overlay
in three planes. For RTSTRUCT, first follow the referenced-series and rasterization step above.
See the [dataset pairing diagram](design/diagrams/11-dataset-pairing-and-evaluation.html)
for how a verified pair enters evaluation.

## Exclusions

[MSD Task01 and BraTS](https://registry.opendata.aws/msd/) supply MRI research labels for the previous prototype. They cannot train or evaluate a CT-only image model without an independently justified cross-modal design. [SynthRAD2023](https://aapm.onlinelibrary.wiley.com/doi/10.1002/mp.16529) provides masks for its synthesis benchmark. Those masks are unsuitable as brain tumor labels.
