"""The letters that were drawn flat for solid things, as outlines with holes that keep their corners: made/type.json {word: [letter, ...]}, a letter = its parts (a question mark has two), a part = [outer ring, holes ...]; capitals 1 high, standing on y = 0, the word starting at x = 0.
uv run --no-project --with opencv-python-headless --with numpy --with shapely --with scikit-image python type_shapes.py"""
import json
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import Point, Polygon, box
from skimage.measure import find_contours

HERE = Path(__file__).resolve().parent; TAKES, MADE = HERE.parent / "output-takes", HERE / "made"
SHEETS = {"ENOUGH?": "type_enough-1", "WHY ISN'T THAT": "type_why-2", "SERVER": "type_server-3", "BURN THE": "type_burn-1"}


def ring(c, near=9, turn=.52, soft=4.):
    """One outline in steps of a pixel: corners stay corners, what lies between them is made even."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; n = int(d[-1]); t = np.linspace(0, d[-1], n, endpoint=False); p = np.stack([np.interp(t, d, c[:, i]) for i in (0, 1)], 1); ix = np.arange(n)
    a = p - p[(ix - near) % n]; b = p[(ix + near) % n] - p; ang = np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))); top = np.max([np.roll(ang, k) for k in range(-near, near + 1)], 0); cs = [i for i in ix if ang[i] == top[i] and ang[i] > turn]
    if not cs: g = np.exp(-.5 * (np.arange(-16, 17) / soft) ** 2); g /= g.sum(); q = sum(w * np.roll(p, -j, 0) for j, w in zip(range(-16, 17), g)); return cv2.approxPolyDP(np.float32(q), .10, True)[:, 0]
    out = []
    for i, j in zip(cs, cs[1:] + [cs[0] + n]):
        s = p[np.arange(i, j + 1) % n]; m = len(s); k = min(16, m - 1)
        if m > 4:
            if m > 2 * near:                                       # the pixels round off a corner: the two lines are carried on to where they meet
                s = s.copy(); u = s[near] - s[2 * near - 2 if 2 * near - 2 < m else -1]; v = s[-near - 1] - s[max(-2 * near + 1, -m)]; s[:near] = s[near] + np.linspace(1, 0, near, endpoint=False)[:, None] * u * near / (near - 2); s[-near:] = s[-near - 1] + np.linspace(0, 1, near + 1)[1:, None] * v * near / (near - 2)
            g = np.exp(-.5 * (np.arange(-k, k + 1) / soft) ** 2); g /= g.sum(); e = np.pad(s, ((k, k), (0, 0)), "reflect", reflect_type="odd"); s = np.stack([np.convolve(e[:, a], g, "valid") for a in (0, 1)], 1)
        out.append((s, j))
    q = []
    for (a, _), (b, _) in zip(out, out[1:] + out[:1]): c = (a[-1] + b[0]) / 2; a = a.copy(); a[-1] = c; q.append(a)
    for i in range(len(q)): q[i][0] = q[i - 1][-1]
    return np.vstack([cv2.approxPolyDP(np.float32(s), .12, False)[:-1, 0] for s in q])


def word(name):
    im = cv2.imread(str(TAKES / f"{name}.png"), 0).astype(np.float32) / 255; k = im.shape[1] / 2560; im = cv2.GaussianBlur(cv2.copyMakeBorder(im, 9, 9, 9, 9, cv2.BORDER_CONSTANT, value=1.), (0, 0), .8)
    rs = [c[:-1, ::-1] for c in find_contours(im, .5) if len(c) > 60 * k and np.allclose(c[0], c[-1])]; rs = [ring(np.vstack([c, c[:1]])) for c in rs]; ps = [Polygon(r) for r in rs]; inside = [[j for j, q in enumerate(ps) if j != i and q.area > p.area and q.contains(Point(*r[0]))] for i, (p, r) in enumerate(zip(ps, rs))]
    parts = [[r] + [rs[j] for j in range(len(rs)) if len(inside[j]) == 1 and inside[j][0] == i] for i, r in enumerate(rs) if not inside[i]]; parts.sort(key=lambda p: p[0][:, 0].min()); big = [p for p in parts if np.ptp(p[0][:, 1]) > .8 * max(np.ptp(q[0][:, 1]) for q in parts)]
    y0 = np.median([p[0][:, 1].max() for p in big]); h = y0 - np.median([p[0][:, 1].min() for p in big]); x0 = parts[0][0][:, 0].min(); got = []
    for p in parts:
        q = [[[round(float((x - x0) / h), 5), round(float((y0 - y) / h), 5)] for x, y in r] for r in p]; lo, hi = min(x for x, _ in q[0]), max(x for x, _ in q[0])
        if got and lo < got[-1][1] - .4 * (hi - lo): got[-1] = (got[-1][0] + [q], max(hi, got[-1][1]))
        else: got.append(([q], hi))
    return [g for g, _ in got]


def racks(letters, units=13, gap=.0075):
    """Every letter cut into flat units like a computer rack: [outline, [lamps]] with rows of small lamps at one end of a unit."""
    rnd = np.random.default_rng(4); got = []
    for l in letters:
        p = Polygon(l[0][0], l[0][1:]).buffer(0); mine = []
        for i in range(units):
            a = p.intersection(box(-9, i / units, 99, (i + 1) / units)).buffer(-gap - .007, join_style=2).buffer(.007, quad_segs=2)  # no needles where a slanted edge meets a cut
            for q in getattr(a, "geoms", [a]):
                if q.area < .0012: continue
                x0, y0, x1, y1 = q.bounds; lamps = []
                if y1 - y0 > .045 and x1 - x0 > .12 and rnd.random() < .8:
                    n = int(rnd.integers(3, 6)); x = x0 + .035 if rnd.random() < .5 else x1 - .035 - .017 * (n - 1); y = y0 + (y1 - y0) * rnd.choice([.35, .65]); lamps = [[round(float(x + .017 * k), 4), round(float(y), 4)] for k in range(n) if q.buffer(-.012).contains(Point(x + .017 * k, y))]
                mine.append([[[round(float(x), 5), round(float(y), 5)] for x, y in q.simplify(.0004).exterior.coords[:-1]], lamps])
        got.append(mine)
    return got


if __name__ == "__main__":
    w = {k: word(v) for k, v in SHEETS.items()}; e = w["SERVER"]; go = min(x for x, _ in e[5][0][0]) - min(x for x, _ in e[2][0][0]); e[5] = [[[[round(x + go, 5), y] for x, y in r] for r in p] for p in e[2]]  # the foot of the last R runs out of its sheet: it gets the first one
    (MADE / "type.json").write_text(json.dumps({**w, "racks": racks(w["SERVER"])})); print({k: (len(v), round(max(x for l in v for p in l for x, _ in p[0]), 2), sum(len(r) for l in v for p in l for r in p)) for k, v in w.items()}); rows = []
    for k, v in w.items():
        W = max(x for l in v for p in l for x, _ in p[0]); s = 1900 / W; im = np.full((int(s * 1.1) + 20, 1920, 3), 20, np.uint8)
        for i, l in enumerate(v):
            for p in l: cv2.fillPoly(im, [np.int32([[(x * s + 10) * 16, (s * 1.05 - y * s + 10) * 16] for x, y in r]) for r in p], [(255, 190, 90), (120, 220, 255)][i % 2], cv2.LINE_AA, 4)
        rows.append(im)
    cv2.imwrite(str(MADE / "look_type.png"), np.vstack(rows))
