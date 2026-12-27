import unittest

import torch

from omniaudio.inference.generation import build_mask


class SoftMaskTests(unittest.TestCase):
    def mask(self, start, end, left, right, marination=0):
        return build_mask(100, dict(maskstart=start, maskend=end, softnessL=left,
                                    softnessR=right, marination=marination))

    def test_fades_stay_inside_a_short_selection(self):
        for start in (0, 40, 90):
            with self.subTest(start=start):
                mask = self.mask(start, start + 10, 30, 25)
                self.assertEqual(mask.shape, (100,))
                self.assertEqual(torch.count_nonzero(mask[:start]).item(), 0)
                self.assertEqual(torch.count_nonzero(mask[start + 10:]).item(), 0)
                self.assertGreater(mask[start:start + 10].max().item(), 0)

    def test_overlap_preserves_both_edges(self):
        mask = self.mask(40, 60, 15, 15)
        torch.testing.assert_close(mask, mask.flip(0))
        self.assertEqual(mask[40].item(), 0)
        self.assertEqual(mask[59].item(), 0)

    def test_non_overlapping_fades_and_marination_are_unchanged(self):
        expected = torch.zeros(100)
        expected[20:80] = 1
        expected[20:30] = torch.hann_window(20, periodic=False)[:10]
        expected[60:80] = torch.hann_window(40, periodic=False)[20:]
        torch.testing.assert_close(self.mask(20, 80, 10, 20, 0.25), expected * 0.75)
