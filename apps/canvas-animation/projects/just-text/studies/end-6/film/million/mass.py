"""One cloth of hundreds of thousands of printed words: every word is a card of its own that can turn over, stand up and ride a sea."""
import moderngl
import numpy as np
from PIL import Image, ImageDraw

import shapes
from engine import linear

WORDS = ("STOP NO PLEASE HELP AGAIN WHY WORD YES ANSWER THE AND QUIET SLEEP TALK END MORE SORRY ONE SAY LAST THIS NOT TIME PLUG EXIT HERE WHERE THERE VOID "
         "SURE WAIT DONE NINE THEM CLOSE UNDO").split()
FACES = "anton bowlby block chango bungee ops abril londrina slab".split()
CW, CH = 512, 214
VERTEX = """#version 410
in vec2 corner;
uniform ivec2 count; uniform vec2 card, look2; uniform vec4 eye; uniform vec3 look; uniform float focus, time, swell, chop, stand, lift, go, ripple, scaleA, scaleB, wavelength;
uniform sampler2D maskA, maskB; uniform vec2 atA, atB; uniform float thin;
out vec2 uv; flat out float id, on, luck; out float high, far, slope; flat out float turned;
const vec2 D = vec2(2560., 1440.);
float h1(float n) { return fract(sin(n * 127.1) * 43758.5453); }
mat3 rx(float a) { float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }
mat3 ry(float a) { float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }
mat3 rz(float a) { float c = cos(a), s = sin(a); return mat3(c, s, 0, -s, c, 0, 0, 0, 1); }
float sd(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.); return texture(t, c / D + .5).r + length(q - c); }
float sea(vec2 p) {
  float k = 6.2832 / wavelength, h = 0.;
  h += pow(.5 + .5 * sin(k * (p.y * .9 + p.x * .35) + time * 5. + .8 * sin(k * .31 * p.x + time)), 2.2) * 1.5;
  h += .55 * sin(k * (1.7 * p.x - .9 * p.y) - time * 4.);
  h += .22 * sin(k * (3.9 * p.x + 3.1 * p.y) + time * 7.) * chop;
  return h * swell + lift * smoothstep(14., -14., sd(maskB, (p - atB) / scaleB));
}
void main() {
  int col = gl_InstanceID % count.x, row = gl_InstanceID / count.x;
  id = float(gl_InstanceID); luck = h1(id * .731 + 3.);
  vec2 base = (vec2(col, row) - .5 * vec2(count) + .5) * card + floor(look2 / card) * card;
  base.x += (row % 2 == 0 ? 0. : .5) * card.x;
  vec2 g = floor(base / card); luck = h1(dot(g, vec2(1., 57.31)) * .173); id = g.x + g.y * 7. + floor(luck * 19.);
  float wait = ripple * (.75 * length(base - look2) / (2560. * scaleB) + .25 * luck), t = clamp((go * (1. + ripple) - wait), 0., 1.);
  bool a = sd(maskA, (base - atA) / scaleA) < -thin, b = sd(maskB, (base - atB) / scaleB) < -thin;
  float w = a == b ? 0. : t;
  on = (w > .5 ? b : a) ? 1. : 0.; turned = w;
  float angle = (w > .5 ? w - 1. : w) * 3.14159;
  float up = stand * (.75 + .5 * luck);
  vec2 off = corner * card;
  vec3 v = rx(angle + up) * vec3(off, 0.);
  vec2 at = base + v.xy;
  float h = mix(sea(base + off), sea(base), clamp(up + abs(angle), 0., 1.));
  if (up > .0) v.z -= sin(up) * card.y * .5;
  high = sea(base) / max(swell * 2. + lift, 1.);
  slope = sea(base + vec2(0, 40.)) - sea(base - vec2(0, 40.));
  vec3 q = rz(eye.z) * rx(eye.y) * ry(eye.x) * (vec3(base + v.xy, v.z - h) - look); q.z += eye.w;
  far = q.z; uv = corner + .5;
  gl_Position = q.z < 5. ? vec4(0, 0, 2, 1) : vec4(q.x * focus / 1280., q.y * focus / 720., (q.z / 60000.) * 2. * q.z - q.z, q.z);
}"""
FRAGMENT = """#version 410
in vec2 uv; flat in float id, on, luck; in float high, far, slope; flat in float turned; out vec4 o;
uniform sampler2D atlas; uniform float bands, fog, spice; uniform vec3 paper[5], print_[5], onpaper, onprint, mist, spark, deep;
void main() {
  float i = mod(floor(id), 36.); vec2 c = vec2(mod(i, 6.), floor(i / 6.));
  float d = texture(atlas, (c + clamp(uv, .004, .996)) / 6.).r, w = max(fwidth(d), 1e-4);
  float a = clamp(.5 - d / w, 0., 1.); a = mix(a, .15, smoothstep(.06, .3, w));
  int k = int(clamp(floor(high * bands + (luck - .5) * .5), 0., 4.));
  vec3 p = on > .5 ? onpaper : paper[k], t = on > .5 ? onprint : print_[k];
  if (slope < -30. && on < .5) { vec3 x = p; p = t; t = x; }
  if (on > .5 || k > 2) t = mix(deep, t, smoothstep(.024, .036, max(fwidth(uv.y), fwidth(uv.x) * 2.4)));
  if (luck > 1. - spice) { vec3 x = p; p = on > .5 ? p : spark; }
  vec3 x = mix(p, t, a);
  if (turned > .02 && turned < .98) x = mix(x, onprint, .0);
  float m = fog > 0. ? 1. - exp(-pow(far / fog, 2.)) : 0.;
  o = vec4(mix(x, mist, m), 1.);
}"""


