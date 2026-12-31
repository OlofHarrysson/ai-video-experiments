# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""GAME OVER in the letters of the first arcade machines, seven squares by seven, as a plate; and FIN, with its I inside the fin and an even sea: uv run --script parts.py"""
from pathlib import Path

import cv2
import numpy as np

LETTERS = {"G": "..#### .##... ##.... ##..### ##...## .##..## ..#####", "A": "..###.. .##.##. ##...## ##...## ####### ##...## ##...##", "M": "##...## ###.### ####### ####### ##.#.## ##...## ##...##",
           "E": "####### ##..... ##..... ######. ##..... ##..... #######", "O": ".#####. ##...## ##...## ##...## ##...## ##...## .#####.", "V": "##...## ##...## ##...## ###.### .#####. ..###.. ...#...",
           "R": "######. ##...## ##...## ##..### #####.. ##.###. ##..###"}
SIDE = 70  # one square


def word(text):
    """One row of squares after the other, a letter seven wide and one between two of them."""
    return np.hstack([np.hstack([np.array([[c == "#" for c in row.ljust(7, ".")] for row in LETTERS[x].split()]), np.zeros((7, 1), bool)]) for x in text])[:, :-1]


plate = np.zeros((1440, 2560, 3), np.uint8)
for text, left, top in (("GAME", 1280 - 930, 16), ("OVER", 1280 - 1240, 1440 - 16 - 7 * SIDE)):
    on = np.kron(word(text), np.ones((SIDE, SIDE), bool))
    plate[top:top + on.shape[0], left:left + on.shape[1]][on[:, :2560 - left]] = 255
PLATES = Path(__file__).resolve().parent / "output-plates"
cv2.imwrite(str(PLATES / "game-pong.png"), plate)

fin = cv2.imread(str(PLATES / "fin.png"))  # blue, green, red
fin[:, :1280 + 294] = (0, 0, 255)
for left, right, top, foot in ((-1280, -958, -720, 283), (-1280, -505, -720, -442), (-1280, -555, -267, 14)):  # the F
    fin[720 + top:720 + foot, 1280 + left:1280 + right] = 255


def bend(*q, n=40):
    """A soft curve from the first point to the last, pulled towards the two between them."""
    t = np.linspace(0, 1, n)[:, None]
    a, b, c, d = np.array(q, "f8")
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d


def paint(points, colour):
    big = np.zeros((1440 * 4, 2560 * 4), np.uint8)
    cv2.fillPoly(big, [np.round((np.array(points) + (1280, 720)) * 4).astype(np.int32)], 255)
    m = cv2.resize(big, (2560, 1440), interpolation=cv2.INTER_AREA)[..., None] / 255
    fin[:] = np.round(fin * (1 - m) + np.array(colour) * m)


paint(np.vstack([bend((-470, -726), (-60, -640), (225, -260), (250, 300)), bend((-430, 300), (-290, 0), (-270, -400), (-470, -726))]), (0, 0, 0))
paint([(-214, -350), (18, -350), (18, 300), (-214, 300)], (255, 255, 255))
fin[720 + 283:] = (255, 0, 0)
cv2.imwrite(str(PLATES / "fin.png"), fin)
