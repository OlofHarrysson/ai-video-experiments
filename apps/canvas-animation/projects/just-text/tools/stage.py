"""The stage every section of the film plays on: the Overload layers, plus shaders, memory and swarms of letters.

A clip is a Python file with FIRST and LAST (film frames), CUTS (frames where its memory starts empty) and draw(s, f), which returns a Picture.

    s.layers([...])                 the flat looks of film.py (ink, solid, rings, stack, ...) as a Picture
    s.shader("name", word="please", src=picture, amount=0.3, one="#FF1E8C")
                                    any fragment shader: tools/glsl/name.glsl or name.glsl beside the clip. Strings that are shapes, Pictures, numbers,
                                    tuples, lists of either, numpy arrays and "#RRGGBB" colours become uniforms; see tools/glsl/stage.glsl for what every
                                    shader can use, and put functions your own shaders share in shared.glsl beside the clip
    s.sim("coral", (640, 360), "grow", steps=8, ...)   a simulation on a grid of fixed size, the same in small and large films: runs the shader on its own
                                    last result (`uniform sampler2D last`), forgets at every cut
    s.table(array)                  numbers (height, width, 1 to 4) as a Picture
    s.swarm(ground, "SHOUT", ...)   up to a few hundred thousand letters flying in space, each with its own place, size, turn and colour
    s.over(a, b, ...)               stack Pictures; s.add_light(a, b, share=1.0) adds light
    s.image("path.png")             a painted picture with all its colours
    s.paint(picture, k, w, r, g, b)  a picture drawn in pure black, white, red (#FF0000), green (#00FF00) and blue (#0000FF) gets those five inks
    s.press("name", inks, zoom=1.1, ...)  the same with the plates beside the clip, moved, bent, swirled or stretched: see tools/glsl/press.glsl
    s.card("name", inks, dot, ...)  the same, and full stops that belong to places in the drawing and go where it goes
    s.actors("name", "k"), s.play(ground, [(actor, inks, pose), ...])   the letters of a drawing, cut out, each with a pose of its own: see tools/puppets.py
    s.ball(picture, x, y, r)        the full stop that runs through the film, flattened or stretched along an angle; or a list of them; flight(f, keys)
                                    gives its place and stretch on the way from one place to the next
    s.keep("trail", picture)        remember a Picture for the next frame; s.last("trail") is what was kept one frame ago (black after a cut)
    s.beat, s.hear("kick")          where the song is; how loud a part is now, 0 to 1. s.hit("synth") is 1 on an attack and falls to 0 in `beats`
"""
import json
from pathlib import Path

import cv2
import moderngl
import numpy as np
from PIL import Image, ImageDraw

import shapes
from engine import ADD, TRIANGLE, linear
from puppets import Puppets

HERE = Path(__file__).resolve().parent
SONG = json.loads((HERE.parent / "studies/end-5/song.json").read_text())
FPS, START, BEAT = SONG["fps"], SONG["start"], SONG["beat"]


def beats(f):
    """Where the song is while frame f is on screen; a hit belongs to the frame during which it sounds."""
    return ((f + 1) / FPS - START) / BEAT - 1e-6


def frame_at(beat):
    """The first frame that shows a beat."""
    return next(f for f in range(int((START + beat * BEAT) * FPS) - 2, 10**6) if beats(f) >= beat)


def flight(f, keys, longest=1.35):
    """The full stop on its way: (x, y, r, long, lean) for s.ball at film frame f, stretched by its speed.

    keys: (frame, x, y, r) or (frame, x, y, r, high) in order; `high` bends the way to that place into an arc that rises so many pixels above the straight line.
    A place that comes twice in one frame is a jump in size or position at a cut."""
    def at(t):
        t = min(max(t, keys[0][0]), keys[-1][0])
        a, b = next((a, b) for a, b in zip(keys, keys[1:]) if a[0] <= t <= b[0] and b[0] > a[0])
        u = (t - a[0]) / (b[0] - a[0])
        return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u - 4 * (b[4] if len(b) > 4 else 0) * u * (1 - u), a[3] + (b[3] - a[3]) * u
    x, y, r = at(f)
    p, q = at(f - 0.4), at(f + 0.4)
    way = float(np.hypot(q[0] - p[0], q[1] - p[1]))
    return x, y, r, min(1 + way / (9 * max(r, 1)), longest), float(np.arctan2(q[1] - p[1], q[0] - p[0]))


