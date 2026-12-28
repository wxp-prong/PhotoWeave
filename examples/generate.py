"""Make a local set of original geometric postcards for an offline demo."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw


def generate(folder):
    tiles = folder / "tiles"
    tiles.mkdir(exist_ok=True, parents=True)
    rng = Random(96)
    palettes = [
        ("#ef896f", "#ffe7a3", "#b44d56", "#592e53", "#261e3c"),
        ("#6bd5c8", "#fff7c7", "#45829a", "#214362", "#121c33"),
        ("#e2b687", "#fffae1", "#939861", "#385450", "#183337"),
        ("#273969", "#f3c9ac", "#385481", "#1c2646", "#10182c"),
    ]
    for i in range(96):
        sky, sun, *mountains = palettes[i % 4]
        im = Image.new("RGB", (320, 180), sky)
        d = ImageDraw.Draw(im)
        x, y, r = rng.randrange(320), rng.randrange(100), rng.randrange(12, 60)
        d.ellipse((x - r, y - r, x + r, y + r), fill=sun)
        for j, c in enumerate(mountains):
            d.polygon(
                [(0, 180)]
                + [(k, 50 + j * 40 + rng.randrange(-35, 36)) for k in range(0, 321, 40)]
                + [(320, 180)],
                fill=c,
            )
        im.save(tiles / f"{i:02}.png")
    im = Image.new("RGB", (1920, 1080), "#102440")
    d = ImageDraw.Draw(im)
    for i in range(120):
        x, y = rng.randrange(1920), rng.randrange(800)
        d.ellipse((x, y, x + 4, y + 4), fill="#c6e6eb")
    d.ellipse((676, 184, 1244, 752), fill="#ffcf96")
    for i in range(20):
        a = int((20 - i) * 15 * rng.uniform(0.7, 1.1))
        d.rectangle((960 - a, 768 + 16 * i, 960 + a, 773 + 16 * i), fill="#ef947d")
    for x, y, r in [
        (0, 970, 760),
        (1920, 900, 820),
        (220, 1130, 640),
        (1620, 1170, 660),
    ]:
        d.polygon(
            [(x - r, y + 400), (x, y - r * 0.6), (x + r, y + 400)], fill="#09182a"
        )
    im.save(folder / "opening.png")
    im = Image.new("RGB", (1920, 1080), "#ed865f")
    d = ImageDraw.Draw(im)
    d.ellipse((520, 100, 1400, 980), fill="#ffe2a6")
    for x in range(2100, 0, -280):
        y = 620 + int(95 * rng.random())
        d.polygon([(x - 560, 1080), (x, y), (x + 560, 1080)], fill="#a9464e")
    d.polygon([(0, 1080), (990, 235), (1920, 1080)], fill="#193952")
    d.polygon([(990, 235), (1920, 1080), (1170, 1080)], fill="#10243b")
    d.polygon(
        [(674, 505), (990, 235), (1287, 505), (1070, 427), (953, 543), (898, 439)],
        fill="#fff4d6",
    )
    im.save(folder / "target.png")
    return folder


if __name__ == "__main__":
    print(generate(Path(__file__).resolve().parent / "generated"))
