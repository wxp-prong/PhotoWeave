"""Generate synthetic inputs so no personal photographs are required."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from shiying.photos import IMAGE_PATTERN, folder_images, load


class TestHeif(unittest.TestCase):
    def test_mixed_import(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            paths = [
                folder / name
                for name in (
                    "开场.HEIC",
                    "结尾.heif",
                    "照片[1].heic",
                    "照片2.HEIF",
                    "照片3.jpg",
                )
            ]
            for path in paths:
                Image.new("RGB", (96, 64), "teal").save(
                    path, format="JPEG" if path.suffix == ".jpg" else "HEIF"
                )
            (folder / "broken.heic").write_bytes(b"not a photo")
            (folder / "skip.txt").touch()
            files = folder_images(folder)
            self.assertEqual(len(files), 6)
            for suffix in ("*.heic", "*.heif"):
                self.assertIn(suffix, IMAGE_PATTERN.split())
            tiles, first, last = load(files, *paths[:2], 0.4, lambda _: None)
            self.assertEqual(len(tiles), 3)
            for tile in tiles:
                self.assertEqual(tile.size, (320, 180))
            for frame in (first, last):
                self.assertEqual(frame.size, (1920, 1080))
