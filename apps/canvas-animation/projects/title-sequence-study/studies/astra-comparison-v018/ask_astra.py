"""Ask GPT-6.3 Astra about local videos through OpenAI's hosted video_read tool.

usage: OPENAI_API_KEY=... python3 ask_astra.py PROMPT.md OUT_DIR LABEL=VIDEO [LABEL=VIDEO ...]
Saves the raw response, the answer and a log of which segments the model really read. Uploads are deleted afterwards.
"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
prompt, out, *videos = sys.argv[1:]; out = Path(out); out.mkdir(parents=True)
KEY = os.environ["OPENAI_API_KEY"]; API = "https://api.openai.com/v1"
def call(path, body=None, method=None):
    r = urllib.request.Request(API + path, json.dumps(body).encode() if body else None,
        {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}, method=method)
    try: return json.loads(urllib.request.urlopen(r, timeout=1700).read())
    except urllib.error.HTTPError as e: sys.exit(f"{path} {e.code} {e.read().decode()[:1500]}")
ids = {}
try:
    content = []
    for v in videos:
        label, path = v.split("=", 1)
        up = subprocess.run(["curl", "-sS", API + "/files", "-K", "-", "-F", "purpose=user_data", "-F", f"file=@{path};filename=video-{label}.mp4;type=video/mp4"],
            input=f'header = "Authorization: Bearer {KEY}"\n', capture_output=True, text=True).stdout
        up = json.loads(up)
        if "id" not in up: sys.exit(f"upload failed: {up}")
        ids[label] = up["id"]
        content += [{"type": "input_text", "text": f"Video {label}:"}, {"type": "input_video_reference", "execution": "server", "file_id": up["id"]}]
    content.append({"type": "input_text", "text": Path(prompt).read_text()})
    t = time.time()
    res = call("/responses", {"model": "gpt-6.3-astra", "reasoning": {"effort": "high"}, "tools": [{"type": "video_read", "execution": "server"}],
                              "input": [{"role": "user", "content": content}]})
finally:
    for i in ids.values(): print("deleted", call(f"/files/{i}", method="DELETE").get("deleted"))
names = {v: k for k, v in ids.items()}; answer, log = [], []
def slim(o):
    if isinstance(o, dict): return {k: slim(v) for k, v in o.items()}
    if isinstance(o, list): return [slim(v) for v in o]
    return o[:60] + "…" if isinstance(o, str) and o.startswith("data:") else o
for item in res["output"]:
    if item["type"] == "message": answer += [c["text"] for c in item["content"] if c["type"] == "output_text"]
    elif item["type"] == "video_read_call": log.append({k: item.get(k) for k in ("call_id", "start_seconds", "end_seconds", "modalities", "frames", "status")} | {"video": names.get(item.get("file_id") or item.get("video_id"))})
    elif item["type"] == "video_read_call_output":
        o = item.get("output"); fr = o.get("frames") or [] if isinstance(o, dict) else []
        log.append({"result_for": item["call_id"], "frames_returned": len(fr), "audio": bool(o.get("audio")) if isinstance(o, dict) else None, "note": o if isinstance(o, str) else None})
(out / "answer.md").write_text("\n\n".join(answer)); (out / "reads.json").write_text(json.dumps(log, indent=1))
(out / "response.json").write_text(json.dumps(slim(res), indent=1))
print(res.get("status"), res.get("usage"), f"{time.time()-t:.0f}s"); [print(l) for l in log]
