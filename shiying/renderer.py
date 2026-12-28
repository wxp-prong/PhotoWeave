"""OpenGL 3.3 instanced rendering. Use the context on its creating thread."""

from pathlib import Path

import moderngl as gl

from .mosaic import layout

SHADERS = Path(__file__).with_name("shaders")
TIMELINE_SECONDS = 379 / 30


def build(c, assets, n, amount, detail, focus, W, H):
    photos, opening, hero = assets
    tex = c.texture_array(
        (320, 180, len(photos)), 3, b"".join(im.tobytes() for im in photos)
    )
    ht = c.texture(hero.size, 3, hero.tobytes())
    ft = c.texture(opening.size, 3, opening.tobytes())
    for i, tx in enumerate((tex, ht, ft)):
        tx.build_mipmaps()
        tx.repeat_x = tx.repeat_y = False
        tx.use(i)
    data = layout(assets, n, amount)
    p = c.program(
        vertex_shader=(SHADERS / "vertex.glsl").read_text(encoding="utf8"),
        fragment_shader=(SHADERS / "fragment.glsl").read_text(encoding="utf8"),
    )
    p["tiles"] = 0
    p["big"] = 1
    p["first"] = 2
    p["grid"] = float(n)
    p["amount"] = amount
    p["detail"] = detail
    p["focus"] = focus
    p["resolution"] = (W, H)
    v = c.vertex_array(
        p,
        [
            (
                c.buffer(data.tobytes()),
                "2f 2f 1f 3f 3f 4f /i",
                "src",
                "dst",
                "id",
                "avg",
                "goal",
                "r",
            )
        ],
    )
    fb = c.simple_framebuffer(
        (W, H), components=3, samples=4 if c.max_samples >= 4 else 0
    )
    out = c.simple_framebuffer((W, H), components=3)
    c.enable(gl.DEPTH_TEST)

    def render(t):
        for i, tx in enumerate((tex, ht, ft)):
            tx.use(i)
        fb.use()
        fb.clear(0.016, 0.022, 0.044)
        p["t"] = t
        v.render(gl.TRIANGLE_STRIP, vertices=4, instances=n * n)
        c.copy_framebuffer(out, fb)
        return out.read(components=3, alignment=1)

    return render
