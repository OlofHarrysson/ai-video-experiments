# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Look at a clip made for stage.py, or render it with the song.

    uv run --script tools/play.py CLIP.py sheet OUT.jpg [EVERY FIRST LAST COLUMNS]     small numbered frames side by side
    uv run --script tools/play.py CLIP.py frame OUT.png FRAME [HEIGHT]                 one frame, 1080 high unless told otherwise
    uv run --script tools/play.py CLIP.py film OUT.mp4 [HEIGHT FIRST LAST]             1080 or 720 high, with sound; one film at a time on this computer

FRAME, FIRST and LAST are frames of the whole film. A frame is always reached from the latest cut before it, so memory is the same in every way of looking.
"""
import fcntl, importlib.util, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
CLIP = Path(sys.argv[1]).resolve()
sys.path.insert(1, str(CLIP.parent))
import shapes  # noqa: E402  sets up the path to the Overload study
from stage import FPS, Stage, beats  # noqa: E402

spec = importlib.util.spec_from_file_location("clip", CLIP)
clip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clip)
SONG = TOOLS.parent / "studies/end-5/song.wav"


def segments(first, last):
    """Stretches between cuts that touch first..last, as (start of memory, first shown, last shown + 1)."""
    edges = sorted({clip.FIRST, clip.LAST, *(c for c in clip.CUTS if clip.FIRST < c < clip.LAST)})
    return [(a, max(a, first), min(b, last)) for a, b in zip(edges, edges[1:]) if a < last and b > first]


def run(job):
    """Play one stretch and hand every wanted frame to `use`."""
    (start, first, last), size, wanted = job
    s, out = STAGE(size), []
    s.forget()
    for f in range(start, last):
        s.begin(f)
        p = clip.draw(s, f)
        if f >= first and (wanted is None or f in wanted):
            yield f, s.show(p, **(clip.light(f) if hasattr(clip, "light") else {}))
        s.end()


def turn():
    """At most four people look at sheets or frames at the same moment."""
    while True:
        for i in range(4):
            f = open(f"/tmp/the-end-look-{i}.lock", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(0.2)


STAGES = {}


def STAGE(size):
    if size not in STAGES:
        STAGES[size] = Stage(*size, 2, here=CLIP.parent)
    return STAGES[size]


def still(job):
    return [(f, x.copy()) for f, x in run(job)]


def piece(job):
    path, *rest, (w, h) = job
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-threads", "2",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", path], stdin=subprocess.PIPE)
    for _, x in run((rest[0], (w, h), None)):
        enc.stdin.write(x.tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    return path


if __name__ == "__main__":
    mode, out, *rest = sys.argv[2:]
    rest, begun = [int(x) for x in rest], time.time()
    place = turn() if mode != "film" else None
    if mode == "frame":
        f, height = (rest + [1080])[:2]
        Image.fromarray(still((segments(f, f + 1)[0], (height * 16 // 9, height), {f}))[0][1]).save(out)
    elif mode == "sheet":
        every, first, last, cols = (rest + [4, clip.FIRST, clip.LAST, 8][len(rest):])[:4]
        wanted = set(range(first, last, every))
        with ProcessPoolExecutor(2) as pool:
            done = sorted((x for part in pool.map(still, [(g, (640, 360), wanted) for g in segments(first, last)]) for x in part), key=lambda x: x[0])
        sheet = Image.new("RGB", (cols * 484, -(-len(done) // cols) * 274), (80, 80, 80))
        for i, (f, x) in enumerate(done):
            im = Image.fromarray(x).resize((480, 270), Image.LANCZOS)
            ImageDraw.Draw(im).text((5, 3), f"{f}  beat {beats(f):.2f}", fill="white", stroke_width=2, stroke_fill="black", font_size=16)
            sheet.paste(im, (i % cols * 484, i // cols * 274))
        sheet.save(out, quality=88)
    else:
        height, first, last = (rest + [1080, clip.FIRST, clip.LAST][len(rest):])[:3]
        size = (height * 16 // 9, height)
        with open("/tmp/the-end-render.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            jobs = [(f"{out}.{i:03d}.mp4", g, size) for i, g in enumerate(segments(first, last))]
            with ProcessPoolExecutor(4) as pool:
                parts = list(pool.map(piece, jobs))
        Path(f"{out}.txt").write_text("".join(f"file '{Path(p).name}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-ss", str(first / FPS), "-t", str((last - first) / FPS), "-i", str(SONG),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"apad=whole_dur={(last - first) / FPS}", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
        for p in [*parts, f"{out}.txt"]:
            Path(p).unlink()
    print(f"{out}: {time.time() - begun:.0f} s")