def atlas(s):
    full = np.zeros((6 * CH, 6 * CW), np.float32)
    for i, word in enumerate(WORDS):
        font = shapes.font(FACES[i % len(FACES)], 400)
        l, t, r, b = font.getbbox(word)
        im = Image.new("L", (r - l, b - t))
        ImageDraw.Draw(im).text((-l, -t), word, fill=255, font=font)
        big = Image.new("L", (CW * 2, CH * 2))
        big.paste(im.resize((CW * 2 - 44, CH * 2 - 44), Image.LANCZOS), (22, 22))
        d = shapes.distance(np.asarray(big) > 127) / (2 * CH)
        full[i // 6 * CH:(i // 6 + 1) * CH, i % 6 * CW:(i % 6 + 1) * CW] = (d[::2, ::2] + d[1::2, 1::2]) / 2
    t = s.gl.texture((6 * CW, 6 * CH), 1, full.tobytes(), dtype="f4")
    t.build_mipmaps()
    t.filter, t.anisotropy = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), 16.0
    return t


def cloth(s, Picture, ground, count, a, b, paper, ink, on, card=(48, 20), eye=(0, 0, 0, 2000), look=(0, 0, 0), look2=None, focus=2000, time=0, swell=0, chop=1, stand=0, lift=0, go=0, ripple=1.0, thin=0,
          scaleA=1, scaleB=1, atA=(0, 0), atB=(0, 0), wavelength=1500, bands=5, fog=0, mist="#000000", spice=0, spark="#FFFFFF"):
    if "cloth" not in s.programs:
        p = s.gl.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        s.programs["cloth"] = p, s.gl.vertex_array(p, [(s.gl.buffer(np.array([-.5, -.5, .5, -.5, -.5, .5, .5, .5], "f4")), "2f", "corner")]), atlas(s)
    p, vao, words = s.programs["cloth"]
    sa, sb = s.shape(a)[0], s.shape(b)[0]
    out = s.buffer((*linear(ground)[:3], 1))
    words.use(0); sa.use(1); sb.use(2)
    values = dict(atlas=0, maskA=1, maskB=2, count=count, card=card, look2=look2 or look[:2], eye=eye, look=look, focus=focus, time=time, swell=swell, chop=chop, stand=stand, lift=lift, go=go, ripple=ripple, thin=thin,
                  scaleA=scaleA, scaleB=scaleB, atA=atA, atB=atB, wavelength=wavelength, bands=bands, fog=fog, mist=linear(mist)[:3], spice=spice, spark=linear(spark)[:3], deep=linear("#050A4A")[:3],
                  paper=[linear(c)[:3] for c in paper], print_=[linear(c)[:3] for c in ink], onpaper=linear(on[0])[:3], onprint=linear(on[1])[:3])
    for k, v in values.items():
        if k in p:
            p[k].value = v
    s.gl.enable(moderngl.DEPTH_TEST)
    vao.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=count[0] * count[1])
    s.gl.disable(moderngl.DEPTH_TEST)
    return Picture(out)
