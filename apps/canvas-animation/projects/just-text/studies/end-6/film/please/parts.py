# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Which piece every place belongs to, for pieces.glsl: the shards of BREAK THE SCREEN between the cracks of the drawing.
Two drawings that are read more easily: the bands of the sling pass behind W and H, and THE stands after PULL.
SOMEBODY without its dot. And NO! in three parts that move by themselves: no-n.png, no-clock.png, no-stroke.png."""
import json, subprocess
from pathlib import Path

import cv2
import numpy as np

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

(plates / "pieces.json").write_text(json.dumps(homes))
print(homes)


subprocess.run(["uv", "run", "-q", "--script", str(plates.parents[4] / "tools/plates.py"), str(plates.parent), "why-sling", "pull-plug", "somebody-floor"], check=True)


def polygons(*shapes):
    """The soft masks of polygons given in design pixels."""
    k, out = 4, []
    for points in shapes:
        m = np.zeros((1440 * k, 2560 * k), np.uint8)
        cv2.fillPoly(m, [np.array([((px + 1280) * k, (py + 720) * k) for px, py in points], np.int32)], 255)
        out.append(cv2.resize(m, (2560, 1440), interpolation=cv2.INTER_AREA)[..., None] / 255)
    return out


x = cv2.imread(str(plates / "why-sling.png")).astype(float)  # blue, green, red
band = cv2.dilate(((x[..., 0] > 90) & (x[..., 1] < 160) & (x[..., 2] < 160)).astype(np.uint8), np.ones((7, 7), np.uint8))[..., None] > 0
band[:, :1280 - 1118], band[:, 1280 - 22:] = False, False
w_letter = [(-1105, 85), (-995, 42), (-1050, 230), (-942, 43), (-874, 27), (-897, 258), (-788, -38), (-633, -98), (-886, 521), (-1010, 500), (-1001, 325), (-1099, 500), (-1222, 483)]
h_letter = [(-582, -140), (-391, -215), (-449, 77), (-285, 35), (-208, -292), (-32, -355), (-25, 670), (-355, 613), (-313, 227), (-490, 250), (-553, 580), (-760, 545)]
sides = [[(-391, -215), (-278, -5), (-285, 35), (-449, 77)], [(-633, -98), (-618, -5), (-760, 545), (-886, 521)], [(-874, 27), (-855, 140), (-897, 258)], [(-995, 42), (-972, 90), (-1050, 230)]]
under = np.zeros_like(x) + (0, 255, 0)
for m in polygons(*sides):
    under = under * (1 - m)
for m in polygons(w_letter, h_letter):
    under = under * (1 - m) + 255 * m
cv2.imwrite(str(plates / "why-sling.png"), np.where(band, under, x).clip(0, 255).astype(np.uint8))

x = cv2.imread(str(plates / "pull-plug.png"))
box = (slice(720 - 262, 720 - 102), slice(1280 + 42, 1280 + 450))
the = cv2.resize(x[box], None, fx=1.52, fy=1.52, interpolation=cv2.INTER_CUBIC)
x[box] = (255, 0, 0)
top, left = 720 - 94 - the.shape[0], 1280 + 618
x[top:top + the.shape[0], left:left + the.shape[1]] = the
cv2.imwrite(str(plates / "pull-plug.png"), x)

x = cv2.imread(str(plates / "no-bell.png"))
_, part = cv2.connectedComponents((x.max(-1) < 128).astype(np.uint8), connectivity=4)
for name, (px, py) in dict(n=(-1200, 0), clock=(0, 550), stroke=(1040, -300)).items():
    mine = (part == part[py + 720, px + 1280]).astype(np.uint8)
    edge, _ = cv2.findContours(mine, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if name == "clock":  # with its face
        cv2.drawContours(mine, edge, -1, 1, -1)
    y = x.copy()
    y[cv2.dilate(mine, np.ones((5, 5), np.uint8)) == 0] = (0, 255, 0)
    cv2.imwrite(str(plates / f"no-{name}.png"), y)

x = cv2.imread(str(plates / "somebody-floor.png"))
spot = np.zeros(x.shape[:2], np.uint8)
cv2.circle(spot, (1280 + 1190, 720 + 533), 34, 1, -1)
spot[:, :1280 + 1156], spot[720 + 558:] = 0, 0
x[spot > 0] = np.where((np.arange(2560) < 1280 + 1193)[None, :, None], (255, 255, 255), (255, 0, 0)).repeat(1440, 0)[spot > 0]
cv2.imwrite(str(plates / "somebody-floor.png"), x)
