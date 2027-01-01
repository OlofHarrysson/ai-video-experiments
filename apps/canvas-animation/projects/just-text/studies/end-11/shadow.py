# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""YOU COULD STOP THIS: takes the shadow off the wall, so that it can move on its own: uv run --script shadow.py
output-plates/you_shadow/0.png the standing figure, 1.png the reaching one (white: in the shadow); wall.png: the whole wall as it looks in the shadow;
outline.json: both outlines with the same number of points, so that one turns into the other by moving every point to its partner."""
import json
from pathlib import Path
import cv2, numpy as np
P = Path(__file__).resolve().parent / "output-plates"; out = P / "you_shadow"; out.mkdir(exist_ok=True); F = np.float32
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(F)
get = lambda i: lin(cv2.resize(cv2.imread(str(P / f"you_could/{i}.png")), (1920, 1080), interpolation=cv2.INTER_AREA).astype(F) / 255)
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
empty, stand, reach = get(1), get(0), get(3); r = lambda a: np.clip(blur(a.mean(2), 1) / (blur(empty.mean(2), 1) + .004), 0, 1)
ra, rb = r(stand), r(reach)
def draw(points): m = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(m, [np.int32(points)], 255, cv2.LINE_AA); return m > 127
def biggest(m): n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); return (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
y, x = np.mgrid[0:1080, 0:1920].astype(F); floor = y > 905 + .188 * x  # the floor below the wall keeps its own dark
# the edges that cross the letters are drawn by hand, the head and everything else comes from the picture
body = draw([(322, 318), (215, 386), (105, 446), (20, 520), (0, 560), (0, 1080), (1800, 1080), (1706, 900), (1676, 700), (1590, 590), (1400, 510), (1250, 452), (1100, 384), (870, 352), (640, 350), (560, 330)])
head = (ra < .5) & (y < 352) & (x > 285) & (x < 800); full = biggest(body | head)
zone = draw([(0, 516), (100, 515), (170, 506), (236, 490), (330, 487), (400, 474), (530, 458), (600, 451), (740, 434), (880, 423), (940, 414), (1000, 411), (1040, 418), (1072, 444), (1094, 482), (1094, 594), (1330, 596), (1400, 592), (1470, 595), (1566, 600), (1578, 600), (1600, 714), (1626, 764), (1644, 810), (1645, 862), (1626, 908), (1590, 936), (1500, 960), (0, 960)])  # nothing but the letters: near its edge the drawn shadow is lighter
letters = cv2.dilate(((ra > .135 + .10 * np.clip((340 - x) / 260, 0, 1)) & (cv2.erode(full, np.ones((31, 31), np.uint8)) > 0) & (y > 486 - .09 * (x - 100)) & (y < 826 + .077 * (x - 100)) & (x > 88) & zone).astype(np.uint8), np.ones((9, 9), np.uint8))
arm = [(300, 212), (186, 212), (90, 262), (0, 330), (0, 1080), (660, 1080), (632, 900), (628, 745), (640, 740), (856, 742), (1080, 746), (1280, 748), (1330, 742), (1372, 756), (1396, 786), (1412, 806), (1450, 818), (1490, 806), (1508, 776), (1500, 752), (1540, 752), (1600, 762), (1632, 762), (1640, 750), (1630, 738), (1560, 706), (1480, 672), (1400, 646), (1325, 634), (1080, 556), (878, 478), (760, 436), (632, 398), (560, 360)]
body = biggest(draw(arm) | ((rb < .5) & (y < 430) & (x > 320) & (x < 1120)))
a = blur(full.astype(F), 5); b = blur(body.astype(F), 5); cv2.imwrite(str(out / "0.png"), (a * 255).astype(np.uint8)); cv2.imwrite(str(out / "1.png"), (b * 255).astype(np.uint8))
wall = float(np.median(ra[(cv2.erode(full, np.ones((61, 61), np.uint8)) > 0) & (letters == 0) & ~floor])); ink = float(np.median(ra[cv2.erode(letters, np.ones((15, 15), np.uint8)) > 0])); print("wall in the shadow", round(wall, 3), "letters", round(ink, 3))
tint = [float(np.median((stand[..., c] / (empty[..., c] + 1e-3))[(cv2.erode(full, np.ones((61, 61), np.uint8)) > 0) & (letters == 0) & ~floor])) for c in range(3)]
k = np.clip(blur(cv2.dilate(letters, np.ones((5, 5), np.uint8)).astype(F), 2), 0, 1)[..., None]; dark = np.minimum(stand, empty * .6) * k + empty * F(tint) * (1 - k)  # only the letters come from the drawing with the figure
s = np.where(dark <= .0031308, 12.92 * dark, 1.055 * np.power(np.maximum(dark, 1e-9), 1 / 2.4) - .055); cv2.imwrite(str(out / "wall.png"), (np.clip(s, 0, 1) * 255 + .5).astype(np.uint8))

# the two outlines, cut at places that belong together (the same place of the body); below the frame the arm of the standing figure is the arm of the reaching one, lower down
MARKS = [((0, 1079), (0, 1079)), ((0, 552), (0, 328)), ((338, 312), (350, 214)), ((380, 0), (388, 0)), ((771, 0), (1055, 0)), ((775, 38), (1019, 58)), ((732, 70), (968, 63)), ((717, 140), (943, 160)), ((728, 200), (960, 245)), ((697, 222), (908, 264)), ((663, 300), (853, 355)),
         ((640, 332), (805, 402)), ((602, 337), (643, 388)), ((870, 352), (760, 434)), ((1100, 384), (1080, 556)), ((1400, 510), (1325, 634)), ((1590, 590), (1480, 672)), ((1676, 700), (1560, 706)), ((1706, 900), (1630, 738)), ((1799, 1079), (1638, 752))]


def along(c, p, q, n):
    """n points at even distances along the outline c from p to q (straight along the edge of the frame)."""
    i, j = (int(np.abs(c - np.float32(z)).sum(1).argmin()) for z in (p, q)); a = c[i:j + 1] if j >= i else np.r_[c[i:], c[:j + 1]]
    if p[1] == q[1] == 0: a = np.float32([p, q])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]; return np.stack([np.interp(np.linspace(0, d[-1], n), d, a[:, k]) for k in (0, 1)], 1)


def outline(m):
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(F); return c if cv2.contourArea(c, oriented=True) > 0 else c[::-1]


ca, cb = outline(full), outline(body); A, B = [], []
for (p0, q0), (p1, q1) in zip(MARKS, MARKS[1:]):
    n = max(3, int(max(np.hypot(p1[0] - p0[0], p1[1] - p0[1]), np.hypot(q1[0] - q0[0], q1[1] - q0[1])) / 4)); A.append(along(ca, p0, p1, n)); B.append(along(cb, q0, q1, n))
under = along(cb, MARKS[-1][1], (660, 1079), 420); B.append(under); A.append(np.stack([under[:, 0] + 160 * np.clip((under[:, 0] - 640) / 1000, 0, 1), under[:, 1] + 360], 1))
(out / "outline.json").write_text(json.dumps([np.round(np.concatenate(z), 1).tolist() for z in (A, B)])); print("outline", len(np.concatenate(A)), "points")
