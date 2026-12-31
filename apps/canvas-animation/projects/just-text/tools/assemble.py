# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Render the sections of FILM/sections.json and put them together with the song: uv run --script tools/assemble.py FILM OUT.mp4 [HEIGHT] [..BEAT] [section ...]

FILM is a folder like studies/end-6/film. Sections named at the end are rendered again; the others are reused from FILM/output-parts/ if they are there.
..56 stops at beat 56."""
import json, subprocess, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import shapes  # noqa: E402,F401
from stage import FPS, frame_at  # noqa: E402

SONG, FRAMES = TOOLS.parent / "studies/end-5/song.wav", 2275
FILM, out, height, again = Path(sys.argv[1]).resolve(), sys.argv[2], (sys.argv[3:] or ["1080"])[0], sys.argv[4:]
until = next((float(x[2:]) for x in again if x.startswith("..")), 1e9)
parts = FILM / "output-parts"
parts.mkdir(exist_ok=True)
files, total = [], 0
for name, a, b in json.loads((FILM / "sections.json").read_text()):
    if a >= until:
        break
    first, last = 0 if a == 0 else frame_at(a), FRAMES if b is None else frame_at(b)
    assert first == total, (name, first, total)
    total, path = last, parts / f"{name}-{a}-{height}.mp4"
    if name in again or not path.exists():
        subprocess.run([sys.executable, str(TOOLS / "play.py"), str(FILM / name / "clip.py"), "film", str(path), height, str(first), str(last)], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)
    assert n == last - first, f"{path.name} has {n} frames, not {last - first}"
    files.append(path)
listing = parts / "list.txt"
listing.write_text("".join(f"file '{p.name}'\n" for p in files))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-i", str(SONG), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-t", str(total / FPS), "-af", f"apad=whole_dur={total / FPS}", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
print(f"{out}: {total} frames")
