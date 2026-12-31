# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Three drawings taken apart: uv run --script parts.py

owl-head.png, owl-body.png   DO, which is its head, and the owl without it
puppet-bare.png   the puppet without the dark of its mouth, so that its jaws can move
door-ids.png      which brick of the wall every place belongs to (16 times its number): THERE 1 to 5, IS NO 6 to 9, DOOR 10 to 13"""
from pathlib import Path

import cv2
import numpy as np

PLATES = Path(__file__).resolve().parent / "output-plates"

x = cv2.imread(str(PLATES / "talking-puppet.png"))
black = (x.max(-1) < 128).astype(np.uint8)
n, lab = cv2.connectedComponents(black, connectivity=4)
mouth = cv2.dilate((lab == lab[60 + 720, -600 + 1280]).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
white = x.min(-1) > 200
x[mouth & ~white] = (0, 255, 0)
cv2.imwrite(str(PLATES / "puppet-bare.png"), x)

x = cv2.imread(str(PLATES / "know-owl.png"))
blue = ((x[..., 0] > 127) & (x[..., 1] < 127) & (x[..., 2] < 127)).astype(np.uint8)
n, lab = cv2.connectedComponents(blue, connectivity=4)
head = (lab == lab[720 - 400, 1280 - 740]).astype(np.uint8)
edge, _ = cv2.findContours(head, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(head, edge, -1, 1, -1)
soft = cv2.dilate(head, np.ones((3, 3), np.uint8)) > 0
only, body = x.copy(), x.copy()
only[~soft] = (0, 255, 0)
body[cv2.dilate(head, np.ones((7, 7), np.uint8)) > 0] = (0, 255, 0)
cv2.imwrite(str(PLATES / "owl-head.png"), only)
cv2.imwrite(str(PLATES / "owl-body.png"), body)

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
