"""Shapes for the concert (s_crowd.py): arms and people cut out of the drawn silhouettes, and block letters whose rows are all equally wide. Writes made/crowd.json and, per row, a picture of how deep inside the letters every place lies.
uv run --no-project --with opencv-python-headless --with numpy --with shapely python crowd_shapes.py"""
import json
from pathlib import Path

import cv2
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent; TAKES, MADE = HERE.parent / "output-takes", HERE / "made"


def outlines(m, scale, eps=.8):
    """Black parts of a mask as rings, in units of the picture's height, y up from its lower edge."""
    m = cv2.GaussianBlur(m, (0, 0), 1.1); got = []
    for c in cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(c) < 4000: continue
        p = c[:, 0].astype(np.float32); k = np.ones(7) / 7; p = np.stack([np.convolve(np.r_[p[-3:, i], p[:, i], p[:3, i]], k, "valid") for i in (0, 1)], 1); q = cv2.approxPolyDP(p[:, None].astype(np.float32), eps, True)[:, 0]
        got.append([[round(float(x) / scale, 5), round(1 - float(y) / scale, 5)] for x, y in q])
    return sorted(got, key=lambda r: min(x for x, _ in r))


def arms():
    got = []
    for f in sorted(TAKES.glob("arms-?.png")):
        g = cv2.imread(str(f), 0); h = g.shape[0]
        for r in outlines(255 - g, h):
            foot = [x for x, y in r if y < .02]; mid = (min(foot) + max(foot)) / 2; w = (max(foot) - min(foot)) / 2
            got.append(dict(wide=w, ring=[[x - mid, y if y > .012 else -.5] for x, y in r]))  # the lower end goes on below the picture
    return got


GOOD = [0, 1, 2, 3, 5, 6, 7, 8, 9, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]  # the others have lost half of their hair


def people():
    """A row of heads from behind, cut between the heads; shoulders fall off towards the cut."""
    got = []
    for f in sorted(TAKES.glob("heads-?.png")):
        g = 255 - cv2.imread(str(f), 0); h, w = g.shape; g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); top = np.array([np.argmax(g[:, x] > 127) if (g[:, x] > 127).any() else h for x in range(w)]); soft = cv2.GaussianBlur(top.astype(np.float32)[None], (0, 0), 9)[0]
        low = [x for x in range(30, w - 30) if soft[x] == soft[max(0, x - 55):x + 56].max()]; cuts = [0] + low + [w]
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 70: continue
            m = np.zeros_like(g); m[:, a:b] = g[:, a:b]; mid = (a + b) / 2
            for edge, way in ((a, -1), (b, 1)):  # round shoulders instead of the cut
                x = np.arange(w); e0 = min(max(edge, 0), w - 1); y0 = soft[e0]; far = (x - edge) * way; inside = (far > -60) & (far < 46); fall = y0 - 8 + ((far + 60) / 106) ** 2 * 170
                for xx in x[inside]: m[int(min(h, max(fall[xx], top[xx] if (xx >= a and xx < b) else 0))):, xx] = 255; m[:int(min(h, fall[xx])), xx] = 0 if far[xx] >= 0 else m[:int(min(h, fall[xx])), xx]
            m[h - 3:, :] = np.where(m[h - 6:h - 3, :].max(0) > 0, 255, 0)
            r = outlines(m, h)
            if not r: continue
            r = max(r, key=len); ys = max(y for _, y in r); r = [(x - mid / h, y if y > .012 else -.6) for x, y in r]; x0, x1 = min(x for x, _ in r), max(x for x, _ in r)
            body = Polygon(r).buffer(0).union(rr(x0, -.6, x1, ys - .185, .1)); body = max(body.geoms, key=lambda g: g.area) if body.geom_type == "MultiPolygon" else body; got.append(dict(top=ys, ring=[[round(x, 5), round(y, 5)] for x, y in body.exterior.coords[:-1]]))
    return [got[i] for i in GOOD]


# ---- block letters: one unit high, as wide as the row needs them --------------------------------------------------------------------------
def rr(x0, y0, x1, y1, r): r = min(r, (x1 - x0) / 2.01, (y1 - y0) / 2.01); return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=24)
def cut(x0, y0, x1, y1, r=.05): return rr(x0, y0, x1, y1, r)


SLOT = .115


