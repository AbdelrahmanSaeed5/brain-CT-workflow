# Project scope

The first imaging experiment is **brain tumor segmentation on CT**. The referring doctor and
radiology reviewer work through a simulated clinic-to-radiology encounter. Start with
one supported planning head CT acquisition and one versioned tumor foreground derived
from a verified reference. Confirm whether the initial GTV definition includes a
postoperative cavity before the first experiment.

- Doctor encounter, brain CT request, validated study import and selected series.
- CT-only inference, aligned overlays, source-grid geometry and physical volume.
- Assigned reviewer, immutable result version, explicit acceptance or rejection,
  approved report and doctor acknowledgment.
- Role and encounter authorization for record and file access.
- Image synthesis and classification with task-specific references and clinician review.
- Consultation reports drafted from consented dialogue to support history review and diagnostic assessment.

Patient-facing services, platform integrations, population screening and radiotherapy hardware, dose or treatment delivery are outside
this graduation prototype. See the [proposal](proposal.md) and [CT intake design](architecture.md).
