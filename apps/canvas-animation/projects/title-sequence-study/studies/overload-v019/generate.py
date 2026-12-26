# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""Generate lettering designs with GPT Image 2.6 Sunburst.

    OPENAI_API_KEY=... uv run --script generate.py designs.json output-designs [name ...]

Skips designs that already have a PNG, so a second batch only pays for new names.
Prints the reported tokens and the cost they imply.
"""
import base64, json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

USD = {"image_out": 30e-6, "text_in": 5e-6, "image_in": 8e-6}
spec = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
names = sys.argv[3:] or list(spec["designs"])
key = {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"}
lock, total = threading.Lock(), [0.0]


def make(name):
    png = out / f"{name}.png"
    if png.exists():
        return f"{name}: already there"
    d = spec["designs"][name]
    style = spec["styles"][d.get("style", "flat")]
    prompt = f"{d['prompt'].strip()}\n\n{style.strip()}"
    fields = {"model": spec["model"], "prompt": prompt, "size": d.get("size", spec["size"]),
              "quality": d.get("quality", spec["quality"]), "output_format": "png", "n": 1}
    with httpx.Client(timeout=600) as c:
        if "from" in d:
            src = out / f"{d['from']}.png"
            r = c.post("https://api.openai.com/v1/images/edits", headers=key,
                       data={k: str(v) for k, v in fields.items()},
                       files={"image": (src.name, src.read_bytes(), "image/png")})
        else:
            r = c.post("https://api.openai.com/v1/images/generations", headers=key, json=fields)
    if r.status_code != 200:
        return f"{name}: FAILED {r.status_code} {r.text[:300]}"
    a = r.json()
    png.write_bytes(base64.b64decode(a["data"][0]["b64_json"]))
    u = a.get("usage", {})
    i = u.get("input_tokens_details", {})
    usd = (u.get("output_tokens", 0) * USD["image_out"] + i.get("text_tokens", 0) * USD["text_in"]
           + i.get("image_tokens", 0) * USD["image_in"])
    with lock:
        total[0] += usd
        with open(out / "receipts.jsonl", "a") as f:
            f.write(json.dumps({"name": name, "usd": round(usd, 4), "usage": u, **fields}) + "\n")
    return f"{name}: ok ${usd:.3f}"


with ThreadPoolExecutor(24) as pool:
    for line in pool.map(make, names):
        print(line, flush=True)
print(f"this run: ${total[0]:.2f}")
