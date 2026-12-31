# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Render the sections of FILM/sections.json and put them together with the song: uv run --script tools/assemble.py FILM OUT.mp4 [HEIGHT] [..BEAT] [section ...]

FILM is a folder like studies/end-6/film. Sections named at the end are rendered again; the others are reused from FILM/output-parts/ if they are there.
..56 stops at beat 56."""
import json, subprocess, sys, tempfile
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
    files.append((path, n))
with tempfile.TemporaryDirectory(dir=parts) as room:
    room, lines = Path(room), []
    for path, n in files:  # the pictures alone: the sound of a section would push the next one off its place
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", str(room / path.name)], check=True)
        lines.append(f"file '{path.name}'\nduration {n / FPS:.6f}\n")
    (room / "list.txt").write_text("".join(lines))
    # every frame exactly on its time, from 0 on, so that none is dropped or doubled when the film is encoded again
    exact = "setts=pts=round(PTS*TB*24)/24/TB:dts=round(DTS*TB*24)/24/TB,h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(room / "list.txt"), "-i", str(SONG), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-bsf:v", exact,
                    "-video_track_timescale", "24000", "-af", f"apad=whole_dur={total / FPS},atrim=end={total / FPS}", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out], check=True)
print(f"{out}: {total} frames")
