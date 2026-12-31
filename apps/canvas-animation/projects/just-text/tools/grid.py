# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Every picture of a finished film side by side, numbered and looping slowly, as one page to point at what is dull.

    uv run --script tools/grid.py studies/end-6/film FILM.mp4 OUT.html [WIDTH SLOWER]

Pictures are counted from the clips' own scene lists, so a number stays with its picture until one is added or taken out. The typed scenes are left out.
Tapping a picture marks it; the list of marked numbers is under the grid. OUT.json has the number, name, first and last frame of each."""
import base64, importlib.util, io, json, sys
from pathlib import Path

import cv2
from PIL import Image

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import shapes  # noqa: E402,F401
from stage import FPS, frame_at  # noqa: E402


def pictures(film):
    """(section, name, first frame, last frame + 1) of every picture."""
    out = []
    for section, a, b in json.loads((film / "sections.json").read_text()):
        if section == "typed":
            continue
        path = film / section / "clip.py"
        sys.path.insert(1, str(path.parent))
        spec = importlib.util.spec_from_file_location(f"clip_{section}", path)
        clip = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(clip)
        sys.path.pop(1)
        first, last = frame_at(a), frame_at(b)
        if isinstance(clip.SCENES[0], tuple):
            starts = [(x if x >= first else frame_at(x), fn) for x, fn in clip.SCENES]
        else:
            starts = list(zip([first, *clip.CUTS], clip.SCENES + getattr(clip, "VOICES", [])))
        for (f, fn), end in zip(starts, [f for f, _ in starts[1:]] + [last]):
            held = dict(zip(fn.__code__.co_freevars, (c.cell_contents for c in fn.__closure__ or ())))
            out.append((section, held.get("name", fn.__name__.strip("_")), f, end))
    return out


if __name__ == "__main__":
    film, movie, out, *rest = sys.argv[1:]
    width, slower = [float(x) for x in (*rest, 400, 3.2)[:2]] if len(rest) < 2 else map(float, rest[:2])
    size, found = (int(width), int(width) * 9 // 16), pictures(Path(film).resolve())
    v, tiles, total = cv2.VideoCapture(movie), [], 0
    for n, (section, name, a, b) in enumerate(found, 1):
        v.set(cv2.CAP_PROP_POS_FRAMES, a)
        step = max(1, round((b - a) / 14))
        shots = []
        for f in range(a, b):
            ok, im = v.read()
            if (f - a) % step == 0:
                shots.append(Image.fromarray(cv2.cvtColor(cv2.resize(im, size, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)))
        each, buf = int(1000 / FPS * slower * step), io.BytesIO()
        shots[0].save(buf, "WEBP", save_all=True, append_images=shots[1:], duration=[each] * (len(shots) - 1) + [each + 450], loop=0, quality=48, method=4)
        total += len(buf.getvalue())
        tiles.append(f'<button data-n="{n}" title="{int(a / FPS) // 60}:{int(a / FPS) % 60:02d}"><img alt="{name}" src="data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}"><b>{n}</b></button>')
    page = """<!doctype html><meta charset="utf-8"><title>Every picture</title><style>
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
button{all:unset;position:relative;cursor:pointer;aspect-ratio:16/9;border-radius:6px;overflow:hidden;outline:3px solid transparent;outline-offset:1px}
button img{width:100%;height:100%;display:block}
button b{position:absolute;left:5px;top:5px;font:700 13px var(--font-sans);background:#000;color:#fff;padding:1px 6px;border-radius:4px}
button.on{outline-color:var(--destructive)}button.on b{background:var(--destructive)}button.on img{opacity:.45}
.l{display:flex;gap:8px;margin-top:16px;align-items:center}
input{flex:1;font:14px var(--font-sans);padding:8px 10px;border:1px solid var(--border);border-radius:var(--radius);background:transparent;color:var(--foreground)}
@media(max-width:500px){.g{grid-template-columns:1fr 1fr;gap:6px}}
</style><div class="g">TILES</div><div class="l"><input readonly aria-label="Marked numbers" placeholder="Tap the dull ones and their numbers appear here"></div>
<script>
const box=document.querySelector("input"),on=new Set();
document.querySelector(".g").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const n=+b.dataset.n;on.has(n)?on.delete(n):on.add(n);b.classList.toggle("on");box.value=[...on].sort((a,b)=>a-b).join(", ")});
box.addEventListener("focus",()=>box.select());
</script>"""
    Path(out).write_text(page.replace("TILES", "".join(tiles)))
    Path(out).with_suffix(".json").write_text(json.dumps([dict(n=n, section=s, name=m, first=a, last=b - 1) for n, (s, m, a, b) in enumerate(found, 1)], indent=0))
    print(len(found), "pictures", round(total / 1e6, 1), "MB")
