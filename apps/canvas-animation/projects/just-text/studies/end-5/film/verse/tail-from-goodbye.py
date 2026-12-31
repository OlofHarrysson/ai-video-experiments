# /// script
# dependencies = ["pillow", "numpy", "opencv-python-headless"]
# ///
"""Cuts the drawing `goodbye` into the word and the long tail under it, and notes where the middle of the tail runs. Then run tools/prep.py for goodbye-word goodbye-tail."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent / "output-designs"
im = Image.open(D / "goodbye.png").convert("RGB")
a = np.asarray(im).copy()
a[a[..., 1].astype(int) < a[..., 0].astype(int) - 60] = 0  # the red full stop is drawn by the shader
im = Image.fromarray(a)
edge = [(232, 499), (330, 530), (480, 577), (600, 595), (700, 597), (780, 594), (860, 580), (1000, 548), (1100, 508), (1185, 452), (1205, 411), (1240, 411), (1280, 720), (160, 720), (214, 556)]
mask = Image.new("L", im.size)
ImageDraw.Draw(mask).polygon([(2 * x, 2 * y) for x, y in edge], fill=255)
none = Image.new("RGB", im.size)
word = np.asarray(Image.composite(none, im, mask)).copy()
_, part, size, _ = cv2.connectedComponentsWithStats((word[..., 1] > 60).astype(np.uint8))
word[size[part, 4] < 60000] = 0  # crumbs along the cut
Image.fromarray(word).save(D / "goodbye-word.png")
tail = Image.composite(im, none, mask)
tail.save(D / "goodbye-tail.png")
on = np.asarray(tail)[..., 1] > 127
middle = [(np.where(on[:, x])[0].mean() - 720) for x in range(470, 2431, 40)]
np.save(D.parent / "output-shapes/tail-middle.npy", np.float32(middle))
