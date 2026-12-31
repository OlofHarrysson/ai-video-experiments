# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""GAME OVER in the letters of the first arcade machines, seven squares by seven, as a plate; and the sea of FIN, made even: uv run --script parts.py"""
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
fin[720 + 283:] = (255, 0, 0)
cv2.imwrite(str(PLATES / "fin.png"), fin)
