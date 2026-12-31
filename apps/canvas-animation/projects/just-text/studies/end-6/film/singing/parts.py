# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "scipy", "scikit-fmm"]
# ///
"""Plates made out of others.

out-head: the word OUT is a hole through a head; print the hole as the green plate, so that the head can be whole first.
i-quiet: the I with its open throat before any sound has come out of it; i-voice.npy: how far each place in the voice is from the throat, along the voice, 0 to 1.
stop-letters: S, T and P without the O and the thumb that cover them."""
from pathlib import Path

import cv2
import numpy as np
import skfmm
from scipy.ndimage import distance_transform_edt, gaussian_filter

plates = Path(__file__).resolve().parent / "output-plates"
WHITE, BLUE, BLACK, GREEN = (255, 255, 255), (255, 0, 0), (0, 0, 0), (0, 255, 0)

x = cv2.imread(str(plates / "out-hole.png"))
white = (x.min(2) > 127).astype(np.uint8)
white[905:950, 188:192] = 0  # the lips; behind them the O begins
_, part = cv2.connectedComponents(white, connectivity=4)
hole = np.isin(part, [part[y, x] for y, x in ((950, 330), (1300, 1230), (1300, 2100), (200, 2000)) if part[y, x]]).astype(np.uint8)
hole = cv2.dilate(hole, np.ones((3, 3), np.uint8))
x[(hole > 0) & (np.arange(x.shape[1]) > 191)] = GREEN
x[:, 2556:] = WHITE  # the back of the head ends inside the picture
cv2.imwrite(str(plates / "out-head.png"), x)

x = cv2.imread(str(plates / "i-throat.png")).astype(int)
voice = cv2.dilate(((x[..., 1] - np.maximum(x[..., 0], x[..., 2])) > 60).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
Y, X = np.mgrid[:1440, :2560]
white, blue = (x.min(2) > 127) & ~voice, (x[..., 0] - x[..., 1] > 127) & ~voice
rim, lip = {}, {}  # where the I ends on the right, in the rows where it can be seen; where its mouth begins on the left
for y in range(170, 780):
    run = np.where(white[y, 600:800])[0]
    if y > 330 and len(run) and not voice[y, 600 + run[-1] + 4]:
        rim[y] = 600 + run[-1]
    lip[y] = 400 + np.where(~white[y, 400:577] & ~blue[y, 400:577])[0][0]
rim, lip = (np.interp(np.arange(1440), list(d), list(d.values()))[:, None] for d in (rim, lip))
mouth = (X >= lip) & (X <= 2 * 578.5 - lip)  # it is the same on both sides
quiet = x.astype(np.uint8)
quiet[voice] = BLUE
side = (Y > 330) & (Y < 760) & (X > 600) & (X < 800)
quiet[side & (X <= rim) & ~mouth] = WHITE
quiet[voice & mouth] = BLACK
cv2.imwrite(str(plates / "i-quiet.png"), cv2.medianBlur(quiet, 5))

small = cv2.resize(voice.astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA) > 0
y, x = np.where(small)
first = np.argmin(np.hypot(x - 229, y - 253))
start = np.ones(small.shape)
start[y[first], x[first]] = -1
far = np.ma.filled(skfmm.distance(np.ma.MaskedArray(start, ~small)), np.nan)
near = distance_transform_edt(~np.isfinite(far), return_distances=False, return_indices=True)
far = gaussian_filter(far[near[0], near[1]], 3)
np.save(plates / "i-voice.npy", (far / far[small].max()).astype(np.float32))
print("the voice is", round(float(far[small].max()) * 2), "pixels long")

x = cv2.imread(str(plates / "stop-thumb.png")).astype(int)
thumb = cv2.dilate(((x[..., 1] - x[..., 0] > 60) | (x[..., 2] - x[..., 0] > 60)).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
white = ((x.min(2) > 127) & ~thumb).astype(np.uint8)
_, part = cv2.connectedComponents(white, connectivity=4)
o = cv2.dilate((part == part[1240, 1361]).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
slit = (x.max(2) < 128) & (Y > 1200) & (X > 700) & (X < 2000)
out = x.astype(np.uint8)
out[thumb | o | cv2.dilate(slit.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = BLUE
for points in ([(585, 1150), (585, 1420), (634, 1420), (634, 1400), (638, 1260), (638, 1210)], [(2100, 1190), (2120, 1160), (2140, 1420), (2085, 1420), (2080, 1400), (2084, 1240), (2082, 1210)]):
    cv2.fillPoly(out, [np.array(points)], WHITE, cv2.LINE_AA)  # the bites the flat O takes out of its neighbours
cv2.imwrite(str(plates / "stop-letters.png"), out)
