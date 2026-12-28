"""Build the per-tile data buffer consumed by the vertex shader."""

import numpy as np


def layout(assets, n, amount):
    """Return n² rows of source XY, target XY, texture id, two RGBs and four motion seeds."""
    if n < 3 or n % 2 == 0:
        raise ValueError("An odd grid is required for a unique center.")
    photos, opening, hero = assets
    rng = np.random.RandomState(74)
    mean = np.array([np.asarray(im.resize((1, 1)))[0, 0] for im in photos], float) / 255
    xy = np.indices((n, n))[::-1].reshape(2, -1).T - n // 2
    dst = xy.copy()
    y = dst[:, 1]
    # Groups of three rows slide in from alternating sides.
    xy[:, 0] += np.rint(
        (14 + 4 * np.cos(y * 0.39) + 3 * np.sin(y * 0.88))
        * np.where((y % 6) < 3, 1, -1)
        * amount
        * n
        / 85
    ).astype(int)
    col = np.asarray(hero.resize((n, n))).reshape(-1, 3) / 255.0
    # Bound peak memory while matching each target patch to a source color.
    ids = np.concatenate(
        [
            (
                ((block[:, None] - mean) ** 2).sum(2)
                + rng.rand(len(block), len(mean)) * 0.26
            ).argmin(1)
            for block in np.array_split(col, 32)
        ]
    )
    close = np.where(abs(xy).max(1) <= 3)[0]
    ids[close] = rng.choice(len(photos), len(close), len(close) > len(photos))
    av = mean[ids].copy()
    av[(xy == 0).all(1)] = np.asarray(opening.resize((1, 1)))[0, 0] / 255
    data = np.column_stack([xy, dst, ids, av, col, rng.rand(n * n, 4)]).astype("f4")
    return data
