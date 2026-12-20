> This guide runs the historical MRI reference demo. For the current CT design, see the [CT architecture](architecture.md).

# Doctor presentation and local demo guide

## Start

On the prepared machine, double-click `START_DEMO.cmd` in the deliverables folder,
then open http://127.0.0.1:8765 in Edge or Chrome. Keep the terminal open.
If it reports that the address is already in use, the demo may already be running:
open the URL first. Close its terminal with Ctrl+C to stop it.

On another machine, from the repository root with Python 3.12:

```sh
python -m venv .venv
# Activate .venv using the command appropriate to your shell.
python -m pip install -r demo/requirements.txt
python scripts/setup_viewer.py
python scripts/prepare_demo.py --dataset /path/to/Task01_BrainTumour --output /path/to/BRATS_087
python scripts/start_demo.py --data /path/to/BRATS_087
```

The repository includes the pinned NiiVue bundle; setup_viewer.py can restore and
verify it. There are no runtime CDN/font downloads. The first dependency/data setup
needs Internet access; the prepared local demonstration does not.

## Five-minute walkthrough

1. Explain the problem: keep an MRI request, image, result, review and report in one case.
2. Click **New demonstration**, then **Doctor: request MRI**.
3. Click **Radiology: import research case**. Identify the source case and fictional patient.
4. Show axial/coronal/sagittal planes, four MRI sequences, overlay toggle and 3D view.
5. Explain WT/TC/ET volumes and that these nested regions are not added together.
6. Accept the **reference annotation**, edit the demonstration report, and approve it.
7. Mark it reviewed as the doctor; refresh to show persistence.
8. Start a second demonstration and reject the reference, then issue a report that excludes it.

Say explicitly: **These are supplied reference annotations. We have not run our AI model yet.**
The next milestone is pinned MONAI inference, its semantic/channel adapter and a GPU benchmark.

## What can be defended today

Verified data acquisition; precise modality/label contracts; real volumetric rendering;
physical measurements; persisted encounter handoff; version-conflict checks; a documented
target architecture and a feasible evaluation plan. Authentication, PostgreSQL, uploaded
arbitrary studies, background inference and model-quality results remain pending.

Do not describe student review as a radiologist's clinical assessment. The source-code
repository and screenshots provide evidence; they do not establish clinical effectiveness.

## Recorded verification

Run `python -m unittest discover -s tests -v` after installing
`python -m pip install -r demo/requirements-lock.txt`.
The five tests pass without requiring the research dataset (workflow tests use a
synthetic metadata fixture; physical-volume tests use analytical arrays).

The optional `tests/browser-smoke.cjs` is the actual end-to-end browser check.
With a Playwright package and Microsoft Edge installed, start the server, run the
script from the repository root, and inspect its generated evidence. The prepared
machine used bundled Playwright 1.62.1. This is development tooling, not a runtime
dependency; no Node installation is required merely to run the Python demo.
