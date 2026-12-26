# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""Generate source material with Lyria 4: OPENROUTER_API_KEY=... uv run --script music.py NAME SEED OUT_DIR"""
import base64, json, os, sys
from pathlib import Path

import httpx

name, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
prompt = json.loads((Path(__file__).parent / "music-prompts.json").read_text())[name]
body = {"model": "google/lyria-4", "messages": [{"role": "user", "content": prompt}], "seed": seed,
        "modalities": ["text", "audio"], "audio": {"format": "mp3"}, "stream": True, "usage": {"include": True}}
audio, text, usage, extra = "", "", {}, []
with httpx.Client(timeout=600) as c, c.stream(
        "POST", "https://openrouter.ai/api/v1/chat/completions", json=body,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"}) as r:
    if r.status_code != 200:
        sys.exit(f"{r.status_code} {r.read()[:800]}")
    for line in r.iter_lines():
        if not line.startswith("data: ") or line.endswith("[DONE]"):
            continue
        e = json.loads(line[6:])
        usage = e.get("usage") or usage
        if e.get("error"):
            sys.exit(json.dumps(e["error"])[:800])
        for ch in e.get("choices", []):
            d = ch.get("delta", {})
            a = d.get("audio") or {}
            audio += a.get("data") or ""
            text += (d.get("content") or "") + (a.get("transcript") or "")
            extra.append(sorted(d))
raw = base64.b64decode(audio)
kind = "wav" if raw[:4] == b"RIFF" else "mp3" if raw[:3] == b"ID3" or raw[:1] == b"\xff" else "pcm"
f = out / f"{name}-{seed}.{kind}"
f.write_bytes(raw)
(out / f"{name}-{seed}.json").write_text(json.dumps({"request": body, "usage": usage, "text": text}, indent=1))
print(f, len(raw), "bytes", usage.get("cost"), text[:200], extra[:3])
