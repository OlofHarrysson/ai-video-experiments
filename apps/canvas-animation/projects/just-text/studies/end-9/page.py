# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""The chosen posters as one numbered page to point at, style by style.

    uv run --script page.py OUT.html

choice.json: [["Name of the style", "one plain sentence about it", ["why-2", "lost_it-1", "cant_stop-3"]], ...]; the first poster of a style is shown large, and so is the last one when it would stand alone.
numbers.json says which number is which drawing."""
import base64, io, json, sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def picture(name, wide):
    buf = io.BytesIO()
    Image.open(HERE / f"output-takes/{name}.png").resize((wide, wide * 9 // 16), Image.LANCZOS).save(buf, "WEBP", quality=82, method=5)
    return base64.b64encode(buf.getvalue()).decode()


numbers, parts = {}, []
for letter, (title, text, names) in zip("ABCDEFGHIJKL", json.loads((HERE / "choice.json").read_text())):
    tiles = []
    for k, name in enumerate(names):
        big = k == 0 or (k == len(names) - 1 and len(names) % 2 == 0)
        n = len(numbers) + 1
        numbers[n] = name
        tiles.append(f'<button data-n="{n}"{" class=big" if big else ""}><img alt="{name}" src="data:image/webp;base64,{picture(name, 1440 if big else 800)}"><b>{n}</b></button>')
    parts.append(f'<section><h2><button class="s" data-s="{letter}">{letter}</button>{title}</h2><p>{text}</p><div class="g">{"".join(tiles)}</div></section>')
page = """<!doctype html><meta charset="utf-8"><title>Posters</title><style>
section{margin:0 0 44px}
h2{font:700 20px var(--font-sans);margin:0 0 4px;display:flex;gap:10px;align-items:center}
p{font:15px/1.5 var(--font-sans);color:var(--muted-foreground);margin:0 0 12px}
.g{display:grid;grid-template-columns:1fr 1fr;gap:10px}.big{grid-column:1/-1}
button{all:unset;cursor:pointer}
.g button{display:block}
.g img{width:100%;aspect-ratio:16/9;display:block;border-radius:4px;outline:4px solid transparent;outline-offset:1px}
.g b{display:inline-block;font:700 15px/20px var(--font-sans);margin-top:6px;padding:0 7px;border-radius:4px}
.g .on img{outline-color:var(--success)}.g .on b,.s.on{background:var(--success);color:#000}
.s{min-width:30px;height:30px;text-align:center;line-height:30px;border-radius:6px;background:var(--muted);color:var(--foreground)}
.l{position:sticky;bottom:0;padding:10px 0;background:var(--background)}
input{width:100%;box-sizing:border-box;font:15px var(--font-sans);padding:11px 12px;border:1px solid var(--border);border-radius:var(--radius);background:transparent;color:var(--foreground)}
</style>PARTS<div class="l"><input readonly aria-label="What you like" placeholder="Tap the posters and the style letters you like; they are listed here"></div>
<script>
const box=document.querySelector("input"),on=new Set();
document.body.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const k=b.dataset.n||b.dataset.s;on.has(k)?on.delete(k):on.add(k);b.classList.toggle("on");
const a=[...on];box.value=[...a.filter(x=>isNaN(x)).sort().map(x=>"style "+x),...a.filter(x=>!isNaN(x)).sort((x,y)=>x-y)].join(", ")});
box.addEventListener("focus",()=>box.select());
</script>"""
Path(sys.argv[1]).write_text(page.replace("PARTS", "".join(parts)))
(HERE / "numbers.json").write_text(json.dumps(numbers, indent=0))
print(len(numbers), "posters", round(Path(sys.argv[1]).stat().st_size / 1e6, 1), "MB")
