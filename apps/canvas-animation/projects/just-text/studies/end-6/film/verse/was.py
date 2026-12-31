# /// script
# dependencies = ["pillow"]
# ///
"""Opens the narrow cuts of the drawing `was2`, which close up when the card turns. Then: uv run --script ../../../../tools/prep.py output-designs output-shapes was3"""
from pathlib import Path

from PIL import Image, ImageDraw

D = Path(__file__).resolve().parent / "output-designs"
im = Image.open(D / "was2.png").convert("RGB")
d = ImageDraw.Draw(im)
at = lambda *xy: [(x + 1280, y + 720) for x, y in xy]
d.rectangle(at((740, -254), (1290, -208)), fill="black")   # the S
d.rectangle(at((400, 206), (945, 252)), fill="black")
d.polygon(at((-3, -500), (52, -196), (-58, -196)), fill="black")  # the A
for x in (-415, 415):
    d.rectangle(at((x - 10, -720), (x + 10, 720)), fill="black")
im.save(D / "was3.png")
