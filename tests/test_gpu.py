import os
import tempfile
import unittest
from pathlib import Path

import imageio_ffmpeg
import moderngl
from PIL import Image, ImageChops, ImageStat

from examples.generate import generate
from shiying.photos import load
from shiying.renderer import TIMELINE_SECONDS, build
from shiying.video import encoder


@unittest.skipUnless(os.getenv("SHIYING_GPU") == "1", "Requires desktop OpenGL")
class TestVideo(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = generate(Path(tmp))
            assets = load(
                (folder / "tiles").glob("*.png"),
                folder / "opening.png",
                folder / "target.png",
                0.4,
                print,
            )
            ctx = moderngl.create_standalone_context()
            self.addCleanup(ctx.release)
            size = (640, 360)
            render = build(ctx, assets, 85, 1, 0.59, (0, 0), *size)
            path = folder / "动画.mp4"
            with encoder(path, *size, 30) as proc:
                for i in range(61):
                    proc.stdin.write(render(i / 60 * TIMELINE_SECONDS))
            self.assertEqual(proc.returncode, 0)
            frames = imageio_ffmpeg.read_frames(str(path))
            self.assertEqual(next(frames)["size"], size)
            frames = list(frames)
            self.assertEqual(len(frames), 61)
            for index, expected in [(0, assets[1]), (-1, assets[2])]:
                diff = ImageChops.difference(
                    Image.frombytes("RGB", size, frames[index]), expected.resize(size)
                )
                self.assertLess(max(ImageStat.Stat(diff).mean), 6)
            if os.getenv("SHIYING_PREVIEW") == "1":
                sheet = Image.new("RGB", (1440, 203))
                for j, i in enumerate([0, 17, 40, 60]):
                    sheet.paste(
                        Image.frombytes("RGB", size, frames[i]).resize((360, 203)),
                        (360 * j, 0),
                    )
                sheet.save(Path.cwd() / "test-preview.png")
