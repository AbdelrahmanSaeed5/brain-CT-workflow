"""Inspect a research CT and binary target mask on the same NIfTI grid."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

import nibabel as nib
import numpy as np


def load_grid(path):
    if not path.name.lower().endswith(('.nii', '.nii.gz')):
        raise ValueError('Expected a single-file NIfTI (.nii or .nii.gz)')
    image = nib.load(path)
    if not isinstance(image, (nib.Nifti1Image, nib.Nifti2Image)):
        raise ValueError('Expected a NIfTI image')
    if len(image.shape) != 3 or min(image.shape) < 1 or image.get_data_dtype().kind not in 'iuf':
        raise ValueError('Expected a non-empty 3D scalar volume')
    unit = image.header.get_xyzt_units()[0]
    scale = {'mm': 1, 'meter': 1000, 'micron': .001}.get(unit)
    if scale is None:
        raise ValueError('Unknown spatial units')
    if not (image.header['sform_code'] or image.header['qform_code']):
        raise ValueError('Missing coded spatial transform')
    affine_mm = image.affine.copy()
    affine_mm[:3] *= scale
    if not np.isfinite(affine_mm).all() or np.linalg.matrix_rank(affine_mm[:3, :3]) != 3:
        raise ValueError('Invalid spatial transform')
    return image, affine_mm


def check_pair(ct_path, mask_path):
    if ct_path.samefile(mask_path):
        raise ValueError('Supply separate CT and mask files')
    ct, ct_grid = load_grid(ct_path)
    mask, mask_grid = load_grid(mask_path)
    if ct.shape != mask.shape:
        raise ValueError('CT and mask dimensions differ')
    # Compare physical voxel boundaries, including the extent of singleton axes.
    corners = list(product(*[(-.5, size - .5) for size in ct.shape]))
    shift = nib.affines.apply_affine(ct_grid, corners) - nib.affines.apply_affine(mask_grid, corners)
    if np.max(np.linalg.norm(shift, axis=1)) > .01:
        raise ValueError('CT and mask grids differ by more than 0.01 mm')
    values = np.asanyarray(ct.dataobj)
    if not np.isfinite(values).all():
        raise ValueError('Non-finite CT intensity')
    intensity_range = [float(values.min()), float(values.max())]
    del values
    labels = np.asanyarray(mask.dataobj)
    if not ((labels == 0) | (labels == 1)).all():
        raise ValueError('Expected a binary 0/1 target mask')
    foreground = int(np.count_nonzero(labels))
    if not foreground:
        raise ValueError('No foreground in the target mask')
    hashes = {}
    for name, path in [('ct', ct_path), ('mask', mask_path)]:
        with path.open('rb') as stream:
            hashes[name] = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {
        'status': 'grid_checks_passed', 'sha256': hashes, 'shape': list(ct.shape),
        'spacing_mm': nib.affines.voxel_sizes(ct_grid).tolist(),
        'ct_scaled_intensity_range': intensity_range,
        'foreground_voxels': foreground,
        'reference_volume_ml': foreground * abs(float(np.linalg.det(mask_grid[:3, :3]))) / 1000,
        'manual_checks_pending': ['same subject, series and time point', 'CT intensity units',
                                  'target definition and annotation origin', 'three-plane overlay'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ct', type=Path)
    parser.add_argument('mask', type=Path)
    args = parser.parse_args()
    try:
        report = check_pair(args.ct, args.mask)
    except (OSError, EOFError, ValueError, nib.filebasedimages.ImageFileError,
            nib.spatialimages.HeaderDataError) as error:
        parser.exit(1, f'CT pair check failed: {error}\n')
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
