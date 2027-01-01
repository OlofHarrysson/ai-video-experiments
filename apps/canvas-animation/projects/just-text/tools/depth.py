# /// script
# requires-python = ">=3.11"
# dependencies = ["torch", "transformers", "pillow", "numpy", "opencv-python-headless"]
# ///
"""How far away everything in a picture is, guessed on this computer (Depth Anything V2 small, Apache 2.0).

    uv run --script tools/depth.py OUTFOLDER PICTURE.png ...      writes OUTFOLDER/PICTURE.png, 16 bit, 1280x720, white is near"""
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

NAME = "depth-anything/Depth-Anything-V2-Small-hf"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
device = "mps" if torch.backends.mps.is_available() else "cpu"
look = AutoImageProcessor.from_pretrained(NAME); model = AutoModelForDepthEstimation.from_pretrained(NAME).to(device).eval()
for p in sys.argv[2:]:
    im = Image.open(p).convert("RGB").resize((1274, 714), Image.LANCZOS)
    x = look(images=im, return_tensors="pt", do_resize=False).to(device)
    with torch.no_grad():
        d = model(**x).predicted_depth[0].float().cpu().numpy()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.resize(d, (1280, 720), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    cv2.imwrite(str(out / Path(p).name), (d * 65535).astype(np.uint16))
    print(Path(p).name, flush=True)
