# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "scipy"]
# ///
"""Which piece every place belongs to, for pieces.glsl: the shards of BREAK THE SCREEN between the cracks of the drawing, and the ten letters of EVERYTHING."""
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt

plates = Path(__file__).resolve().parent / "output-plates"
HIT = (-2, 24)
CRACKS = [  # from the edge of the picture to the place where it was hit
    [(-950, -720), (-520, -270), (-350, -215), (-280, -150), (-150, -50)],
    [(-195, -720), (-150, -500), (-100, -450), (-75, -270), (-50, -130)],
    [(745, -720), (655, -500), (580, -470), (430, -285), (405, -265), (350, -200), (140, -65)],
    [(1280, -390), (800, -215), (610, -150), (490, -130), (290, -30), (160, 0)],
    [(1280, 150), (750, 270), (460, 137), (320, 130), (150, 75)],
    [(630, 720), (480, 570), (370, 495), (300, 310), (140, 110)],
    [(-55, 720), (-120, 480), (-155, 350), (-80, 170)],
    [(-1010, 720), (-890, 520), (-765, 322), (-540, 295), (-420, 250), (-240, 165), (-140, 110)],
    [(-1280, 45), (-1130, 10), (-565, 28), (-440, 87), (-165, 30)],
]
CORNERS = {2: [(1280, -720)], 4: [(1280, 720)], 7: [(-1280, 720)], 8: [(-1280, -720)]}
FLIPPED = [[(-1280, -720), (-950, -720), (-670, -400), (-745, -65), (-1280, 45)], [(-490, 410), (-155, 350), (-115, 550), (-55, 720), (-610, 720)], [(700, 270), (750, 270), (1280, 150), (1280, 720), (665, 720)]]
ids, homes = np.zeros((1440, 2560), np.uint8), {}


def middles(ids, count):
    return [[round(float(v)) for v in (np.where(ids == i + 1)[1].mean() - 1280, np.where(ids == i + 1)[0].mean() - 720)] for i in range(count)]


def fill(points, number):
    cv2.fillPoly(ids, [np.array([(x + 1280, y + 720) for x, y in points], np.int32)], number)


for i, crack in enumerate(CRACKS):
    fill(crack + [HIT] + CRACKS[(i + 1) % len(CRACKS)][::-1] + CORNERS.get(i, []), i + 1)
for i, points in enumerate(FLIPPED):
    fill(points, len(CRACKS) + 1 + i)
cv2.imwrite(str(plates / "break-ids.png"), ids * 16)
homes["break"] = middles(ids, len(CRACKS) + len(FLIPPED))

x = cv2.imread(str(plates / "everything-mix.png")).astype(int)
colour = np.stack([((x - np.array(c)) ** 2).sum(-1) for c in ((0, 0, 0), (255, 255, 255), (0, 0, 255), (0, 255, 0), (255, 0, 0))], -1).argmin(-1)
seeds = [(3, -1150, -600), (1, -910, -400), (0, -560, -640), (3, -480, 300), (1, -150, -100), (0, 90, -300), (3, 200, 100), (1, 540, 0), (0, 760, -400), (3, 1000, 0)]  # E V E R Y T H I N G
letters = np.zeros((1440, 2560), np.uint8)
for i, (c, px, py) in enumerate(seeds):
    _, part = cv2.connectedComponents((colour == c).astype(np.uint8), connectivity=8)
    letters[part == part[py + 720, px + 1280]] = i + 1
letters[(colour == 3) & (np.arange(2560) > 2380)] = 10
near = distance_transform_edt(letters == 0, return_distances=False, return_indices=True)
letters = letters[near[0], near[1]]
cv2.imwrite(str(plates / "everything-ids.png"), letters * 16)
homes["everything"] = middles(letters, 10)
(plates / "pieces.json").write_text(json.dumps(homes))
print(homes)
