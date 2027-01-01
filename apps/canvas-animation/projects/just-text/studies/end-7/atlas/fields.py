# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "scikit-image"]
# ///
"""How far every place of a nerve-cell drawing is along its branches: from the letters (they grow), and from the cell body in the H (it fires).

    uv run --script fields.py why-3 why-a1 ...     output-fields/NAME.npy: red the way from the letters, green the way from the cell body, blue 1 inside the letters
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from skimage.graph import MCP_Geometric

HERE = Path(__file__).resolve().parent
SIZE = (1280, 720)
CORE = (22, -36)  # the cell body of the H, from the middle of the 2560 wide frame


def gray(name):
    return cv2.imread(str(HERE / f"output-takes/{name}.png"), 0)


g = cv2.GaussianBlur(gray("why-3"), (0, 0), 14) > 95
n, lab, stat, _ = cv2.connectedComponentsWithStats(g.astype(np.uint8))
letters = np.isin(lab, [k for k in range(1, n) if stat[k][4] > 60000])
soft = cv2.resize(cv2.GaussianBlur(letters.astype(np.float32), (0, 0), 5), SIZE, interpolation=cv2.INTER_AREA)
for name in sys.argv[1:]:
    x = cv2.resize(gray(name), SIZE, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    cost = 1 / np.clip((x - .10) / .30, .045, 1)  # quick along the lines, slow across the black
    grow, _ = MCP_Geometric(cost).find_costs(np.argwhere(soft > .5)[::7])
    fire, _ = MCP_Geometric(np.where(soft > .5, 1, cost)).find_costs([(CORE[1] // 2 + 360, CORE[0] // 2 + 640)])
    out = np.dstack([grow * 2, fire * 2, soft]).astype(np.float32)
    np.save(HERE / f"output-fields/{name}.npy", out)
    print(name, "letters to edge", np.percentile(out[..., 0], [50, 90, 99]).round(), "core to edge", np.percentile(out[..., 1], [50, 90, 99]).round())
