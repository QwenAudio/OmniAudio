import unittest

from PIL import Image

from extract_video_features import pad_to_square


class FramePaddingTest(unittest.TestCase):
    def test_square_padding_keeps_every_original_pixel(self):
        fill = (20, 30, 40)
        for width, height in [(8, 5), (5, 8), (4, 3), (6, 4), (5, 5)]:
            with self.subTest(width=width, height=height):
                frame = Image.new("RGB", (width, height), "white")
                frame.putpixel((0, 0), (1, 2, 3))
                side = max(width, height)
                expected = Image.new("RGB", (side, side), fill)
                expected.paste(frame, ((side - width) // 2, (side - height) // 2))

                result = pad_to_square(frame, padding_color=fill)

                self.assertEqual(result.size, (side, side))
                self.assertEqual(result.tobytes(), expected.tobytes())
