# Research and implementation sources

For the current project, begin with the [brain CT dataset shortlist](ct-datasets.md)
and [CT proposal](proposal.md). The MRI-specific sources below document the historical
prototype and its research context.

Review dataset, checkpoint and code terms separately. Record the exact version/commit
and required attribution when a component is adopted. Do not assume repository code
licenses grant redistribution of linked images, datasets or model weights.

- [BraTS access guidance](https://www.synapse.org/Synapse:syn25829067/discussion/threadId=12691)
- [BraTS 2021 protocol](https://www.med.upenn.edu/cbica/brats2021/)
- [MONAI](https://github.com/Project-MONAI/MONAI)
- [MONAI brain bundle](https://github.com/Project-MONAI/model-zoo/tree/dev/models/brats_mri_segmentation)
- [MONAI training example](https://github.com/Project-MONAI/tutorials/blob/main/3d_segmentation/brats_segmentation_3d.ipynb)
- [NiiVue current monorepo](https://github.com/niivue/mono)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Vite](https://vite.dev/guide/)
- [Celery platform guidance](https://docs.celeryq.dev/en/stable/faq.html)

The executable local demo now bundles NiiVue 0.69.0 with its upstream license and
an integrity-checked restoration script. No pretrained model is bundled or executed.
The selected MSD cohort is downloaded outside Git. Raw research data are not committed.

- [Verified MSD source and license](https://registry.opendata.aws/msd/)
- [Medical Segmentation Decathlon paper](https://doi.org/10.1038/s41467-022-30695-9)
