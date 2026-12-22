# ADR 0005 — Dual-modality brain CT and MRI workflow

**Status:** proposed direction, extending [ADR 0002](0002-msd-and-local-demo.md) and [ADR 0004](0004-brain-ct-tumor-segmentation.md).

## Context

Neuro-oncology workflows routinely combine **diagnostic multiparametric MRI** (`FLAIR, T1, T1c, T2` for soft-tissue tumor subregions) with **3D planning or acute head CT** (`Hounsfield Units` for radiotherapy target delineation and rapid assessment). The team already verified the 484-case **MSD Task01 BrainTumour** MRI cohort and built a working multiplanar NiiVue workflow prototype, while defining the 3D planning-CT pipeline and open dataset shortlist ([CFB-GBM and RFUds v2](../ct-datasets.md)).

## Decision

Support **both Brain CT and Brain MRI** as distinct, explicitly validated imaging modalities inside one shared encounter-to-report workflow:

1. **Shared clinical backbone:** `Patient → Encounter → ImagingRequest → ImagingStudy → AIRun → SegmentationVersion → RadiologyReport` remains identical across modalities, with `modality` recorded explicitly on the request, study and model contract.
2. **Separate modality pipelines (no silent cross-modal substitution):**
   - **MRI path:** requires four aligned sequences (`FLAIR, T1w, T1ce, T2w`), channel-order adaptation, and nested `WT / TC / ET` volumetric measurements in mL.
   - **CT path:** requires one validated 3D head CT series in verified Hounsfield Units (`HU`), window/level display presets (without altering stored intensities), and single-target (`GTV`) volumetric measurement in mL.
3. **Independent models and evaluation:** CT-only and MRI-only models use separate checkpoints, preprocessing contracts and patient-level evaluation splits. Requiring co-registered CT+MRI for every patient at inference time is avoided so either modality works independently.

## Consequences

The project preserves its verified MRI dataset and viewer foundation while adding genuine 3D CT intake, HU validation and single-channel CT segmentation—allowing a clean comparative discussion of soft-tissue MRI subregions versus planning-CT tumor targets within one auditable clinical platform.