def letter(c, w):
    s = SLOT
    if c == "O": a = .36 if w < 1.6 else .46; return rr(0, 0, w, 1, .36) - rr(a, .5 - .165, w - a, .5 + .165, .075)
    if c == "S": a = .34; return rr(0, 0, w, 1, .34) - cut(a, .625, w + .2, .625 + s) - cut(-.2, .375 - s, w - a, .375)
    if c == "E": a = .40; return (rr(0, 0, w, 1, .05) - cut(a, .635, w + .2, .635 + s, .035) - cut(a, .365 - s, w + .2, .365, .035)) - box(w - .07, .30, w + .1, .70)
    if c == "N":
        a = .44; d = .30; return rr(0, 0, w, 1, .05) - Polygon([(a + d, 1.01), (w - a, 1.01), (w - a, .36)]) - Polygon([(a, -.01), (a, .64), (w - a - d, -.01)])
    if c == "M":
        a = .35; n = .225; m = w / 2; return rr(0, 0, w, 1, .05) - Polygon([(m - n, 1.01), (m + n, 1.01), (m, .47)]) - Polygon([(a, -.01), (a, .56), (a + .205, -.01)]) - Polygon([(w - a, -.01), (w - a, .56), (w - a - .205, -.01)])
    if c == "A": a = .46; return (rr(0, 0, w, 1, .36) | box(0, 0, w, .5)) - rr(a, .50, w - a, .50 + .19, .07) - cut(a, -.2, w - a, .245, .035)
    if c == "Y":
        m = w / 2; t = .27; return Polygon([(0, 1), (.60, 1), (m, .66), (w - .60, 1), (w, 1), (m + t, .33), (m + t, 0), (m - t, 0), (m - t, .33)])
    raise KeyError(c)


ROWS = {"SOME": [1.22, 1.30, 1.62, 1.20], "ANY": [1.72, 1.86, 2.10], "ONE": [1.92, 1.98, 1.78], "NO": [2.90, 2.96]}
WIDE, GAP = 5.55, .065


def row(word):
    w = ROWS[word]; k = (WIDE - GAP * (len(w) - 1)) / sum(w); x = 0; got = []
    for c, v in zip(word, w):
        p = letter(c, v * k).buffer(-.018).buffer(.036, quad_segs=12).buffer(-.018, quad_segs=12); got.append(affinity.translate(p, x - WIDE / 2, 0)); x += v * k + GAP
    return got


def rings(ps):
    got = []
    for p in ps:
        for q in (p.geoms if p.geom_type == "MultiPolygon" else [p]): got += [[[round(x, 5), round(y, 5)] for x, y in r.coords[:-1]] for r in (q.exterior, *q.interiors)]
    return got


def deep(word, ps, N=360):
    """Distance from the edge of the letter, .5 of a unit = white. N pixels per unit; the picture has a margin of .1."""
    w, h = int((WIDE + .2) * N), int(1.2 * N); m = np.zeros((h * 2, w * 2), np.uint8)
    for p in ps:
        one = np.zeros_like(m); cv2.fillPoly(one, [np.int32([[(x + WIDE / 2 + .1) * 2 * N, (1.1 - y) * 2 * N] for x, y in p.exterior.coords])], 255)
        for q in p.interiors: cv2.fillPoly(one, [np.int32([[(x + WIDE / 2 + .1) * 2 * N, (1.1 - y) * 2 * N] for x, y in q.coords])], 0)
        m |= one
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / (2 * N); d = cv2.GaussianBlur(d, (0, 0), 6); d = cv2.resize(d, (w, h), interpolation=cv2.INTER_AREA); cv2.imwrite(str(MADE / f"deep_{word}.png"), np.uint16(np.clip(d / .5, 0, 1) * 65535)); return m


if __name__ == "__main__":
    MADE.mkdir(exist_ok=True); A, P = arms(), people(); rows = {w: row(w) for w in ROWS}; (MADE / "crowd.json").write_text(json.dumps(dict(arms=A, people=P, rows={w: rings(v) for w, v in rows.items()}, wide=WIDE)))
    print(len(A), "arms", len(P), "people"); sheet = [cv2.resize(deep(w, v), (1000, 1000 * 12 // 58)) for w, v in rows.items()]; cv2.imwrite(str(MADE / "look.png"), np.vstack(sheet))
    im = np.zeros((700, 2600), np.uint8)
    for i, p in enumerate(P[:13]): cv2.fillPoly(im, [np.int32([[100 + i * 195 + x * 600, 690 - y * 600] for x, y in p["ring"]])], 120 + 10 * (i % 2) * 8)
    cv2.imwrite(str(MADE / "look_people.png"), im)
