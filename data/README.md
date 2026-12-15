# Local data policy

This directory is documentation only. Dataset downloads and generated artifacts belong
in a separately configured local location, never in this repository's tracked files.

Do not commit patient records, scans, segmentation masks, model weights, credentials or
dataset archives. The .gitignore is a backstop, not a substitute for reviewing staged
files. DICOM files can have arbitrary names, so keep complete data directories external.
Use explicitly fictional seed records in application fixtures when that code is added.
