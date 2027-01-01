"""The sixties letters of the drawn pause and play signs, laid flat: made/sign.json with every letter as an outline with its holes, sorted by word, in units of the sign (pause: each bar 1 wide and 2.1 high; play: 2.3 high, 2.62 to the tip).
uv run --no-project --with opencv-python-headless --with numpy --with shapely python sign_shapes.py"""
import json
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent; TAKES, MADE = HERE.parent / "output-takes", HERE / "made"; PX = 1400  # pixels to a unit


def load(name): im = cv2.imread(str(TAKES / f"{name}.png")).astype(np.float32) / 255; return im, im.shape[1] / 1920


def lay(im, k, quad, w, h):
    """A slanted face of the drawing seen straight on, w x h units."""
    a = np.float32(quad) * k; b = np.float32([[0, 0], [w, 0], [w, h], [0, h]]) * PX; return cv2.warpPerspective(im, cv2.getPerspectiveTransform(a, b), (int(w * PX), int(h * PX)), flags=cv2.INTER_CUBIC)


def smooth(c, far=9., turn=3.2):
    """Evenly spaced points, with the steps of the pixels taken out."""
    c = np.float64(c); d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]; n = max(12, int(d[-1] / far)); t = np.linspace(0, d[-1], n, endpoint=False); q = np.vstack([c, c[:1]]); p = np.stack([np.interp(t, d, q[:, i]) for i in (0, 1)], 1)
    g = np.exp(-.5 * (np.arange(-6, 7) / (turn / 2.2)) ** 2); g /= g.sum(); m = len(p); return sum(w * p[(np.arange(m) + j) % m] for j, w in zip(range(-6, 7), g))


def letters(m, h, edge=1.5, small=900):
    """Bright parts of a mask as polygons with holes, units, y up."""
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3.0); m = cv2.copyMakeBorder(m, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0); cs, hi = cv2.findContours((m > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); got = []
    if hi is None: return got
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or cv2.contourArea(c) < small: continue
        rings = [smooth(c[:, 0] - 4)]; j = hi[0][i][2]
        while j >= 0:
            if cv2.contourArea(cs[j]) > small / 3: rings.append(smooth(cs[j][:, 0] - 4))
            j = hi[0][j][0]
        got.append([[[round(float(x) / PX, 4), round(h - float(y) / PX, 4)] for x, y in r] for r in rings])
    return got


def soft(letter, air=0., r=.02):
    """The letter with air around it and every corner turned, outside and inside, like something cast in milk glass."""
    p = Polygon(letter[0], letter[1:]).buffer(0).buffer(-air - r, 24).buffer(2 * r, 24).buffer(-r, 24); p = max(p.geoms, key=lambda g: g.area) if p.geom_type == "MultiPolygon" else p
    return [[[round(x, 4), round(y, 4)] for x, y in r.simplify(.0006).coords[:-1]] for r in [p.exterior, *p.interiors]]


def pause():
    im, k = load("pause-2"); W, TOPS = 1., {"YOU": ([(481.5, 73.8), (886, 63.8), (887.7, 478.5), (487.7, 455.4)], 1.14), "COULD": ([(484.6, 453.8), (902.3, 483), (903, 790), (486.9, 738.5)], .96), "STOP": ([(1058, 64.6), (1626, 66), (1626.9, 527), (1061.5, 490.8)], 1.14), "THIS": ([(1061.5, 494.6), (1626.9, 528.5), (1625.4, 896), (1063, 814.6)], .96)}; got = {}
    for w, (q, h) in TOPS.items():
        f = lay(im, k, q, W, h); got[w] = [soft(l, .007) for l in letters(f[..., 1] > .66, h, small=2500)]
    return got


LOW = [(347, 959), (558, 947), (735, 934), (804, 929), (894, 902), (1063, 836), (1281, 745), (1731, 558)]  # the lower edge as it was drawn: flat at first. It is made straight, so that the sign is the one from every player


def play():
    im, k = load("play-2"); cv2.polylines(im, [np.int32(np.float32([(1588, 498), (1596, 536), (1600, 564), (1597, 612)]) * k)], False, (0, 0, 0), int(7 * k), cv2.LINE_AA); H, TIP = 2.3, 2.62; w, h = int((TIP + .02) * PX), int(H * PX); Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / PX; x = 347 + (1731 - 347) * X / TIP; up = 12.7 + (558 - 12.7) * X / TIP; down = np.interp(x[0], *zip(*LOW)).astype(np.float32); g = np.exp(-.5 * (np.arange(-240, 241) / 80) ** 2); down = np.convolve(np.pad(down, 240, "reflect", reflect_type="odd"), g / g.sum(), "valid")
    top, low = H / 2 * X / TIP, H - H / 2 * X / TIP; v = np.clip((Y - top) / np.maximum(low - top, .01), -.05, 1.05); f = cv2.remap(im, np.float32(x * k), np.float32((up + v * (down[None] - up)) * k), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = (f[..., 2] > .74) & (f[..., 0] > .52); m &= np.abs(Y - H / 2) < (H / 2 - .010) * (1 - X / TIP); return [soft(l, 0., .014) for l in letters(m, H, small=2500)]  # pink; the hall behind is yellow and red


if __name__ == "__main__":
    MADE.mkdir(exist_ok=True); p, t = pause(), play(); mid = lambda l: (np.mean([a for a, _ in l[0]]), np.mean([b for _, b in l[0]])); words = {"WHY": [], "DON'T YOU": [], "STOP IT": [], "IT?": []}
    for l in t:
        x, y = mid(l); words["WHY" if y > 1.5 else "DON'T YOU" if y > 1.0 else "STOP IT" if x < 1.3 else "IT?"].append(l)
    for n, (w, ls) in enumerate([*p.items(), *words.items()]):  # how deep inside its letter every place lies, .25 of a unit = white; a margin of .05 all round
        W, H = (1., 1.14 if n % 2 == 0 else .96) if n < 4 else (2.64, 2.3); Q = 500; m = np.zeros((int((H + .1) * Q), int((W + .1) * Q)), np.uint8)
        for l in ls: cv2.fillPoly(m, [np.int32([[(a + .05) * Q * 16, (H + .05 - b) * Q * 16] for a, b in r]) for r in l], 255, cv2.LINE_AA, 4)
        d = cv2.GaussianBlur(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / Q, (0, 0), 5); cv2.imwrite(str(MADE / f"deep_sign{n}.png"), np.uint16(np.clip(d / .25, 0, 1) * 65535))
    (MADE / "sign.json").write_text(json.dumps(dict(pause=p, play=words))); print({k: len(v) for k, v in p.items()}, {k: len(v) for k, v in words.items()})
    im = np.zeros((760, 1900, 3), np.uint8); C = [(80, 200, 255), (255, 160, 60), (120, 255, 120), (200, 120, 255), (255, 255, 255)]
    def draw(l, ox, oy, s, c): cv2.fillPoly(im, [np.int32([[ox + a * s, oy - b * s] for a, b in r]) for r in l], c, cv2.LINE_AA)
    for i, (w, ls) in enumerate(p.items()):
        for l in ls: draw(l, 60 + (i // 2) * 420, 360 if i % 2 == 0 else 690, 300, C[i])
    for i, ls in enumerate(words.values()):
        for l in ls: draw(l, 940, 720, 300, C[i])
    cv2.imwrite(str(MADE / "look_sign.png"), im)
