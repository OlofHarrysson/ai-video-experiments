"""The words cut out of the three drums of s_lock.py, as outlines one unit high: made/lock.json. uv run --no-project --with fonttools --with shapely python lock_shapes.py"""
import json
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent; FONT = TTFont(HERE.parent.parent.parent / "fonts/BigShouldersStencilDisplay-Black.ttf"); GS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap(); TALL = FONT["OS/2"].sCapHeight
WORDS = [["I’M"], ["LOCKED", "TUCKED", "WALLED", "LOGGED", "FENCED"], ["IN", "OUT"]]


def flat(name, n=10):
    """Rings of a glyph, its curves cut into short lines."""
    pen = DecomposingRecordingPen(GS); GS[name].draw(pen); rings, r = [], []
    for op, a in pen.value:
        if op == "moveTo": r = [a[0]]
        elif op == "lineTo": r.append(a[0])
        elif op == "qCurveTo":
            pts = list(a); p0 = r[-1]; on = []
            for i in range(len(pts) - 1): c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); on.append((c, e))
            for c, e in on:
                for k in range(1, n + 1): t = k / n; r.append(tuple((1 - t) ** 2 * p0[j] + 2 * t * (1 - t) * c[j] + t * t * e[j] for j in (0, 1)))
                p0 = e
        elif op == "curveTo":
            p0 = r[-1]
            for k in range(1, n + 1): t = k / n; r.append(tuple((1 - t) ** 3 * p0[j] + 3 * t * (1 - t) ** 2 * a[0][j] + 3 * t * t * (1 - t) * a[1][j] + t ** 3 * a[2][j] for j in (0, 1)))
        elif op in ("closePath", "endPath"): rings.append(r)
    return rings


def word(w, track=14):
    x, got = 0, []
    for c in w:
        g = CMAP[ord(c)]; holes = [q for p in (Polygon(r).buffer(0) for r in flat(g)) for q in (p.geoms if p.geom_type == "MultiPolygon" else [p])]
        if c == "L": stem, foot = sorted(holes, key=lambda q: q.bounds[0]); holes = [unary_union([stem, foot, box(stem.bounds[2] - 1, 0, foot.bounds[0] + 1, foot.bounds[3])])]  # nothing would fall out of an L, and with a bridge it reads as I.
        for q in holes:
            q = q.buffer(-4).buffer(8, quad_segs=6).buffer(-4, quad_segs=6)  # corners as a cutter leaves them
            got.append([[(a + x) / TALL, b / TALL] for a, b in list(q.exterior.coords)[:-1]])
        x += GS[g].width + track
    lo, hi = min(a for r in got for a, _ in r), max(a for r in got for a, _ in r); return dict(text=w, wide=round(hi - lo, 5), rings=[[[round(a - (lo + hi) / 2, 5), round(b, 5)] for a, b in r] for r in got])


if __name__ == "__main__":
    d = [[word(w) for w in ws] for ws in WORDS]; (HERE / "made/lock.json").write_text(json.dumps(d)); print([[(w["text"], w["wide"], len(w["rings"])) for w in ws] for ws in d])
