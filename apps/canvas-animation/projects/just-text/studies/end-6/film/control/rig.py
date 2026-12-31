"""The puppets: the drawing control-3 of end-4 cut at its joints, so every letter can be moved limb by limb.

parts() cuts once and keeps the result beside the drawings; Theatre.draw(poses) puts them together again.
A pose is (x, y, turn, [(upper, lower), ...]): where the letter hangs, how it leans, and by how much each limb is turned from the drawing, in radians.
"""
from math import cos, hypot, pi, sin
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
DRAWING = HERE.parents[2] / "end-4/output-designs/control-3.png"

# letter: its two eyelets, then its limbs as (joint at the body, middle joint, far end)
LIMBS = {
    "C": ([(162, 480), (320, 468)], [((90, 685), (46, 788), (65, 960)), ((323, 623), (381, 666), (440, 590)), ((215, 962), (196, 1067), (205, 1225)), ((325, 958), (393, 1008), (372, 1140))]),
    "O": ([(606, 488), (729, 488)], [((516, 738), (487, 832), (500, 960)), ((783, 753), (799, 848), (789, 970)), ((618, 962), (621, 1062), (625, 1230)), ((688, 962), (689, 1062), (688, 1230))]),
    "N": ([(965, 472), (1120, 476)], [((902, 578), (825, 493), (830, 365)), ((1140, 716), (1189, 794), (1180, 930)), ((928, 950), (903, 1062), (915, 1220)), ((1083, 927), (1134, 1003), (1060, 1100))]),
    "T": ([(1303, 464), (1458, 464)], [((1254, 577), (1216, 623), (1262, 740)), ((1505, 577), (1542, 623), (1497, 740)), ((1345, 960), (1347, 1052), (1335, 1225)), ((1403, 960), (1401, 1052), (1410, 1225))]),
    "R": ([(1633, 474), (1803, 480)], [((1620, 709), (1577, 776), (1565, 910)), ((1668, 948), (1642, 1047), (1660, 1220)), ((1819, 929), (1856, 993), (1800, 1140))]),
    "o": ([(2027, 478), (2154, 474)], [((1963, 600), (1926, 499), (1940, 380)), ((2217, 600), (2257, 499), (2240, 390)), ((2019, 947), (1958, 1027), (1995, 1140)), ((2155, 949), (2188, 1079), (2160, 1220))]),
    "L": ([(2352, 474), (2422, 474)], [((2344, 693), (2298, 795), (2300, 950)), ((2375, 953), (2375, 1056), (2375, 1220)), ((2457, 953), (2459, 1056), (2457, 1220))]),
}
CELL = {"C": (0, 470), "O": (440, 850), "N": (780, 1212), "T": (1190, 1565), "R": (1530, 1885), "o": (1850, 2325), "L": (2265, 2560)}


def cut(img, p, a, b, half=48):
    """A black cut through joint p, along the line that halves the angle between its two neighbours."""
    u = np.subtract(a, p) / (hypot(*np.subtract(a, p)) + 1e-6)
    v = np.subtract(b, p) / (hypot(*np.subtract(b, p)) + 1e-6)
    m = u + v
    if hypot(*m) < .35:
        m = np.array([-u[1], u[0]])
    m = m / hypot(*m) * half
    cv2.line(img, tuple(int(x) for x in np.subtract(p, m)), tuple(int(x) for x in np.add(p, m)), 0, 3)


