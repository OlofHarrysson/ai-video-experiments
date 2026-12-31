# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Four drawings prepared: uv run --script parts.py

bowl-whole.png    the bowl a little smaller, so that all of LIKE is in the picture; it has a foot and stands on a table (red)
eye-above.png     what is above the eye: the lashes that leave the frame run out into points, so that the lid can come down
laugh-bare.png    the teeth without the end of the axle, which turns
door-ids.png      which brick of the wall every place belongs to (16 times its number): THERE 1 to 5, IS NO 6 to 9, DOOR 10 to 13"""
from pathlib import Path

import cv2
import numpy as np

PLATES = Path(__file__).resolve().parent / "output-plates"

x = cv2.imread(str(PLATES / "like-bowl.png"))  # blue, green, red
spot = np.zeros(x.shape[:2], np.uint8)
cv2.circle(spot, (1280 + 790, 720 + 134), 222, 1, -1)
x[(spot > 0) & (x.max(-1) > 100)] = (0, 255, 0)  # the place of the full stop
SMALL, TOP = .845, 0
w, h = round(2560 * SMALL), round(1440 * SMALL)
bowl = np.zeros_like(x) + np.uint8((255, 0, 0))
bowl[TOP:TOP + h, (2560 - w) // 2:(2560 + w) // 2] = cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA)
foot = TOP + h
white = np.where(bowl[foot - 3].min(-1) > 200)[0]
bowl[foot - 4:foot + 34, white.min():white.max() + 1] = 255
bowl[foot + 34:] = (0, 0, 255)
cv2.imwrite(str(PLATES / "bowl-whole.png"), bowl)
print("foot", foot - 720, "from", white.min() - 1280, "to", white.max() - 1280)

x = cv2.imread(str(PLATES / "laugh-ing.png"))
x[720 - 50:720 + 26, 1280 + 1150:] = np.where(x[720 - 50:720 + 26, 1280 + 1150:].max(-1, keepdims=True) < 200, (255, 0, 0), x[720 - 50:720 + 26, 1280 + 1150:])
cv2.imwrite(str(PLATES / "laugh-bare.png"), x)

x = cv2.imread(str(PLATES / "eye-lid.png"))
black = x.max(-1) < 128
above, k = np.zeros((1440 * 4, 2560 * 4), np.uint8), 4


def runs(row):
    edge = np.flatnonzero(np.diff(np.r_[0, black[row].astype(int), 0]))
    return list(zip(edge[::2], edge[1::2]))


for l, r in runs(4):
    low = next(((a, b) for a, b in runs(44) if a < r + 20 and b > l - 20), (l - 8, r + 8))
    lean, wide, wider = ((l + r) - sum(low)) / 2 / 40, r - l, max(low[1] - low[0], r - l + 6)
    long = min(wide / (wider - wide) * 40, 330)
    tip = (l + r) / 2 + lean * long
    cv2.fillPoly(above, [np.array([(l * k, 1444 * k), (r * k, 1444 * k), (tip * k, (1440 - long) * k)], np.int32)], 255)
above = cv2.resize(above, (2560, 1440), interpolation=cv2.INTER_AREA)[..., None] / 255
cv2.imwrite(str(PLATES / "eye-above.png"), (np.array((0, 255, 0)) * (1 - above)).astype(np.uint8))

yy, xx = np.mgrid[-720:720, -1280:1280].astype("f4") + .5
arch = np.interp(xx[0], [-1280, -1180, -1000, -800, -636, -400, -300, -150, -20, 290, 562, 800, 1000, 1180, 1280], [125, 20, -118, -234, -294, -361, -386, -395, -399, -386, -308, -230, -112, 20, 135])
floor = np.interp(xx[0], [-1280, -640, -400, 0, 400, 590, 1280], [158, 156, 142, 124, 134, 152, 158])


def side(a, b):
    """True right of the line from a (above) to b (below)."""
    return xx > a[0] + (yy - a[1]) * (b[0] - a[0]) / (b[1] - a[1])


first = 1 + (xx > -800).astype(int) + (xx > -298) + (xx > 293) + (xx > 799)
second = 6 + side((-634, -290), (-464, 130)).astype(int) + side((-17, -396), (-34, 118)) + side((563, -305), (384, 125))
third = 10 + (xx > -632).astype(int) + (xx > 2) + (xx > 583)
ids = np.where(yy < arch, first, np.where(yy < floor, second, third)).astype(np.uint8)
cv2.imwrite(str(PLATES / "door-ids.png"), np.dstack([ids * 16] * 3))
