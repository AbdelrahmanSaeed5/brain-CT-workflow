# CT tumor segmentation evaluation

Confirm the target definition and freeze patient-level training, validation and test
partitions after CT–mask eligibility checks. Keep repeated scans, follow-ups and derived
versions of the same patient in the same partition. Keep demo and tuning cases outside
the final test set. Record cohort size after exclusions and investigate checkpoint overlap.

Establish one reproducible CT-only 3D baseline using a compatible model configuration.
Record input scale, spacing, patches, sampling, seeds, thresholds, checkpoint hashes and
GPU runtime/memory. Make the preprocessing contract consistent across splits. Select the
checkpoint and thresholds on validation only.

On eligible reserved patients, report Dice, HD95 in mm, absolute volume difference in
mL, case counts, missing/empty-target handling, and examples of failure. Report
false-positive findings separately when suitable negative cases exist. Keep glioblastoma
and brain metastasis results distinct. Review alignment in independent software.

The evaluation estimates agreement with the selected CT-aligned reference in the chosen
cohort. Document acquisition, postoperative and annotation limitations. Review of an
approved report, wrong-encounter access, duplicate dispatch and broken input are separate
software verification scenarios. See the [archived MRI experiment plan](evaluation-plan-mri-archive.md).
