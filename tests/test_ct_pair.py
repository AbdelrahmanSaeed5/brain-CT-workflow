import hashlib
import tempfile
import unittest
from pathlib import Path

import nibabel as nib
import numpy as np

from scripts.check_ct_pair import check_pair


class CTPair(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.ct = Path(temporary.name) / 'ct.nii.gz'
        self.mask = Path(temporary.name) / 'mask.nii.gz'
        self.grid = np.diag([-2., 3., 4., 1.])
        self.grid[0, 1] = .5
        self.data = np.arange(24, dtype=np.float32).reshape(2, 3, 4) - 12
        self.labels = (self.data >= 0).astype(np.uint8)
        self.save(self.ct, self.data, self.grid)
        self.save(self.mask, self.labels, self.grid)

    def save(self, path, data, grid, unit='mm'):
        image = nib.Nifti1Image(data, grid)
        image.header.set_xyzt_units(unit)
        nib.save(image, path)

    def test_geometry_in_physical_units(self):
        meters = self.grid.copy()
        meters[:3] /= 1000
        self.save(self.mask, self.labels, meters, 'meter')
        result = check_pair(self.ct, self.mask)
        self.assertAlmostEqual(result['reference_volume_ml'], .288)
        self.assertEqual(result['sha256']['ct'], hashlib.sha256(self.ct.read_bytes()).hexdigest())
        self.assertEqual(result['ct_scaled_intensity_range'], [-12, 11])
        self.assertEqual(result['status'], 'grid_checks_passed')

    def test_incompatible_inputs(self):
        shifted = self.grid.copy()
        shifted[0, 3] += 1
        for data, grid, unit, message in [
            (self.labels, shifted, 'mm', 'grids differ'),
            (self.labels[:1], self.grid, 'mm', 'dimensions differ'),
            (self.labels, self.grid, 'unknown', 'Unknown spatial units'),
            (self.labels * 2, self.grid, 'mm', 'binary'),
            (self.labels * 0, self.grid, 'mm', 'No foreground'),
        ]:
            with self.subTest(message=message):
                self.save(self.mask, data, grid, unit)
                with self.assertRaisesRegex(ValueError, message):
                    check_pair(self.ct, self.mask)

    def test_nonfinite_ct(self):
        self.data.flat[0] = np.nan
        self.save(self.ct, self.data, self.grid)
        with self.assertRaisesRegex(ValueError, 'Non-finite'):
            check_pair(self.ct, self.mask)
