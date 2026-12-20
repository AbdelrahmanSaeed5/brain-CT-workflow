# CT data plan

Use [the CT dataset shortlist](ct-datasets.md) to select one primary planning head CT
cohort. Verify participant-level overlap between CT and tumor annotations. Store source
collection and version, subject and exam IDs, scan protocol, annotation label and origin,
CT/mask hashes, geometry, physical units, conversion or registration steps, and split.

**Training data:** one selected CT volume and a validated mask for the agreed tumor target.
Use a documented GTV mapping where appropriate. Review cavity inclusion, mixed structures
and time point. Reference annotations created from MRI and mapped to CT must retain that
provenance. Originals and derived files remain external to Git.

**Model input:** one supported 3D CT volume. Preserve the source grid, verify intensity
scale and distinguish display windowing from preprocessing. For a DICOM RTSTRUCT, match
the contour to the referenced series and frame before rasterization. Verify NIfTI
provenance even when shape and affine agree. Exclude unresolved pairs.

**Workflow data:** fictional patient records may be attached to authorized research CT
for a simulated encounter. Preserve the independent research identity in the study manifest.

See the [historical MRI acquisition record](data-plan-mri-archive.md) for the previous demo.
