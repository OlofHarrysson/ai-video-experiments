# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""All drawings of the board as one numbered page to point at.

    uv run --script page.py OUT.html

The numbers follow designs.json, two versions of each word after each other; those in LEFT_OUT are not shown. numbers.json says which number is which drawing."""
import base64, io, json, sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
LEFT_OUT = {"cancel-1"}  # its C is an O
names = [f"{n}-{k}" for n in json.loads((HERE / "designs.json").read_text())["designs"] for k in (1, 2)]
names = [n for n in names if n not in LEFT_OUT and (HERE / f"output-takes/{n}.png").exists()]
tiles = []
for i, name in enumerate(names, 1):
    buf = io.BytesIO()
    Image.open(HERE / f"output-takes/{name}.png").resize((720, 405), Image.LANCZOS).save(buf, "WEBP", quality=72, method=5)
    tiles.append(f'<button data-n="{i}"><img alt="{name}" src="data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}"><b>{i}</b></button>')
page = """<!doctype html><meta charset="utf-8"><title>Style board</title><style>
.g{display:grid;grid-template-columns:1fr 1fr;gap:10px}
button{all:unset;position:relative;cursor:pointer;aspect-ratio:16/9;border-radius:6px;overflow:hidden;outline:4px solid transparent;outline-offset:1px}
button img{width:100%;height:100%;display:block}
button b{position:absolute;left:6px;top:6px;font:700 15px var(--font-sans);background:#000;color:#fff;padding:2px 8px;border-radius:4px}
button.on{outline-color:var(--success)}button.on b{background:var(--success);color:#000}
.l{display:flex;gap:8px;margin-top:16px;align-items:center}
input{flex:1;font:15px var(--font-sans);padding:10px 12px;border:1px solid var(--border);border-radius:var(--radius);background:transparent;color:var(--foreground)}
@media(max-width:500px){.g{grid-template-columns:1fr}}
</style><div class="g">TILES</div><div class="l"><input readonly aria-label="Numbers you like" placeholder="Tap the ones you like and their numbers appear here"></div>
<script>
const box=document.querySelector("input"),on=new Set();
document.querySelector(".g").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const n=+b.dataset.n;on.has(n)?on.delete(n):on.add(n);b.classList.toggle("on");box.value=[...on].sort((a,b)=>a-b).join(", ")});
box.addEventListener("focus",()=>box.select());
</script>"""
Path(sys.argv[1]).write_text(page.replace("TILES", "".join(tiles)))
(HERE / "numbers.json").write_text(json.dumps({i: n for i, n in enumerate(names, 1)}, indent=0))
print(len(names), "drawings", round(Path(sys.argv[1]).stat().st_size / 1e6, 1), "MB")
