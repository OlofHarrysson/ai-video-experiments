"""A picture as a pane of glass that breaks: flat pieces with thickness, thrown at the camera, each still carrying its part of the picture."""
import cv2
import moderngl
import numpy as np

VERTEX = """#version 410
in vec3 at; in vec3 middle; in vec3 across; in vec4 dice; in float kind;
uniform float t, focus, distance_, flat_; uniform vec2 hit; uniform vec3 throw_, sun;
out vec2 uv; out vec3 normal_; flat out float k; flat out float r; out vec3 place;
mat3 axis(vec3 a, float w) { float c = cos(w), s = sin(w), i = 1. - c; return mat3(c + a.x * a.x * i, a.y * a.x * i + a.z * s, a.z * a.x * i - a.y * s, a.x * a.y * i - a.z * s, c + a.y * a.y * i, a.z * a.y * i + a.x * s, a.x * a.z * i + a.y * s, a.y * a.z * i - a.x * s, c + a.z * a.z * i); }
void main() {
  vec2 away = middle.xy - hit; float far = length(away) / 1500., late = max(t - far * .22, 0.);
  mat3 m = axis(normalize(dice.xyz - .5 + 1e-3), late * (2. + 9. * dice.w) * (dice.x > .5 ? 1. : -1.));
  vec3 q = middle + m * (at - middle);
  vec2 dir = away / max(length(away), 1.);
  q += vec3(dir * (500. + 1500. * dice.y) * late * throw_.x, -(500. + 2600. * dice.z * dice.z) * late * throw_.z); q.y += throw_.y * late * late * 900.;
  uv = at.xy / vec2(2560., 1440.) + .5; normal_ = m * across; k = kind; r = dice.w; place = q;
  if (flat_ > .5) { q.xy += sun.xy / sun.z * (0. - q.z + 160.) * -1. * -1.; q.z = 160.; }
  float z = q.z + distance_; gl_Position = z < 20. ? vec4(0, 0, 2, 1) : vec4(q.xy * focus / vec2(1280., 720.), z * 2. * z / 20000. - z, z);
}"""
FRAGMENT = """#version 410
in vec2 uv; in vec3 normal_; flat in float k; flat in float r; in vec3 place; out vec4 o; uniform sampler2D src; uniform float flat_; uniform vec3 one, two, three, shade, sun;
void main() {
  if (flat_ > .5) { if (r > .3) discard; o = vec4(shade, 1); return; }
  vec3 n = normalize(normal_), l = normalize(sun); vec3 c;
  if (k < .5) { c = texture(src, uv).rgb; float s = abs(dot(n, normalize(l + vec3(0, 0, -1)))); c = mix(c * (.55 + .6 * abs(n.z)), vec3(1.3), smoothstep(.955, .965, s)); }
  else if (k < 1.5) { float s = abs(dot(n, l)); c = s > .75 ? vec3(1.3) : s > .35 ? one : two; }
  else c = dot(n, l) > 0. ? one : three;
  o = vec4(c, 1);
}"""


def pieces(hit, n, seed):
    """Triangles of all pieces: dense near the blow. Rows of place, middle, normal, four dice, kind (0 front, 1 edge, 2 back)."""
    rng, rows = np.random.default_rng(seed), []
    a, r = rng.random(n) * 2 * np.pi, 60 * (2600 / 60) ** rng.random(n) ** 0.8
    x, y = hit[0] + r * np.cos(a), hit[1] + r * np.sin(a)
    keep = (abs(x) < 1330) & (abs(y) < 760)
    box = cv2.Subdiv2D((-4000, -4000, 8000, 8000))
    for p in zip(x[keep], y[keep]):
        box.insert((float(p[0]), float(p[1])))
    facets, _ = box.getVoronoiFacetList([])
    frame = np.array([[-1280, -720], [1280, -720], [1280, 720], [-1280, 720]], np.float32)
    for facet in facets:
        area, poly = cv2.intersectConvexConvex(np.asarray(facet, np.float32), frame)
        if poly is None or area < 40:
            continue
        poly = poly[:, 0]
        c, dice, z = np.array([*poly.mean(0), 0]), rng.random(4), 13.0
        put = lambda p, h, m, kind: rows.append([*p, h, *c, *m, *dice, kind])
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            e = np.array([q[1] - p[1], p[0] - q[0], 0]) / max(np.hypot(*(q - p)), 1e-3)
            for kind, h, m in ((0, -z, (0, 0, -1)), (2, z, (0, 0, 1))):
                put(c[:2], h, m, kind), put(p, h, m, kind), put(q, h, m, kind)
            for v, h in ((p, -z), (q, -z), (q, z), (p, -z), (q, z), (p, z)):
                put(v, h, e, 1)
    return np.array(rows, "f4")


def fly(s, ground, picture, t, hit=(260, -60), n=420, seed=4, throw=(1, 1, 1), focus=1500, sun=(.5, .9, -.8), shadow="#1238E8", one="#00E5FF", two="#0048A8", three="#003C78"):
    from engine import linear
    if "shards" not in s.programs:
        p = s.gl.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        s.programs["shards"] = p, {}
    p, made = s.programs["shards"]
    if (hit, n, seed) not in made:
        rows = pieces(hit, n, seed)
        b = s.gl.buffer(rows.tobytes())
        made[hit, n, seed] = s.gl.vertex_array(p, [(b, "3f 3f 3f 4f 1f", "at", "middle", "across", "dice", "kind")])
    b = s.buffer()
    s._lay(b, [ground], 1.0)
    picture.texture.use(0)
    for k, v in dict(src=0, t=float(t), focus=float(focus), distance_=float(focus), hit=hit, throw_=throw, sun=sun, one=linear(one)[:3], two=linear(two)[:3], three=linear(three)[:3], shade=linear(shadow)[:3]).items():
        if k in p:
            p[k].value = v
    for flat in ([1.0, 0.0] if shadow else [0.0]):
        p["flat_"].value = flat
        if not flat:
            s.gl.enable(moderngl.DEPTH_TEST)
        made[hit, n, seed].render(moderngl.TRIANGLES)
    s.gl.disable(moderngl.DEPTH_TEST)
    return type(ground)(b)
