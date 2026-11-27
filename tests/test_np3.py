import struct
import tempfile
import unittest
from pathlib import Path

from nikon_recipes_lr.np3 import settings


def np3(records):
    body = b"".join(struct.pack(">II", tag, len(value)) + value for tag, value in records)
    return b"NCP\0" + body + b"\0\0\0\0"


# CalmBreeze_Dondre, as NX Studio shows it: sharpening 2.00, mid-range 1.00, clarity 0.50, contrast 18,
# highlights 31, shadows -20, whites -27, blacks 5, saturation 7, yellow -4/1/0, highlights grading 91°/25/0.
CALM_BREEZE = [
    (0x300, bytes([0, 32])),
    (0x600, bytes([136, 4])),
    (0x700, bytes([130, 4])),
    (0x1600, bytes([132, 4])),
    (0x1900, bytes([146, 1])),
    (0x1A00, bytes([159, 1])),
    (0x1B00, bytes([108, 1])),
    (0x1C00, bytes([101, 1])),
    (0x1D00, bytes([133, 1])),
    (0x1E00, bytes([135, 1])),
    (0x1F00, bytes([128] * 6 + [124, 129, 128] + [128] * 15 + [0] * 4)),
    (0x2000, bytes([128, 69, 168, 103, 128, 36, 145, 118, 128, 91, 153, 128, 1, 1, 1, 0, 178, 1, 128, 1])),
]


class SettingsTests(unittest.TestCase):
    def read(self, records):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "r.NP3"
            path.write_bytes(np3(records))
            return settings(path)

    def test_values_match_nx_studio(self):
        s = self.read(CALM_BREEZE)
        self.assertEqual((s["sharpening"], s["mid_range_sharpening"], s["clarity"]), (2.0, 1.0, 0.5))
        self.assertEqual(s["tone"], dict(contrast=18, highlights=31, shadows=-20, whites=-27, blacks=5))
        self.assertEqual(s["saturation"], 7)
        self.assertEqual(s["blender"][2], dict(color="yellow", hue=-4, saturation=1, brightness=0))
        self.assertEqual(s["grading"]["zones"][2], dict(zone="highlights", hue=91, saturation=25, brightness=0))
        self.assertEqual((s["grading"]["blending"], s["grading"]["balance"]), (50, 0))
        self.assertIsNone(s["curve"])

    def test_custom_curve_disables_tone_sliders(self):
        curve = b"\0" * 64 + struct.pack(">256H", *(i * 128 for i in range(256))) + b"\0" * 2
        s = self.read([(0x1900, bytes([1, 1])), (0x2, curve)])
        self.assertIsNone(s["tone"])
        self.assertEqual(len(s["curve"]), 256)
        self.assertAlmostEqual(s["curve"][-1], 255 * 128 / 0x7FFF)


if __name__ == "__main__":
    unittest.main()
