# /// script
# requires-python = "==3.12.*"
# dependencies = ["torch==2.7.1", "numpy", "pillow"]
# ///
"""The pictures between two moments of a shot, worked out on this computer with FILM (Google, Apache 2.0; weights from huggingface.co/jkawamoto/frame-interpolation-pytorch).

    uv run --script tools/between.py OUTFOLDER SIZE DEPTH A.png B.png [C.png ...]

SIZE like 1920x1080. DEPTH 3 gives 7 pictures between each pair. OUTFOLDER/000.jpg is A, 008.jpg is B, 016.jpg is C."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import torch
from PIL import Image

MODEL = Path(os.environ.get("FILM_MODEL", Path.home() / ".cache/the-end/film_net_fp32.pt"))
out = Path(sys.argv[1]); W, H = (int(x) for x in sys.argv[2].split("x")); deep = int(sys.argv[3]); files = sys.argv[4:]
out.mkdir(parents=True, exist_ok=True)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
net = torch.jit.load(str(MODEL), map_location="cpu").eval().to(dev)
half = torch.full((1, 1), .5, device=dev)


def load(p):
    x = torch.from_numpy(np.asarray(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)).copy()).permute(2, 0, 1)[None].float().to(dev) / 255
    return torch.nn.functional.pad(x, (0, (-W) % 64, 0, (-H) % 64), mode="replicate")


def save(x, n):
    a = (x[0, :, :H, :W].permute(1, 2, 0).cpu().numpy() * 255 + .5).astype(np.uint8)
    pool.submit(lambda: Image.fromarray(a).save(out / f"{n:03d}.jpg", quality=97, subsampling=0))


def fill(a, b, i, j):
    if j - i < 2:
        return
    with torch.no_grad():
        m = net(a, b, half).clamp(0, 1)
    k = (i + j) // 2
    save(m, k); fill(a, m, i, k); fill(m, b, k, j)


t, n = time.time(), 2 ** deep
with ThreadPoolExecutor(4) as pool:
    ims = [load(p) for p in files]
    for q, x in enumerate(ims):
        save(x, q * n)
    for q, (a, b) in enumerate(zip(ims, ims[1:])):
        fill(a, b, q * n, q * n + n)
print(out.name, (len(files) - 1) * n + 1, "pictures", round(time.time() - t, 1), "s", flush=True)
