import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from shiying.mosaic import layout
from shiying.photos import fit, load


class TestPhotos(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.paths = [Path(temp.name) / f"照片{i}.png" for i in range(4)]
        for path, color in zip(self.paths, ["red", "green", "blue"]):
            Image.new("RGB", (128, 256), color).save(path)
        self.paths[-1].write_bytes(b"bad")

    def read(self, files):
        return load(files, *self.paths[:2], 0.5, lambda msg: None)

    def test_exclusion_and_corrupt(self):
        tiles, first, last = self.read(self.paths * 2)
        self.assertEqual(len(tiles), 1)
        self.assertEqual(tiles[0].size, (320, 180))
        self.assertEqual(tiles[0].getpixel((0, 0)), (0, 0, 255))
        self.assertEqual(first.size, last.size)

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.read(self.paths[:2])

    def test_same_photo(self):
        with self.assertRaises(ValueError):
            load(self.paths, self.paths[0], self.paths[0], 0.4, print)

    def test_crop(self):
        im = Image.new("RGB", (128, 256), "red")
        im.paste("blue", (0, 128, 128, 256))
        im.save(self.paths[0])
        self.assertNotEqual(
            fit(self.paths[0], (64, 64), 0).tobytes(),
            fit(self.paths[0], (64, 64), 1).tobytes(),
        )

    def test_grid(self):
        assets = self.read(self.paths)
        for n in [45, 85, 125]:
            data = layout(assets, n, 1.4)
            self.assertEqual(data.shape, (n * n, 15))
            self.assertEqual(len(np.unique(data[:, 2:4], axis=0)), n * n)
            self.assertEqual(np.all(data[:, :2] == 0, axis=1).sum(), 1)
            np.testing.assert_array_equal(data, layout(assets, n, 1.4))

    def test_even(self):
        with self.assertRaises(ValueError):
            layout(self.read(self.paths), 44, 1)
