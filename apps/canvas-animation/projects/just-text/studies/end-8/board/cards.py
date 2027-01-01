"""What a card can do. A card is a finished drawing (output-cards/NAME.png), the distance to its letters (NAME.npy), its full stop and its inks (dots.json).

Every function returns a Picture without the full stop; `n` is the number of frames since the card was cut in. A `place` says where the drawing is:
dict(at=, pivot=, zoom=, rot=), the same for the drawing and for everything that follows its letters."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KNOWN = json.loads((HERE / "output-cards/dots.json").read_text())


class Card:
    def __init__(self, name):
        self.name, known = name, KNOWN[name]
        self.dot, self.inks = tuple(known["dot"] or (0, 0, 0)), known["inks"]


def art(s, c):
    """The drawing and its field, on the graphics card; the ones used longest ago make room."""
    path = HERE / f"output-cards/{c.name}.png"
    a = s.image(path)
    key = f"field:{c.name}"
    if key not in s.images:
        x = np.load(HERE / f"output-cards/{c.name}.npy").astype(np.float32)
        s.images[key] = s.table(x)
    b = s.images[key]
    s.used = [k for k in getattr(s, "used", []) if k != c.name] + [c.name]
    while len(s.used) > 7:
        old = s.used.pop(0)
        for k in (HERE / f"output-cards/{old}.png", f"field:{old}"):
            if k in s.images:
                s.images.pop(k).texture.release()
    return a, b


def place(c, zoom=1.0, at=(0, 0), rot=0.0, pivot=None):
    return dict(at=at, pivot=pivot or c.dot[:2], zoom=zoom if isinstance(zoom, tuple) else (zoom, zoom), rot=rot)


def onto(where, x, y):
    """Where a point of the drawing is on the screen."""
    (ax, ay), (px, py), (zx, zy), r = where["at"], where["pivot"], where["zoom"], where["rot"]
    u, v, c, s = (x - px) * zx, (y - py) * zy, np.cos(r), np.sin(r)
    return px + ax + c * u - s * v, py + ay + s * u + c * v


def ring(c, n, push=46, flash=0.35, wide=230, speed=620, start=60, where=None):
    """The ring that runs out from the full stop when it lands."""
    x, y = onto(where, *c.dot[:2]) if where else c.dot[:2]
    fade = max(0.0, 1 - n / 6)
    return dict(shock=(x, y, start + speed * n, wide + 60 * n), push=push * fade, flash=flash * fade)


def look(s, c, where=None, ring=None, flow=None, strip=None, inks=None, off=None, duo=None, gain=1.0, mirror=1.0):
    a, field = art(s, c)
    pal = (c.inks + ["#000000"] * 6)[:6]
    new = [q or p for p, q in zip(pal, (list(inks) + [None] * 6)[:6])] if inks else pal
    plates = np.zeros((6, 2), "f4")
    for i, v in (off or {}).items():
        plates[i] = v
    return s.shader("look", art=a, field=field, **(where or place(c)), **(ring or dict(shock=(0, 0, 0, 0), push=0.0, flash=0.0)), flow=flow or (0, 1, 0, 1), strip=strip or (1, 0, 0, 0),
                    n=len(c.inks), pal=pal, ink=new, off=plates, printed=1.0 if inks or off else 0.0, duo=duo or ["#000000"] * 3, toned=1.0 if duo else 0.0, gain=gain, mirror=mirror)


def blend(s, a, b, how=0, amount=1.0):
    """how: 0 the lighter of the two, 1 the darker, 2 difference, 3 printed over, 4 light on light."""
    return s.shader("blend", a=a, b=b, how=float(how), amount=amount)


def double(s, c, turn=0.02, grow=0.0, dark=False, pivot=None, **k):
    """The drawing on top of itself, turned and grown a little: its fine lines throw rings."""
    a = look(s, c, place(c, pivot=pivot), **k)
    if abs(turn) + abs(grow) < 1e-5:
        return a
    return blend(s, a, look(s, c, place(c, zoom=1 + grow, rot=turn, pivot=pivot), **k), 1 if dark else 0)


def echo(s, c, src, tints, run, reach, gap=34, wide=8, veil=1.0, under=None, where=None, inner=False):
    return s.shader("echo", src=src, field=art(s, c)[1], **(where or place(c)), tint=(tints * 4)[:4], under=under or c.inks[0], gap=gap, wide=wide, run=run, reach=reach, veil=veil, inner=float(inner))


def tube(s, c, tints, ground="#000000", core="#FFFFFF", gap=26, wide=7, count=5, run=0.0, glow=0.5, where=None):
    return s.shader("tube", field=art(s, c)[1], **(where or place(c)), ground=ground, core=core, tint=(tints * 3)[:3], gap=gap, wide=wide, count=float(count), run=run, glow=glow)


def window(s, c, inside, outside, where=None, rim=0.0, line="#FFFFFF"):
    return s.shader("window", a=inside, b=outside, field=art(s, c)[1], **(where or place(c)), rim=rim, line=line)


def glowing(s, c, a, gap=420, run=0.0, deep=0.5, letters=False, where=None):
    w = where or place(c)
    return s.shader("glowing", a=a, field=art(s, c)[1], centre=onto(w, *c.dot[:2]), gap=gap, run=run, deep=deep, by=float(letters), **w)


def flat(s, colour):
    return s.layers([], ground=colour)


def warp(s, a, centre=(0, 0), reach=900, lens=0.0, swirl=0.0, drain=0.0, heat=(0, 1, 0, 0), edge=1.0, beyond="#000000", fray=0.0):
    return s.shader("warp", a=a, centre=centre, reach=reach, lens=lens, swirl=swirl, drain=drain, heat=heat, edge=edge, beyond=beyond, fray=fray)


def front(s, c, a, reach, soft=60, by=0, glow=0.6, under=None, centre=(0, 0)):
    return s.shader("front", a=a, field=art(s, c)[1], reach=reach, soft=soft, by=float(by), glow=glow, under=under or c.inks[0], centre=centre, **place(c))


def cycle(inks, phase, still=1):
    """The colours after the first `still` handed on to each other, `phase` steps."""
    keep, move = inks[:still], inks[still:]
    k = int(phase) % len(move)
    return keep + move[k:] + move[:k]


def comet(s, a, was, now, r0, r1, rim="#000000", wide=0.0):
    """The full stop in flight: round where it is, thinner towards where it was one frame ago."""
    return s.shader("comet", src=a, was=(*was, r0), now=(*now, r1), one="#FF2A1F", rim=rim, wide=wide)


def wall(s, names, cells):
    """All these drawings with their full stops on one sheet, for pulling back."""
    key = "wall"
    if key not in s.images:
        import cv2
        w, h = 640, 360
        sheet = np.zeros((cells[1] * h, cells[0] * w, 3), np.float32)
        for i in range(cells[0] * cells[1]):
            x = cv2.cvtColor(cv2.imread(str(HERE / f"output-takes/{names[i % len(names)]}.png")), cv2.COLOR_BGR2RGB)
            x = cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            sheet[i // cells[0] * h:(i // cells[0] + 1) * h, i % cells[0] * w:(i % cells[0] + 1) * w] = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
        s.still(key, sheet)
        import moderngl
        t = s.images[key].texture
        t.build_mipmaps()
        t.filter, t.anisotropy, t.repeat_x, t.repeat_y = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), 8.0, False, False
    return s.images[key]