SWARM_V = """#version 410
in vec2 corner; in vec3 at; in vec4 spin; in vec4 tint; in float glyph;
uniform vec4 eye; uniform vec3 look; uniform float focus;
out vec2 uv; out vec4 colour; flat out float g; out float far;
mat3 rx(float a) { float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }
mat3 ry(float a) { float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }
mat3 rz(float a) { float c = cos(a), s = sin(a); return mat3(c, s, 0, -s, c, 0, 0, 0, 1); }
void main() {
  vec3 v = rz(spin.z) * ry(spin.y) * rx(spin.x) * vec3(corner * spin.w, 0.);
  vec3 q = rz(eye.z) * rx(eye.y) * ry(eye.x) * (at + v - look); q.z += eye.w;
  far = q.z; uv = corner + .5; colour = tint; g = glyph;
  gl_Position = q.z < 5. ? vec4(0, 0, 2, 1) : vec4(q.x * focus / 1280., q.y * focus / 720., (q.z / 20000.) * 2. * q.z - q.z, q.z);
}"""
SWARM_F = """#version 410
in vec2 uv; in vec4 colour; flat in float g; in float far; out vec4 o;
uniform sampler2D atlas; uniform float across, fog; uniform vec3 mist;
void main() {
  float i = floor(g + .5); vec2 c = vec2(mod(i, across), floor(i / across));
  float d = texture(atlas, (c + clamp(uv, .004, .996)) / across).r, w = fwidth(d);
  float a = clamp(.5 - d / max(w, 1e-5), 0., 1.) * colour.a;
  if (a < .35) discard;
  float m = fog > 0. ? 1. - exp(-far / fog) : 0.;
  o = vec4(mix(colour.rgb, mist, m), 1.);
}"""


class Picture:
    def __init__(self, buffer):
        self.buffer, self.texture = buffer, buffer.color_attachments[0]


