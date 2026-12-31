# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Clean drawings made in pure black, white, red, green and blue, so that s.paint can print them in any five inks.

    uv run --script tools/plates.py FOLDER name ...      FOLDER/output-designs/NAME.png becomes FOLDER/output-plates/NAME.png

Every spot goes to the nearest of the five colours, specks disappear and edges become smooth. Prints how much of the frame each colour covers."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

PLATES = np.array([(0, 0, 0), (255, 255, 255), (255, 0, 0), (0, 255, 0), (0, 0, 255)], np.float32)
folder, names = Path(sys.argv[1]), sys.argv[2:]
(folder / "output-plates").mkdir(exist_ok=True)


def plate(name):
    im = np.asarray(Image.open(folder / f"output-designs/{name}.png").convert("RGB").resize((2560, 1440), Image.LANCZOS)).astype(np.float32)
    near = np.stack([((im - c) ** 2).sum(-1) for c in PLATES], -1).argmin(-1)
    # an edge between two colours can come close to a third one: let the solid neighbourhood decide
    solid = np.stack([cv2.erode((near == k).astype(np.uint8), np.ones((3, 3))) for k in range(5)], -1).astype(np.float32)
    share = np.stack([cv2.GaussianBlur(cv2.resize(solid[..., k], None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR), (0, 0), 3.2) for k in range(5)], -1)
    pick = share.argmax(-1)
    for k in range(5):  # specks
        n, lab, stat, _ = cv2.connectedComponentsWithStats((pick == k).astype(np.uint8))
        for i in range(1, n):
            x, y, w, h, area = stat[i]
            if area < 700:
                box = slice(max(y - 6, 0), y + h + 6), slice(max(x - 6, 0), x + w + 6)
                ring = cv2.dilate((lab[box] == i).astype(np.uint8), np.ones((5, 5))) - (lab[box] == i)
                around = np.bincount(pick[box][ring > 0], minlength=5)
                pick[box][lab[box] == i] = around.argmax()
    out = cv2.resize(PLATES[pick], (2560, 1440), interpolation=cv2.INTER_AREA)
    Image.fromarray(out.round().astype(np.uint8)).save(folder / f"output-plates/{name}.png")
    return f"{name}: " + ", ".join(f"{c} {np.mean(pick == k):.0%}" for k, c in enumerate(("black", "white", "red", "green", "blue")))


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        print(*pool.map(plate, names), sep="\n")
