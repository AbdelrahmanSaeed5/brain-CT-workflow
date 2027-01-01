# Defense notes and supervisor decisions (Brain CT project)

## Suggested opening

We are building a connected doctor–radiology workflow around **3D brain tumor segmentation on planning head CT** ([ADR 0004](decisions/0004-brain-ct-tumor-segmentation.md)). One patient encounter links an optional evidence-linked consultation draft, a brain CT request, validated CT series intake, asynchronous 3D segmentation, versioned human review, and an approved radiology report.

Today we have the complete 13-view CT system architecture, an audited open-access CT dataset shortlist ([CFB-GBM and RFUds v2](ct-datasets.md)), and an executable local workflow/viewer prototype (`demo/`, built on historical MRI reference data to prove NiiVue multiplanar overlays, physical mL measurements, and state transitions). Next we will verify our first paired CT–GTV case in 3D Slicer and run a pinned single-channel CT baseline.

| Likely question | Project evidence and rationale |
|---|---|
| Why CT for brain tumors when MRI has higher soft-tissue contrast? | Radiotherapy planning relies on 3D head CT, where clinicians delineate or transfer Gross Tumor Volume (GTV) contours. We target a defined planning-CT tumor foreground with Hounsfield Unit (HU) validation, window/level controls, and mandatory human review—not autonomous screening or diagnosis. |
| Where will the CT tumor data come from? | Our primary open glioblastoma candidate is **CFB-GBM** on TCIA (CC BY 4.0, 264 subjects; CT–GTV pair intersection and clinician-vs-generated contour origin checked before training). **RFUds v2** on Zenodo (CC BY 4.0, 44 brain-metastasis cases, 7.8 GB NIfTI) is a lightweight open pilot option. |
| What does the runnable local demo show today? | It exercises the encounter-to-report state machine, NiiVue three-plane/3D viewer, and physical volume math (`voxel count × |det(affine)| / 1000` mL) using historical MSD reference data. No CT model inference or clinical authentication is claimed yet. |
| Can you reuse the pretrained MRI BraTS checkpoint on CT? | No. Pretrained BraTS bundles expect four MRI sequences (`T1c, T1, T2, FLAIR`). Our CT worker consumes a single validated 3D HU volume, so we will train and evaluate a single-channel 3D baseline (MONAI) on a frozen patient-level CT split. |
| Why both 3D Slicer and NiiVue? | **NiiVue** renders CT window/level and tumor overlays inside the browser workspace; **3D Slicer** (with RTSTRUCT support) provides independent offline verification of slice geometry, contour rasterization, and mL volumes. |
| How does the Arabic consultation assistant fit without risking the CT core? | It attaches to the same encounter as an optional documentation module using consented fictional dialogues, producing evidence-linked draft notes that the doctor must edit and approve. The CT model consumes only the CT volume. |
| Are the team's GPUs enough? | RTX 3060 / 4060 / 5060 GPUs are suitable for a patch-based 3D CT pilot. Exact VRAM, patch size, and full-volume sliding-window runtime will be measured and recorded before committing the full training budget. |
| How will you measure accuracy? | Patient-level held-out evaluation reporting Dice, HD95 (mm), absolute volume error (mL), empty-target handling, and representative failure cases against verified clinician contours. |

## Decisions to confirm with the supervisor

1. Confirm the primary planning-CT cohort (**CFB-GBM** glioblastoma vs. **RFUds v2** metastases pilot) and how postoperative cavities are treated in the GTV target definition.
2. Confirm supported CT input scope for the first milestone (prepared NIfTI with HU manifest vs. direct single-series DICOM CT + RTSTRUCT rasterization).
3. Confirm keeping the live/Egyptian-Arabic consultation assistant scoped as an optional encounter-documentation module after testing the CT imaging workflow.
4. Confirm named team member assignments and the university's exact technical deadline.
