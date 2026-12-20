# ADR 0004 — Brain tumor segmentation on CT

**Status:** accepted project direction. The repository keeps its existing GitHub URL.

The primary research task is **3D brain tumor segmentation from a selected head CT volume**. The initial research context is planning CT for radiotherapy, with human review of a contour overlay and its provenance. The earlier MRI demo remains a historical interaction and viewer prototype.

Start with one foreground target from a documented CT-aligned annotation. Prefer the CFB-GBM cohort for glioblastoma after checking matched scans and masks. RFUds contributes a separate metastases pilot option. Confirm the disease population, how the annotation handles postoperative cavities, contrast protocol and evaluation set before training. The earlier MRI classes and checkpoint do not define this CT task.

Consultation transcription stays a proposed encounter documentation feature. Treatment planning decisions, dose computation, device hardware and treatment delivery are outside this software scope.

See the [CT architecture](../architecture.md) and [dataset evidence](../ct-datasets.md).
