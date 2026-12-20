# Brain CT tumor segmentation

Start with one verified CT–tumor mask pair. Agree on the cohort and exact annotation
definition, then build the first single-channel 3D baseline and run it reproducibly.
Pin model and preprocessing, preserve the geometry, and record the checkpoint and
output manifest. Reference masks are evaluation and training inputs only.

Read the [CT data plan](../docs/data-plan.md) and [evaluation plan](../docs/evaluation-plan.md).
The existing prototype provides no CT model weights or CT performance results.