class Stage(Puppets, shapes.Engine):
    def __init__(self, width=1920, height=1080, supersample=2, here=None):
        super().__init__(width, height, supersample)
        self.here = Path(here) if here else HERE
        self.free, self.busy, self.memory, self.next, self.programs, self.images, self.atlases = [], [], {}, {}, {}, {}, {}
        self.grids, self.state, self.source = {}, {}, {}
        self.f = 0

    # ---- frames and memory
    def forget(self):
        self.free += self.memory.values()
        self.memory = {}
        for size, p in self.state.values():
            self.grids.setdefault(size, []).append(p)
        self.state = {}

    def begin(self, f):
        self.f, self.beat = f, beats(f)

    def end(self):
        kept = set(map(id, self.next.values()))
        self.free += [b for b in self.memory.values() if id(b) not in kept]
        self.free += [b for b in self.busy if id(b) not in kept]
        self.memory, self.next, self.busy = self.next, {}, []

    def buffer(self, ground=(0, 0, 0, 0)):
        if self.free:
            b = self.free.pop()
        else:
            t = self.gl.texture(self.big, 4, dtype="f2")
            t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
            b = self.gl.framebuffer([t], self.gl.depth_renderbuffer(self.big))
        self.busy.append(b)
        b.use()
        b.clear(*ground, depth=1.0)
        return b

    def keep(self, name, picture):
        self.next[name] = picture.buffer

    def last(self, name):
        return Picture(self.memory[name]) if name in self.memory else Picture(self.buffer((0, 0, 0, 1)))

    # ---- the song
    def hear(self, part, ago=0):
        v = SONG["frames"][part]
        return v[min(max(self.f - ago, 0), len(v) - 1)]

    def hit(self, part, beats=0.5, floor=0.3):
        """Strength of the latest attack, falling to 0 within `beats`."""
        found = [(b, s) for b, s in SONG["hits"][part] if b <= self.beat + 0.05 and s >= floor and self.beat - b < beats]
        return max((s * (1 - max(0, self.beat - b) / beats) for b, s in found), default=0.0)

    # ---- drawing
    def layers(self, layers, ground="#000000"):
        """Flat looks. ground=None leaves the rest see-through."""
        b = self.buffer((*linear(ground)[:3], 1) if ground else (0, 0, 0, 0))
        screen, self.canvas = self.canvas, b
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        for d in layers:
            self.draw(d)
        self.gl.disable(moderngl.BLEND)
        self.canvas = screen
        return Picture(b)

    def compile(self, name):
        if name not in self.programs:
            path = next(p for d in (self.here, HERE / "glsl") if (p := d / f"{name}.glsl").exists())
            shared = self.here / "shared.glsl"
            self.source[name] = path.read_text() + (shared.read_text() if shared.exists() else "")
            code = (HERE / "glsl/stage.glsl").read_text() + (shared.read_text() if shared.exists() else "") + "\n#line 1\n" + path.read_text() + "\nvoid main() { stage_out = picture(gl_FragCoord.xy * px - .5 * D); }\n"
            p = self.gl.program(vertex_shader=TRIANGLE, fragment_shader=code)
            corners = self.gl.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4"))
            self.programs[name] = p, self.gl.simple_vertex_array(p, corners, "p")
        return self.programs[name]

    def shader(self, name, **values):
        program, quad = self.compile(name)
        unit, known = 0, set(program)

        def bind(key, texture):
            nonlocal unit
            if key in known and texture is not None:
                texture.use(unit)
                program[key].value = unit
                unit += 1

        for k, v in {"res": self.big, "px": 2560 / self.big[0], "beat": self.beat, "time": (self.f + 0.5) / FPS, "frame": float(self.f)}.items():
            if k in known:
                program[k].value = v
        for k, v in values.items():
            if k not in known and not (isinstance(v, str) and not v.startswith("#") and {f"{k}_ink", f"{k}_cell", f"{k}_box"} & known):
                if name in self.source and k not in self.source[name]:
                    raise KeyError(f"{name}.glsl has no uniform called {k}")
                continue  # the compiler dropped it because nothing depends on it
            if isinstance(v, Picture):
                bind(k, v.texture)
            elif isinstance(v, str) and v.startswith("#"):
                program[k].value = linear(v)[:3] if program[k].dimension == 3 else linear(v)
            elif isinstance(v, str):
                sil, ink, _, cell = self.shape(v)
                bind(k, sil); bind(f"{k}_ink", ink); bind(f"{k}_cell", cell)
                if f"{k}_box" in known:
                    program[f"{k}_box"].value = tuple(self.box(v))
            elif isinstance(v, (tuple, list)) and v and isinstance(v[0], str):
                program[k].value = [linear(c)[: program[k].dimension] for c in v]
            elif isinstance(v, np.ndarray) or isinstance(v, (tuple, list)) and v and isinstance(v[0], (tuple, list)):
                program[k].write(np.asarray(v, "f4").tobytes())
            else:
                program[k].value = tuple(map(float, v)) if isinstance(v, (tuple, list)) else v
        b = self.buffer()
        b.use()
        quad.render()
        return Picture(b)

    def box(self, name):
        if ":" not in name:
            return json.loads((shapes.SHAPES / f"{name}.box").read_text())
        return (-1230, -680, 1230, 680)

    def table(self, array):
        x = np.atleast_3d(np.asarray(array, "f4"))
        t = self.gl.texture((x.shape[1], x.shape[0]), x.shape[2], np.ascontiguousarray(x).tobytes(), dtype="f4")
        t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
        return Picture(type("Still", (), {"color_attachments": [t]})())

    def sim(self, name, grid, shader, steps=1, **values):
        def blank():
            if self.grids.get(grid):
                p = self.grids[grid].pop()
            else:
                t = self.gl.texture(grid, 4, dtype="f4")
                t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
                p = Picture(self.gl.framebuffer([t]))
            p.buffer.use()
            p.buffer.clear(0, 0, 0, 0)
            return p

        big, buffer = self.big, self.buffer
        for _ in range(steps):
            old, new = self.state[name][1] if name in self.state else blank(), blank()
            self.big, self.buffer = grid, lambda *_: new.buffer
            try:
                self.shader(shader, last=old, **values)
            finally:
                self.big, self.buffer = big, buffer
            self.grids.setdefault(grid, []).append(old)
            self.state[name] = grid, new
        return self.state[name][1]

    def paint(self, picture, k="#000000", w="#FFFFFF", r="#FF2A1F", g="#FF2A1F", b="#1F3BFF"):
        return self.shader("paint", src=picture, k_=k, w_=w, r_=r, g_=g, b_=b)

    def press(self, name, inks, zone=(0, 0, 0, 0), inks2=None, rest=None, crop=(0, 0, 0, 0), **move):
        """Print output-plates/NAME.png in five inks (black, white, red, green, blue); inks2 are used inside `zone`, `rest` is the ink round the drawing. An ink that
        is None is see-through, and so is all outside `crop` (left, top, right, bottom): lay such pictures over others with s.over.
        The moves are those of press.glsl; zoom may be one number."""
        see = [float(c is None) for c in inks]
        inks, inks2 = [c or "#000000" for c in inks], [c or "#000000" for c in inks2 or inks]
        v = dict(at=(0, 0), pivot=(0, 0), zoom=(1, 1), rot=0.0, dial=(0, 0, 0, 0), swirl=(0, 0, 1, 0), swirl2=(0, 0, 1, 0), bulge=(0, 0, 1, 0), bulge2=(0, 0, 1, 0), wave=(0, 1, 0, 0), pull=(0, 0, 0, 0)) | move
        v["from"] = v.pop("grows", (0, 0))
        v["zoom"] = v["zoom"] if isinstance(v["zoom"], tuple) else (v["zoom"],) * 2
        v |= dict(zip(("k_", "w_", "r_", "g_", "b_"), inks)) | dict(zip(("k2", "w2", "r2", "g2", "b2"), inks2))
        return self.shader("press", src=self.image(self.here / f"output-plates/{name}.png"), zone=zone, crop=crop, see=see, rest=(*linear(rest)[:3], 1) if rest else (0, 0, 0, 0), **v)

    def card(self, name, inks, dot=None, at=(0, 0), pivot=None, zoom=1.0, rot=0.0, off=(0, 0), **move):
        """A drawing pushed, blown up and turned round `pivot` (else round its dot), with the full stop in it. dot: x, y, radius, how long, lean, as places in
        the drawing, or a list of these; off: how far the full stops are from there on the screen."""
        dots = [d for d in (dot if isinstance(dot, list) else [dot]) if d]
        px, py = pivot or (dots[0][:2] if dots else (0, 0))
        zx, zy = zoom if isinstance(zoom, tuple) else (zoom, zoom)
        c, z = np.cos(rot), np.sin(rot)
        p = self.press(name, inks, at=at, pivot=(px, py), zoom=(zx, zy), rot=rot, **move)
        put = [(px + at[0] + off[0] + c * (x - px) * zx - z * (y - py) * zy, py + at[1] + off[1] + z * (x - px) * zx + c * (y - py) * zy, r * min(zx, zy), *(form or (1.0, 0.0))) for x, y, r, *form in dots]
        return self.ball(p, put) if put else p

    def ball(self, picture, x, y=0, r=0, long=1.0, lean=0.0, colour="#FF2A1F", rim="#000000", wide=0.0):
        """x may be a list of (x, y, r, long, lean); it is `long` times as long in the direction `lean` (y points down)."""
        balls = [(tuple(b) + (1.0, 0.0))[:5] if len(b) < 5 else b for b in x] if isinstance(x, (list, tuple)) else [(x, y, r, long, lean)]
        balls = [b for b in balls if b[2] > 0]
        if not balls:
            return picture
        pad = balls + [(0, 0, 0, 1, 0)] * (8 - len(balls))
        return self.shader("ball", src=picture, at=np.array([b[:4] for b in pad], "f4"), lean=np.array([-b[4] for b in pad], "f4"), n=len(balls), one=colour, rim=rim, wide=float(wide))

    def over(self, *pictures):
        b = self.buffer()
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        self._lay(b, pictures, 1.0)
        return Picture(b)

    def add_light(self, *pictures, share=1.0):
        b = self.buffer((0, 0, 0, 1))
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE
        self._lay(b, pictures, share)
        return Picture(b)

    def _lay(self, b, pictures, share):
        b.use()
        for i, p in enumerate(pictures):
            p.texture.use(0)
            self.add["src"].value, self.add["share"].value = 0, 1.0 if i == 0 else share
            self.add_pass.render()
        self.gl.disable(moderngl.BLEND)

    def image(self, path):
        """A painted picture. Black stays black; use its brightness as a mask in a shader if it needs to be see-through. What lies in a folder called output-plates
        says how much of each ink there is at a place, so its numbers are not turned into light; the steps of its pixels are rounded off, and the shader makes the
        edge sharp again."""
        path = Path(path)
        if path not in self.images:
            x = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
            if path.parent.name != "output-plates":
                x = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
            elif not path.stem.endswith("-ids"):
                x = cv2.GaussianBlur(x, (0, 0), 0.9)
            self.still(path, x)
        return self.images[path]

    def still(self, name, x):
        """Keep the numbers (height, width, 3) as the picture `name`."""
        t = self.gl.texture((x.shape[1], x.shape[0]), 4, np.dstack([x, np.ones(x.shape[:2])]).astype(np.float16).tobytes(), dtype="f2")
        t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
        self.images[name] = Picture(type("Still", (), {"color_attachments": [t]})())

    def picture(self, buffer):
        return Picture(buffer)

    # ---- swarms
    def atlas(self, glyphs, face):
        key = (glyphs, face)
        if key not in self.atlases:
            n, cell = int(np.ceil(len(glyphs) ** 0.5)), 256
            full = np.full((n * cell, n * cell), 1.0, np.float32)
            for i, c in enumerate(glyphs):
                font = shapes.font(face, 700) if face in shapes.FONTS else shapes.ImageFont.truetype(face, 700)
                im = Image.new("L", (1024, 1024))
                l, t, r, b = font.getbbox(c)
                size = max(r - l, b - t)
                ImageDraw.Draw(im).text((512 - (l + r) / 2, 512 - (t + b) / 2), c, fill=255, font=font)
                k = 900 / max(size, 1)
                im = np.asarray(im.transform((1024, 1024), Image.AFFINE, (1 / k, 0, 512 - 512 / k, 0, 1 / k, 512 - 512 / k), Image.BICUBIC))
                d = cv2.resize(shapes.distance(im > 127) / 1024, (cell, cell), interpolation=cv2.INTER_AREA)
                full[i // n * cell:(i // n + 1) * cell, i % n * cell:(i % n + 1) * cell] = d
            t = self.gl.texture(full.shape[::-1], 1, full.tobytes(), dtype="f4")
            t.build_mipmaps()
            t.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR
            t.anisotropy = 8.0
            self.atlases[key] = t, n
        return self.atlases[key]

    def swarm(self, ground, glyphs, at, size, colour, which=None, turns=None, face="anton", eye=(0, 0, 0, 2000), look=(0, 0, 0), focus=2000, fog=0, mist="#000000"):
        """Letters in space. at (N, 3) in design pixels with z away from us, size (N,), colour (N, 3 or 4) linear, which (N,) index into glyphs,
        turns (N, 3) round x, y, z. eye: turn left/right, up/down, roll, distance to `look`. ground is a Picture to draw on, or None."""
        n = len(at)
        colour = np.broadcast_to(np.asarray(colour, "f4"), (n, len(np.atleast_2d(colour)[0])))
        data = np.zeros((n, 12), "f4")
        data[:, :3] = at
        data[:, 3:6] = 0 if turns is None else turns
        data[:, 6] = size
        data[:, 7:7 + colour.shape[1]] = colour
        if colour.shape[1] == 3:
            data[:, 10] = 1
        data[:, 11] = 0 if which is None else which
        if "swarm" not in self.programs:
            p = self.gl.program(vertex_shader=SWARM_V, fragment_shader=SWARM_F)
            self.programs["swarm"] = p, self.gl.buffer(np.array([-.5, -.5, .5, -.5, -.5, .5, .5, .5], "f4"))
        p, corners = self.programs["swarm"]
        texture, across = self.atlas(glyphs, face)
        b = self.buffer()
        if ground is not None:
            self._lay(b, [ground], 1.0)
        texture.use(0)
        for k, v in dict(atlas=0, across=float(across), eye=tuple(map(float, eye)), look=tuple(map(float, look)), focus=float(focus), fog=float(fog), mist=linear(mist)[:3]).items():
            if k in p:
                p[k].value = v
        buf = self.gl.buffer(data.tobytes())
        vao = self.gl.vertex_array(p, [(corners, "2f", "corner"), (buf, "3f 4f 4f 1f/i", "at", "spin", "tint", "glyph")])
        self.gl.enable(moderngl.DEPTH_TEST)
        vao.render(moderngl.TRIANGLE_STRIP, instances=n)
        self.gl.disable(moderngl.DEPTH_TEST)
        vao.release(); buf.release()
        return Picture(b)

    def inside(self, shape, n, seed=0):
        """n points spread over a word, (n, 2) in design pixels, and the number of the letter each is in."""
        key = ("inside", shape, n, seed)
        if key not in self.images:
            made = shapes.lettering(shape) if shape.startswith(("poster:", "mono:")) else list(np.load(shapes.SHAPES / f"{shape}.npz").values())
            y, x = np.where(made[0] < -2)
            k = np.random.default_rng(seed).integers(0, len(x), n)
            jitter = np.random.default_rng(seed + 1).random((n, 2))
            self.images[key] = np.stack([x[k] - 1280 + jitter[:, 0], y[k] - 720 + jitter[:, 1]], 1).astype("f4"), made[2][y[k], x[k]]
        return self.images[key]

    # ---- to the screen
    def show(self, picture, bloom=0.045, grain=0.035):
        src, small = picture.texture, self.halo[0].size
        for fb, direction in zip(self.halo, ((1, 0), (0, 1))):
            fb.use()
            src.use(0)
            self.blur["src"].value, self.blur["dir"].value, self.blur["size"].value = 0, direction, small
            self.blur_pass.render()
            src = fb.color_attachments[0]
        self.out.use()
        picture.texture.use(0)
        src.use(1)
        for k, v in dict(big=0, glow=1, size=self.size, seed=float(self.f), bloom=bloom, grain=grain, weave=(0.0, 0.0)).items():
            self.post[k].value = v
        self.post_pass.render()
        return np.frombuffer(self.out.read(components=3), np.uint8).reshape(self.size[1], self.size[0], 3)
