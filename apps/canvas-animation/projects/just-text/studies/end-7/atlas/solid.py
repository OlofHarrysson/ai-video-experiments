# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "scikit-image"]
# ///
"""Cut a drawing out of its black paper, so that it can stand on something else, and measure how far every place of it is from one point, along its own lines.

    uv run --script solid.py NAME X Y [full]     full: everything inside its outline belongs to it, black or not
    output-fields/NAME-solid.npy: red 1 where the drawing is solid, green the way from X, Y (from the middle of the 2560 wide frame)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from skimage.graph import MCP_Geometric

HERE = Path(__file__).resolve().parent
name, x, y = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
g = cv2.imread(str(HERE / f"output-takes/{name}.png"), 0)
m = cv2.morphologyEx((cv2.GaussianBlur(g, None, 2) > 15).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
n, lab, stat, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
edge = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
m[np.isin(lab, [k for k in range(1, n) if k not in edge and ("full" in sys.argv or stat[k][4] < 700)])] = 1  # black holes that belong to it
n, lab, stat, _ = cv2.connectedComponentsWithStats(m)
m[np.isin(lab, [k for k in range(1, n) if stat[k][4] < 160])] = 0  # specks do not
small = cv2.resize(g, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
inside = cv2.resize(m * 1.0, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32)
way, _ = MCP_Geometric(1 / np.clip(np.maximum(inside, (small - .06) / .2), .05, 1)).find_costs([(y // 2 + 360, x // 2 + 640)])
way = cv2.resize((way * 2).astype(np.float32), (2560, 1440), interpolation=cv2.INTER_LINEAR)
np.save(HERE / f"output-fields/{name}-solid.npy", np.dstack([cv2.GaussianBlur(m.astype(np.float32), None, 1.1), way, 0 * way]).astype(np.float32))
print(name, "solid", round(float(m.mean()), 3), "way", np.percentile(way[m > 0], [50, 90, 99]).round())
