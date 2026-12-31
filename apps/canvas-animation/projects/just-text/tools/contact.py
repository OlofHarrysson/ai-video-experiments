# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""All drawings of a study on one sheet: uv run --script tools/contact.py studies/NAME OUT.jpg"""
import json, sys
from pathlib import Path

from PIL import Image, ImageDraw

study = Path(sys.argv[1])
names = [n for n in json.loads((study / "designs.json").read_text())["designs"] if (study / f"output-designs/{n}.png").exists()]
sheet = Image.new("RGB", (8 * 404, -(-len(names) // 8) * 229), (90, 90, 90))
for i, n in enumerate(names):
    im = Image.open(study / f"output-designs/{n}.png").convert("RGB").resize((400, 225))
    ImageDraw.Draw(im).text((4, 2), n, fill="white", stroke_width=2, stroke_fill="black")
    sheet.paste(im, (i % 8 * 404, i // 8 * 229))
sheet.save(sys.argv[2], quality=88)
