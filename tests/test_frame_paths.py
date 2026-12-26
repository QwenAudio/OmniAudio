import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

import extract_video_features as features


class FramePathsTest(unittest.TestCase):
    def test_brackets_in_directory_are_literal(self):
        def pixels(images, return_tensors):
            return {"pixel_values": np.stack([np.asarray(image) for image in images])}

        with tempfile.TemporaryDirectory() as tmp:
            requested = Path(tmp) / "clip[1]_eq"
            sibling = Path(tmp) / "clip1_eq"
            requested.mkdir()
            sibling.mkdir()
            Image.new("L", (2, 2), 0).save(sibling / "frame_0001.jpg")
            Image.new("L", (2, 2), 255).save(requested / "frame_0002.jpg")
            Image.new("L", (2, 2), 128).save(requested / "frame_0001.jpg")

            with patch.object(features, "ProcessPoolExecutor", ThreadPoolExecutor):
                frames = features.process_frames_directory(requested, pixels)

            self.assertEqual(frames[:, 0, 0].tolist(), [128, 255])
