# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Which of the eight mouths every place of the talking drawings belongs to, so that each can move without a piece of its neighbour.

    uv run --script mouths.py talking-4 talking-a1 ...     output-fields/NAME-ids.npy, numbers 1 to 8 and 0 outside the lips, 1280 x 720
"""
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent


# Where a tongue hangs over the lower row, the border between the rows as seen by eye: column and row, in pixels.
ROWS = {
    "talking-a3": [(0, 378), (30, 376), (55, 368), (80, 350), (110, 342), (160, 346), (190, 350), (220, 345), (250, 342), (300, 345), (330, 348), (380, 352), (405, 357), (425, 377), (450, 397), (480, 410), (510, 416), (535, 409), (555, 396), (575, 374), (590, 350), (610, 345), (640, 348), (720, 349), (760, 353), (800, 361), (830, 357), (860, 352), (900, 350), (960, 352), (1000, 357), (1030, 361), (1060, 355), (1100, 341), (1150, 347), (1170, 357), (1190, 371), (1220, 379), (1250, 372), (1280, 355)],
    "talking-b3": [(0, 365), (30, 366), (60, 373), (80, 381), (100, 384), (120, 380), (135, 372), (150, 360), (170, 357), (200, 356), (240, 347), (310, 345), (330, 350), (370, 352), (400, 351), (440, 349), (470, 352), (500, 361), (520, 382), (540, 397), (560, 404), (580, 399), (600, 380), (612, 355), (625, 345), (690, 352), (720, 353), (760, 349), (800, 345), (840, 349), (870, 353), (900, 350), (960, 345), (1000, 347), (1050, 345), (1080, 347), (1125, 357), (1170, 355), (1280, 350)],
}
# The thin gap between the lips of N and G in the same drawings: row and column.
N_G = {
    "talking-a3": [(360, 612), (400, 617), (440, 609), (480, 600), (520, 595), (560, 596), (600, 604), (640, 616), (680, 623), (720, 626)],
    "talking-b3": [(360, 625), (420, 622), (440, 616), (460, 608), (480, 600), (500, 590), (520, 584), (540, 581), (560, 582), (580, 587), (600, 593), (620, 600), (660, 603), (720, 606)],
}


def seam(dark, at, reach, stiff=.012):
    """The darkest way from the top of the picture to its bottom, at most `reach` from the columns `at`: where it is in every row."""
    rows, wide = len(dark), 2 * reach + 1
    columns = np.round(np.broadcast_to(at, rows)).astype(int)[:, None] + np.arange(-reach, reach + 1)
    c = np.take_along_axis(dark, np.clip(columns, 0, dark.shape[1] - 1), 1) + stiff * np.linspace(-1, 1, wide) ** 2
    sums, back = c.copy(), np.zeros(c.shape, int)
    for y in range(1, rows):
        near = np.full((5, wide), 1e6)
        for k in range(-2, 3):
            near[k + 2, max(k, 0):wide + min(k, 0)] = sums[y - 1, max(-k, 0):wide - max(k, 0)] + (.009 if k else 0)
        back[y] = near.argmin(0) - 2
        sums[y] += near.min(0)
    way = np.zeros(rows, int)
    way[-1] = sums[-1].argmin()
    for y in range(rows - 1, 0, -1):
        way[y - 1] = way[y] - back[y][way[y]]
    return columns[np.arange(rows), way]


for name in sys.argv[1:]:
    g = cv2.GaussianBlur(cv2.resize(cv2.imread(str(HERE / f"output-takes/{name}.png"), 0), (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1.3)
    bright = np.clip((g - 6) / 90, 0, 1)
    middle = seam(bright.T, np.interp(np.arange(1280), *zip(*ROWS[name])), 9) if name in ROWS else seam(bright.T, 356, 64, .30)  # between the two rows
    y, x = np.mgrid[0:720, 0:1280]
    lower, owner = y > middle[None, :], np.ones((720, 1280), int)
    for row in (0, 1):
        here = np.where(lower == bool(row), bright, 0)
        for k in (1, 2, 3):
            way = seam(here, np.interp(np.arange(720), *zip(*N_G[name])), 4) if (row, k) == (1, 2) and name in N_G else seam(here, k * 320, 110)
            owner += (lower == bool(row)) & (x > way[:, None])
    owner += 4 * lower
    solid = np.zeros((720, 1280), np.uint8)
    for i in range(1, 9):  # the lips and everything inside them; outside them it is nobody's
        lips = cv2.morphologyEx(((g > 15) & (owner == i)).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        outline = max(cv2.findContours(lips, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        mouth = cv2.drawContours(np.zeros((720, 1280), np.uint8), [outline], -1, 1, -1)
        core = cv2.morphologyEx(mouth, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
        solid |= mouth & cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) & (owner == i).astype(np.uint8)
    count, where, box, _ = cv2.connectedComponentsWithStats((solid == 0).astype(np.uint8), connectivity=4)
    for i in range(1, count):  # a dark place inside one mouth that a neighbour's tongue has cut off
        x0, y0, w, h = box[i][:4]
        if x0 > 0 and y0 > 0 and x0 + w < 1280 and y0 + h < 720 and np.bincount(owner[where == i]).max() > .97 * box[i][4]:
            solid[where == i] = 1
    np.save(HERE / f"output-fields/{name}-ids.npy", (owner * solid).astype(np.float32))
    print(name)
