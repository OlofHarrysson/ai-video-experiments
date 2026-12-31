# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""THIS made of stripes stands on a ground of thinner stripes, and in one frame nobody can tell them apart. Here the ground turns black: cd verse && uv run --script stripes.py"""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
im = cv2.imread(str(HERE / "output-designs/this-stripes.png"))
white = (im.min(-1) > 110)
run = np.zeros(white.shape, np.int32)  # how high the white is that a pixel stands in
down = np.zeros(white.shape[1], np.int32)
for y in range(white.shape[0]):
    down = np.where(white[y], down + 1, 0)
    run[y] = down
for y in range(white.shape[0] - 2, -1, -1):
    run[y] = np.where(white[y] & white[y + 1], run[y + 1], run[y])
where = np.zeros(white.shape, np.uint8)  # between the letters, roughly: only there is ground
for area in ([(0, 465), (290, 465), (250, 640), (130, 960), (0, 1250)], [(400, 940), (640, 940), (640, 1280), (560, 1330), (480, 1200)], [(840, 810), (1100, 810), (1080, 1000), (1030, 1230), (960, 1250), (880, 1010)],
             [(1290, 810), (1480, 810), (1420, 960), (1330, 1230), (1300, 1180), (1330, 980)], [(1630, 680), (1840, 680), (2010, 850), (1800, 950), (1720, 1080), (1760, 1300), (1680, 1090), (1640, 850)], [(2230, 500), (2560, 470), (2560, 1060), (2470, 850), (2330, 640)]):
    cv2.fillPoly(where, [np.array(area, np.int32)], 1)
thin = (white & (run <= 40) & (where > 0)).astype(np.uint8)
flat = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((7, 40), np.uint8))
flat = cv2.dilate(flat, np.ones((7, 25), np.uint8)) > 0
im[flat & (im.max(-1) - im.min(-1) < 60) & (run <= 40)] = 0
im[flat & (im.max(-1) - im.min(-1) < 60) & (im.max(-1) < 200)] = 0
cv2.imwrite(str(HERE / "output-plates/this-stripes.png"), im)
print(f"{flat.mean():.1%} of the picture turned black")
