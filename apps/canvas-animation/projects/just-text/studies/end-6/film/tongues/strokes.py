# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Number the brush strokes of 終 in the order they are written, for strokes.glsl: output-plates/end-strokes.png holds 20 times the number of the stroke each place
belongs to. A place belongs to the stroke whose middle line, drawn by hand here on a 1200 x 675 picture, is nearest, seen from that stroke's edge."""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
STROKES = [  # half the width of the brush, the line
    (62, [(335, 5), (250, 60), (190, 120), (125, 210), (95, 262)]),
    (56, [(440, 105), (330, 170), (230, 225), (140, 310), (60, 395)]),
    (40, [(62, 425), (150, 380), (250, 335), (345, 305)]),
    (42, [(350, 258), (410, 262), (430, 310), (390, 370), (350, 392)]),
    (56, [(282, 395), (262, 480), (258, 560), (275, 660)]),
    (50, [(222, 415), (140, 480), (70, 560), (10, 640)]),
    (44, [(330, 420), (380, 490), (450, 540), (520, 530), (470, 590)]),
    (52, [(770, 20), (690, 35), (610, 130), (520, 245)]),
    (52, [(690, 135), (780, 128), (900, 90), (1020, 60), (1190, 30)]),
    (50, [(985, 165), (870, 200), (760, 260), (640, 330), (500, 395), (390, 430)]),
    (66, [(650, 175), (730, 235), (850, 290), (960, 360), (1070, 470), (1150, 600)]),
    (36, [(790, 385), (720, 395), (660, 430), (630, 480)]),
]
near = []
for wide, line in STROKES:
    m = np.full((720, 1280), 255, np.uint8)
    cv2.polylines(m, [np.int32(np.array(line) * 1280 / 1200)], False, 0, 1)
    near.append(cv2.distanceTransform(m, cv2.DIST_L2, 5) - wide * 1280 / 1200)
number = np.argmin(near, 0).astype(np.uint8)
cv2.imwrite(str(HERE / "output-plates/end-strokes.png"), cv2.resize(number * 20, (2560, 1440), interpolation=cv2.INTER_NEAREST))
