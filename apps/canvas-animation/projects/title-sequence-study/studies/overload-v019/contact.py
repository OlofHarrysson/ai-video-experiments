# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Contact sheet: uv run --script contact.py OUT.png COLUMNS TILE_WIDTH IMAGE..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out, cols, tw, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
th = round(tw * 9 / 16)
rows = -(-len(files) // cols)
sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 26) + 8), (58, 58, 58))
draw = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    x, y = 8 + i % cols * (tw + 8), 8 + i // cols * (th + 26)
    sheet.paste(Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
    draw.text((x + 2, y + th + 2), Path(f).stem, fill="white", font=font)
sheet.save(out)