def parts():
    img = cv2.cvtColor(cv2.imread(str(DRAWING)), cv2.COLOR_BGR2RGB).astype(np.int32)
    r, g = img[..., 0], img[..., 1]
    white, solid = g > 128, r > 128
    out = {}
    for name, (eyes, limbs) in LIMBS.items():
        x0, x1 = CELL[name]
        full = np.zeros(g.shape, np.uint8)
        full[:, x0:x1] = solid[:, x0:x1]
        full[:, x0:x1][(solid & ~white)[:, x0:x1] & (np.arange(1440)[:, None] < 520)] = 0  # strings and eyelets are drawn live
        if name in "CO":  # the hand of the C reaches into the column of the O
            full[550:650, x0:x1] = 0
            full[550:650, 0:507] = solid[550:650, 0:507] if name == "C" else 0
            if name == "O":
                full[550:650, 507:x1] = solid[550:650, 507:x1]
        full = cv2.morphologyEx(full, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        _, lab, stat, _ = cv2.connectedComponentsWithStats(full, connectivity=4)
        full = (lab == 1 + int(np.argmax(stat[1:, 4]))).astype(np.uint8)
        pieces, body, bad = [], full.copy(), []
        for s, e, h in limbs:
            c = full.copy()
            low = tuple(int(v) for v in np.add(s, np.subtract(e, s) / hypot(*np.subtract(e, s)) * (24 if e[1] > s[1] else 52)))  # past the armpit
            cut(c, low, s, e)
            cut(c, e, s, h)
            n, lab, stat, _ = cv2.connectedComponentsWithStats(c, connectivity=4)
            found = []
            for a, z in ((s, e), (e, h)):
                mid = np.add(np.multiply(a, .5), np.multiply(z, .5))
                y, x = np.where(c > 0)
                k = lab[y[(i := np.argmin((x - mid[0]) ** 2 + (y - mid[1]) ** 2))], x[i]]
                if stat[k, 4] > 24000:
                    bad.append((name, s, int(stat[k, 4])))
                m = (lab == k).astype(np.uint8)
                body[m > 0] = 0
                if a == s:
                    cv2.line(m, s, low, 1, 38)
                for p in (a, z)[: 2 if a == s else 1]:  # round ends, so a turned limb leaves no gap
                    cv2.circle(m, p, 19, 1, -1)
                found.append(m)
            pieces.append((s, e, h, *found))
        body = cv2.morphologyEx(body, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8))
        if name == "N":  # what is left of its shoulder
            body[:700, :894] = 0
        n, lab, stat, _ = cv2.connectedComponentsWithStats(body)
        body = (lab == 1 + int(np.argmax(stat[1:, 4]))).astype(np.uint8)
        if bad:
            print("not cut:", bad)
        out[name] = eyes, body, pieces
    return out


def crop(m):
    y, x = np.where(m > 0)
    x0, y0 = max(int(x.min()) - 3, 0), max(int(y.min()) - 3, 0)
    return (m[y0:y.max() + 4, x0:x.max() + 4] * 255).astype(np.uint8), (x0, y0)


def spin(p, a):
    """Turn by a round p, as a 3x3."""
    c, s = cos(a), sin(a)
    return np.array([[c, -s, p[0] - c * p[0] + s * p[1]], [s, c, p[1] - s * p[0] - c * p[1]], [0, 0, 1]])


