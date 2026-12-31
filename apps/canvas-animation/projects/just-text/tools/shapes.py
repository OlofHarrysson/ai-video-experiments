"""The Overload engine with live lettering added, so a line of the film is only a string.

poster:FONT:LINE/LINE   lines stretched to fill the frame
mono:SIZE:WORDS         one small line, centred; a character is 0.6 of the size wide
melt:NAME>NAME>SHARE    the shape part of the way between any two shapes, both 2400 wide
"""
import json, sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "title-sequence-study"
sys.path.insert(0, str(STUDY / "studies/overload-v019"))
import engine

SHAPES = None
FONTS = {"anton": "Anton-Regular", "slab": "AlfaSlabOne-Regular", "wide": "Audiowide-Regular", "race": "RacingSansOne-Regular", "block": "RubikMonoOne-Regular",
         "italic": "CormorantGaramond-Italic", "mono": "IBMPlexMono-Regular", "bungee": "Bungee-Regular", "bangers": "Bangers-Regular", "monoton": "Monoton-Regular",
         "shrikhand": "Shrikhand-Regular", "wet": "RubikWetPaint-Regular", "glitch": "RubikGlitch-Regular", "ultra": "Ultra-Regular", "abril": "AbrilFatface-Regular",
         "ops": "BlackOpsOne-Regular", "faster": "FasterOne-Regular", "limelight": "Limelight-Regular", "chango": "Chango-Regular", "press": "PressStart2P-Regular",
         "creep": "Creepster-Regular", "fraktur": "UnifrakturMaguntia-Book", "londrina": "LondrinaSolid-Black", "bebas": "BebasNeue-Regular", "bowlby": "BowlbyOne-Regular",
         "rye": "Rye-Regular", "gravitas": "GravitasOne", "knewave": "Knewave-Regular"}


def use(study):
    """Take the drawings from this study's output-shapes."""
    global SHAPES
    SHAPES = engine.SHAPES = Path(study) / "output-shapes"
    engine.INKS = json.loads((Path(study) / "inks.json").read_text())


def font(name, size):
    return ImageFont.truetype(str(next(f for d in (HERE.parent, STUDY) if (f := d / "fonts" / f"{FONTS[name]}.ttf").exists())), size)


def picture(name):
    """White lettering on a 2560x1440 frame."""
    kind, face, words = name.split(":", 2)
    im = Image.new("L", (2560, 1440))
    if kind == "mono":
        ImageDraw.Draw(im).text((1280, 720), words, fill=255, anchor="mm", font=font("mono", int(face)))
        return np.asarray(im)
    lines = words.split("/")
    gap, height = 46, 1360
    tall = (height - gap * (len(lines) - 1)) // len(lines)
    for i, line in enumerate(lines):
        f = font(face, 600)
        a, b, c, d = f.getbbox(line)
        part = Image.new("L", (c - a, d - b))
        ImageDraw.Draw(part).text((-a, -b), line, fill=255, font=f)
        wide = min(2460, int((2.4 if len(line) > 1 else 1.3) * tall * (c - a) / (d - b)))  # a lone letter is not pulled into a slab
        im.paste(part.resize((wide, tall), Image.LANCZOS), (1280 - wide // 2, 40 + i * (tall + gap)))
    return np.asarray(im)


def distance(inside):
    m = inside.astype(np.uint8)
    near, far = (cv2.distanceTransform(x, cv2.DIST_L2, 5) for x in (m, 1 - m))
    return np.where(inside, 0.5 - near, far - 0.5).astype(np.float32)


def lettering(name):
    big = cv2.resize(picture(name), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > 127
    d = cv2.resize(distance(big) / 2, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    if name.startswith("mono"):
        cell = np.zeros(d.shape, np.uint8)
    else:  # number the letters from left to right, row by row
        n, lab, stat, centre = cv2.connectedComponentsWithStats((d < 0).astype(np.uint8))
        rows = name.count("/") + 1
        order = sorted(range(1, n), key=lambda k: (int(centre[k][1] * rows / 1440), centre[k][0]))
        rank = np.zeros(n, np.uint8)
        rank[order] = np.arange(n - 1) % 30
        _, near = cv2.distanceTransformWithLabels((d >= 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        look = np.zeros(near.max() + 1, np.uint8)
        look[near[d < 0]] = rank[lab[d < 0]]
        cell = look[near]
    return d, d[..., None].astype(np.float16), cell


@lru_cache(12)
def field(name):
    """A shape's distances with its word 2400 wide and in the middle."""
    sil = np.load(SHAPES / f"{name}.npz")["sil"] if ":" not in name else distance(picture(name) > 127)
    ys, xs = np.where(sil < 0)
    s = 2400 / (xs.max() - xs.min())
    x, y = np.meshgrid((np.arange(2560, dtype=np.float32) - 1279.5) / s + (xs.max() + xs.min()) / 2, (np.arange(1440, dtype=np.float32) - 719.5) / s + (ys.max() + ys.min()) / 2)
    u, v = np.clip(x, 1, 2558), np.clip(y, 1, 1438)
    return (cv2.remap(sil, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR) + np.hypot(x - u, y - v).astype(np.float32)) * s


def melt(name):
    first, second, share = name.split(":", 1)[1].split(">")
    d = field(first) if float(share) == 0 else field(second) if float(share) == 1 else field(first) * (1 - float(share)) + field(second) * float(share)
    d = cv2.GaussianBlur(distance(d < 0), (0, 0), 2.5)
    return d, d[..., None].astype(np.float16), np.zeros(d.shape, np.uint8)


class Engine(engine.Engine):
    def shape(self, name):
        make = {"poster": lettering, "mono": lettering, "melt": melt}.get(name.split(":")[0])
        if make and name not in self.loaded:
            keep, engine.typeset = engine.typeset, lambda _: make(name)
            alias = f"text:{name}"
            tex = super().shape(alias)
            self.loaded[name] = self.loaded.pop(alias)
            engine.typeset = keep
            return tex
        return super().shape(name)
