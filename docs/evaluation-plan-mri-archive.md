> Historical MRI scope. See the [current CT version](evaluation-plan.md).

# Evaluation plan

The first-month pretrained inference proof and the later controlled research experiment
are separate deliverables. A pretrained checkpoint may already have seen public cases.
Do not describe an overlapping demonstration cohort as an independent held-out test.

For the later experiment, freeze patient-level splits, label adapters, preprocessing,
initialization, seeds, training budget, augmentation and model selection protocol.
The proposal compares a SegResNet baseline with added intensity perturbation. Confirm
the intervention with the supervisor before experiments; record changes as decisions.

Report WT/TC/ET Dice, HD95 in mm, absolute volume error in mL, relative error for nonzero
references, missed/empty-region counts and measured runtime on named hardware.

For the planned Dice summary, a nonempty reference and empty prediction score zero.
Report empty-reference counts and false-positive volume separately. Document undefined
HD95 cases explicitly. Preserve representative failures as well as successes.

Geometry verification includes three-plane inspection and an analytical check:
10,000 region voxels at 1 mm isotropic = 10 mL. Use verified physical units/geometry.

Software evidence covers patient links, report/mask versions, access checks, failed
jobs, retries and fresh installation. Student reviewer actions demonstrate software
workflow; clinical correctness assessment needs an appropriately qualified collaborator.
