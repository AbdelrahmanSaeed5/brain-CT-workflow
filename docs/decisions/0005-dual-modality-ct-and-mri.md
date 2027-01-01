# ADR 0005 — Dual-modality brain CT and MRI workflow

**Status:** proposed direction, extending [ADR 0002](0002-msd-and-local-demo.md) and [ADR 0004](0004-brain-ct-tumor-segmentation.md).

## Context

Neuro-oncology workflows routinely combine **diagnostic multiparametric MRI** (`FLAIR, T1, T1c, T2` for soft-tissue tumor subregions) with **3D planning or acute head CT** (`Hounsfield Units` for radiotherapy target delineation and rapid assessment). The team already verified the 484-case **MSD Task01 BrainTumour** MRI cohort and built a working multiplanar NiiVue workflow prototype, while defining the 3D planning-CT pipeline and open dataset shortlist ([CFB-GBM and RFUds v2](../ct-datasets.md)).

## Decision

Support **both Brain CT and Brain MRI** as distinct, explicitly validated imaging modalities inside one shared encounter-to-report workflow:

1. **Shared encounter records:** `Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion → RadiologyReport` remains identical across modalities, with `modality` recorded explicitly on the request, study and model contract.
2. **Study inputs by modality:**
   - **MRI path:** requires four aligned sequences (`FLAIR, T1w, T1ce, T2w`), channel-order adaptation, and nested `WT / TC / ET` volumetric measurements in mL.
   - **CT path:** requires one validated 3D head CT series in verified Hounsfield Units (`HU`), window/level display presets (without altering stored intensities), and single-target (`GTV`) volumetric measurement in mL.
3. **Independent models and evaluation:** CT-only and MRI-only models use separate checkpoints, preprocessing contracts and patient-level evaluation splits. Each model can run on its own modality.

## Consequences

The MRI workflow keeps its existing dataset and viewer. The planned CT workflow adds series import, HU validation and single-channel segmentation. Reviewers will see MRI subregions and planning CT contours as distinct outputs.
