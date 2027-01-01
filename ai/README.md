# Brain CT tumor segmentation

Start with one verified CT–tumor mask pair. Agree on the cohort and exact annotation
definition, then train a single-channel 3D baseline.
Record the model version, preprocessing steps and checkpoint in the output manifest. Preserve the source geometry. Reference masks are evaluation and training inputs only.

Read the [CT data plan](../docs/data-plan.md) and [evaluation plan](../docs/evaluation-plan.md).
The existing prototype provides no CT model weights or CT performance results.
