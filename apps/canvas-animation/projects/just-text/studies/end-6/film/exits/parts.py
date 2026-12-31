# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""What the pictures of this section need besides their drawings: cd exits && uv run --script parts.py

undo-gone   when the reel of UNDO has wound up each place of the letters U and N, in frames after the cut; D and O stay"""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "output-plates"
OUT.mkdir(exist_ok=True)

# The strokes of the drawing: from their feet to their heads, from when to when each is wound up, and where it is (left and right edge at a height).
ALL = [(-720, -2000), (720, 2000)]
SLANT_TOP = [(-720, -195), (-100, -195), (60, -130), (140, -90), (200, -60), (250, -20), (720, -20)]           # the upper edge of the slant of the N
SLANT_FOOT = [(-720, -520), (-90, -510), (-40, -465), (10, -430), (190, -340), (370, -262), (500, -200), (640, -100), (720, 0)]  # and its lower edge
GAP = [(-720, -594), (-400, -594), (-330, -530), (-80, -516), (200, -506), (330, -513), (430, -531), (540, -582), (600, -632), (650, -692), (720, -820)]  # the thin black line beside it
SPLIT = [(-720, -594), (-400, -594), (-330, -600), (720, -600)]                                                    # where the arch of the N leaves the U
STROKES = [
    ([(-110, 260), (-110, -150), (-90, -430), (-60, -480)], 2.9, 4.2, lambda x, y: (x > at(SLANT_TOP, y)) & (y < 250)),
    ([(-690, 720), (-480, 600), (-420, 460), (-420, 60), (-450, -60)], 3.4, 4.7, lambda x, y: (x > at(GAP, y)) & (x < at(SLANT_FOOT, y)) & (y > -80)),
    ([(0, 720), (-60, 600), (-150, 420), (-290, 130), (-420, -110), (-470, -330), (-540, -440), (-600, -400)], 3.7, 5.3, lambda x, y: (x > at(GAP, y))),
    ([(-865, 505), (-740, 440), (-650, 250), (-630, 0), (-630, -300), (-640, -420), (-740, -500), (-870, -520), (-1050, -460), (-1200, -390), (-1275, -330)], 4.9, 7.3, lambda x, y: (x > -865) | (y < -330 + .36 * (-1030 - x))),
    ([(-865, 505), (-1060, 420), (-1150, 200), (-1150, 0), (-1080, -180), (-1010, -330)], 4.9, 6.8, lambda x, y: x > -9999),
]


def at(edge, y):
    return np.interp(y, [k[0] for k in edge], [k[1] for k in edge])


def undo():
    y, x = np.mgrid[0:720, 0:1280].astype(np.float32)
    x, y = x * 2 + 1 - 1280, y * 2 + 1 - 720
    when, done = np.full(x.shape, 99, np.float32), x > -16
    for way, a, z, where in STROKES:
        far = [0.0]
        for p, q in zip(way, way[1:]):
            far.append(far[-1] + float(np.hypot(q[0] - p[0], q[1] - p[1])))
        best, mine = np.full(x.shape, 1e9, np.float32), np.zeros(x.shape, np.float32)
        for (p, q), so_far in zip(zip(way, way[1:]), far):
            d = np.subtract(q, p).astype(np.float32)
            t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1]) / (d @ d), 0, 1)
            gap = np.hypot(x - p[0] - d[0] * t, y - p[1] - d[1] * t)
            nearer = gap < best
            best[nearer], mine[nearer] = gap[nearer], (a + (z - a) * (so_far + t * np.hypot(*d)) / far[-1])[nearer]
        here = where(x, y) & ~done
        when[here], done = mine[here], done | here
    np.save(OUT / "undo-gone.npy", when)


undo()
