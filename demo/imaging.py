"""Dataset-specific reference measurements. No model inference occurs here."""
import hashlib
import numpy as np
import nibabel as nib

REGIONS = {'WT': [1, 2, 3], 'TC': [2, 3], 'ET': [3]}

def region_volumes(labels, affine, spatial_unit='mm'):
    if spatial_unit not in {'mm', 'meter', 'micron'}:
        raise ValueError('Physical spatial units must be known')
    if labels.ndim != 3 or not set(np.unique(labels)).issubset({0, 1, 2, 3}):
        raise ValueError('Expected a 3D MSD mask with integer labels 0,1,2,3')
    factor = {'mm': 1, 'meter': 1000, 'micron': .001}[spatial_unit]
    voxel_mm3 = abs(float(np.linalg.det(np.asarray(affine)[:3, :3]))) * factor**3
    if not np.isfinite(voxel_mm3) or voxel_mm3 <= 0:
        raise ValueError('Invalid physical image geometry')
    return {name: round(float(np.count_nonzero(np.isin(labels, values))) * voxel_mm3 / 1000, 4)
            for name, values in REGIONS.items()}

def validate_case(folder):
    files = {key: folder / f'BRATS_087_{key}.nii.gz' for key in ['FLAIR', 'T1w', 'T1ce', 'T2w', 'reference-mask']}
    missing = [p.name for p in files.values() if not p.is_file()]
    if missing:
        raise ValueError('Missing starter files: ' + ', '.join(missing))
    base = nib.load(files['T1ce'])
    for path in files.values():
        image = nib.load(path)
        if image.shape != base.shape or not np.allclose(image.affine, base.affine):
            raise ValueError('Input geometry mismatch: ' + path.name)
        if image.header.get_xyzt_units()[0] != base.header.get_xyzt_units()[0]:
            raise ValueError('Input spatial-unit mismatch')
    mask = nib.load(files['reference-mask'])
    with files['reference-mask'].open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return files, {'case_id': 'BRATS_087', 'dataset': 'MSD Task01 BrainTumour',
        'shape': list(base.shape), 'spacing_mm': list(map(float, base.header.get_zooms()[:3])),
        'orientation': ''.join(nib.aff2axcodes(base.affine)), 'reference_sha256': digest,
        'volumes_ml': region_volumes(np.asanyarray(mask.dataobj), mask.affine, mask.header.get_xyzt_units()[0]),
        'source_kind': 'dataset_reference', 'ai_executed': False}
