# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""The chosen takes and their inks: uv run --script pick.py, then tools/prep.py."""
import json
from pathlib import Path
from PIL import Image
W, Y, P, B, L, I, R, C = "#FFFFFF", "#FFE100", "#FF1E8C", "#1F3BFF", "#B8FF00", "#B9B4FF", "#FF2A1F", "#00D5FF"
CHOSEN = {"letme": (1, [I], [0]), "sleep": (1, [I, B], [0, 1]), "no": (2, [Y, R], [0, 1]), "everytime": (1, [L, B], [0]),
          "isay": (3, [P, Y], [0, 1]), "stop": (4, [W], [0]), "stopb": (1, [W, R], [0]), "thats": (3, [P], [0]), "one": (3, [Y], [0]), "more": (1, [C], [0]), "word": (1, [W], [0]), "nine": (1, [Y], [0]), "million": (4, [Y], [0]),
          "words": (2, [Y], [0]), "a": (1, [Y], [0]), "of": (2, [Y], [0]), "in": (1, [Y], [0]), "at": (1, [Y], [0]), "as": (1, [Y], [0]), "by": (1, [Y], [0]), "and": (3, [P, Y], [0, 1]), "notone": (2, [C, W], [0, 1]),
          "ofthem": (2, [L, B], [0, 1]), "isthe": (2, [W, R], [0, 1]), "last": (4, [Y, P], [0, 1]), "whereis": (1, [C, Y], [0, 1]), "nothere": (2, [Y], [0]), "notthere": (1, [Y], [0])}
inks = {}
for name, (take, colours, sil) in CHOSEN.items():
    im = Image.open(f"output-takes/{name}-{take}.png")
    im.save(f"output-designs/{name}.png")
    inks[name] = {"inks": colours, "sil": sil, "rows": True}
Path("inks.json").write_text(json.dumps(inks, indent=1))