class Theatre:
    def __init__(self):
        p = parts()
        pt = lambda n: p[n]
        self.parts = {n: (e, crop(b), [(s, m, h, crop(u), crop(l)) for s, m, h, u, l in q]) for n, (e, b, q) in p.items()}
        # I and ? borrow the limbs of the T
        eyes, _, limbs = pt("T")
        body = np.zeros((1440, 2560), np.uint8)
        cv2.fillPoly(body, [np.array([(1262, 490), (1496, 486), (1500, 610), (1446, 612), (1442, 840), (1500, 842), (1502, 962), (1258, 962), (1262, 842), (1318, 840), (1314, 612), (1260, 610)])], 1)
        self.parts["I"] = [(1310, 474), (1450, 472)], crop(body), [(s, m, h, crop(u), crop(l)) for s, m, h, u, l in limbs]
        body = np.zeros((1440, 2560), np.uint8)
        cv2.ellipse(body, (1380, 610), (92, 88), 0, 190, 410, 1, 72)
        cv2.fillPoly(body, [np.array([(1436, 655), (1466, 720), (1418, 762), (1418, 830), (1338, 830), (1340, 735), (1392, 690)])], 1)
        cv2.circle(body, (1379, 912), 52, 1, -1)
        self.parts["?"] = [(1322, 484), (1436, 484)], crop(body), [(s, m, h, crop(u), crop(l)) for s, m, h, u, l in limbs]
        self.parts["?"][2][:] = [((1290, 590), *[np.add(q, (36, 13)) for q in limbs[0][1:3]], *[(c[0], (c[1][0] + 36, c[1][1] + 13)) for c in map(crop, limbs[0][3:])]),
                                 ((1470, 590), *[np.add(q, (-35, 13)) for q in limbs[1][1:3]], *[(c[0], (c[1][0] - 35, c[1][1] + 13)) for c in map(crop, limbs[1][3:])]),
                                 *self.parts["I"][2][2:]]

    def draw(self, cast, size=(2560, 1440), grow=2):
        """cast: [(letter, scale, x, y, turn, limb turns)], x and y in design pixels from the middle for the point between the eyelets.
        Returns white, red (joints) and the places of the eyelets on screen."""
        w, h = size
        white, red, hooks = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), []
        k0 = w / 2560
        for name, scale, x, y, turn, bends in cast:
            eyes, body, limbs = self.parts[name]
            mid = np.mean(eyes, 0)
            root = np.array([[k0 * scale, 0, k0 * (x + 1280)], [0, k0 * scale, k0 * (y + 720)], [0, 0, 1]]) @ spin((0, 0), turn) @ np.array([[1, 0, -mid[0]], [0, 1, -mid[1]], [0, 0, 1.0]])
            self.put(white, body, root)
            dots = []
            for (s, m, e, upper, lower), (a, b) in zip(limbs, bends):
                one = root @ spin(s, a)
                two = one @ spin(m, b)
                self.put(white, lower, two, edge=True)
                self.put(white, upper, one, edge=True)
                dots += [one @ (*s, 1), one @ (*m, 1)]
            for d in dots:
                cv2.circle(red, (int(d[0] * 16), int(d[1] * 16)), int(14.5 * scale * k0 * 16), 1.0, -1, cv2.LINE_AA, 4)
            hooks.append([tuple((root @ (*e, 1))[:2] / k0 - (1280, 720)) for e in eyes])
        return white, red, hooks

    def put(self, canvas, part, matrix, edge=False):
        mask, (x0, y0) = part
        h, w = mask.shape
        m = matrix @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
        c = (m @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.0]]))[:2]
        a, b = np.floor(c.min(1)).astype(int) - 9, np.ceil(c.max(1)).astype(int) + 9
        a, b = np.maximum(a, 0), np.minimum(b, (canvas.shape[1], canvas.shape[0]))
        if (b <= a).any():
            return
        m = m.copy()
        m[:2, 2] -= a
        x = cv2.warpAffine(mask, m[:2], tuple(int(v) for v in b - a), flags=cv2.INTER_AREA if abs(m[0, 0]) < .5 else cv2.INTER_LINEAR).astype(np.float32) / 255
        roi = canvas[a[1]:b[1], a[0]:b[0]]
        if edge:  # a black rim lets a limb be seen in front of its own body
            roi *= 1 - cv2.dilate(x, np.ones((11, 11), np.uint8))
        np.maximum(roi, x, out=roi)


if __name__ == "__main__":
    import sys, time
    t = Theatre()
    g = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    t0 = time.time()
    cast = [(n, .8, -1080 + 305 * i, -300, .1 * g, [(g * (-1) ** j, -g * (-1) ** j) for j in range(len(t.parts[n][2]))]) for i, n in enumerate("CONTRoL?")]
    a, r, hooks = t.draw(cast)
    print(time.time() - t0)
    cv2.imwrite(sys.argv[1], (np.dstack([a * (1 - r)] * 2 + [np.maximum(a, r)]) * 255).astype(np.uint8))
