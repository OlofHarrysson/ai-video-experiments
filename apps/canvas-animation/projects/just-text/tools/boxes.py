# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""Where the letters of drawings stand, in design pixels from the middle of the frame: uv run --script tools/boxes.py SECTION_FOLDER name ... [--sheet OUT.jpg]

Prints left, top, right, bottom of every letter (cell) and, for drawings with several inks, of every ink. The sheet has a grid of 160 pixels."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

args = sys.argv[1:]
out = args.pop(args.index("--sheet") + 1) if "--sheet" in args else None
args = [a for a in args if a != "--sheet"]
folder, names, tiles = Path(args[0]), args[1:], []
for name in names:
    z = np.load(folder / f"output-shapes/{name}.npz")
    sil, ink, cell = z["sil"], z["ink"], z["cell"]
    print(name)
    for k in np.unique(cell[sil < 0]):
        y, x = np.where((sil < 0) & (cell == k))
        print(f"   letter {k}: {x.min() - 1280} {y.min() - 720} {x.max() - 1279} {y.max() - 719}")
    if ink.shape[2] > 1:
        for i in range(ink.shape[2]):
            y, x = np.where(ink[..., i] < 0)
            if len(x):
                print(f"   ink {i}: {x.min() - 1280} {y.min() - 720} {x.max() - 1279} {y.max() - 719}  middle {x.mean() - 1279.5:.0f} {y.mean() - 719.5:.0f}")
    if out:
        im = np.zeros((1440, 2560, 3), np.uint8)
        for i in range(ink.shape[2]):
            im[ink[..., i] < 0] = [(255, 255, 255), (255, 60, 40), (60, 160, 255), (255, 220, 0)][i % 4]
        im = Image.fromarray(im).resize((960, 540))
        d = ImageDraw.Draw(im)
        for x in range(-1280, 1281, 160):
            d.line([((x + 1280) * .375, 0), ((x + 1280) * .375, 540)], fill=(0, 200, 90) if x else (255, 0, 255))
        for y in range(-720, 721, 160):
            d.line([(0, (y + 720) * .375), (960, (y + 720) * .375)], fill=(0, 200, 90))
        d.line([(0, 270), (960, 270)], fill=(255, 0, 255))
        d.text((6, 4), name, fill="yellow", stroke_width=2, stroke_fill="black", font_size=22)
        tiles.append(im)
if out:
    cols = min(3, len(tiles))
    sheet = Image.new("RGB", (cols * 964, -(-len(tiles) // cols) * 544))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i % cols * 964, i // cols * 544))
    sheet.save(out, quality=88)
