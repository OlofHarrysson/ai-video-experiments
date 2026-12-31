# /// script
# dependencies = ["pillow"]
# ///
"""Cuts `no` out of the drawing `nothing`, along the gap between o and t. Then: uv run --script ../../../../tools/prep.py output-designs output-shapes nothing-no"""
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent / "output-designs"
im = Image.open(D / "nothing.png").convert("RGB")
edge = [(72, 0), (74, 162), (99, 179), (138, 250), (152, 350), (148, 412), (137, 485), (112, 560), (85, 620), (60, 670), (60, 1200)]
ImageDraw.Draw(im).polygon([(760 + x, 420 + y - (420 if y == 0 else 0)) for x, y in edge] + [(2560, 1440), (2560, 0)], fill="black")
im.save(D / "nothing-no.png")
