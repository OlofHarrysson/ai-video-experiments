// Letters as slabs in the dark. Each turns round its own upright axis and leans from its feet; one lamp, one floor, real shadows.
uniform sampler2D word; uniform usampler2D word_cell; uniform float own[8];   // own: which numbered pieces belong to a letter, as bits
uniform vec4 col[8];       // of every letter: left, right, top, bottom in the drawing
uniform vec4 pose[8];      // turn, lean, shift in x, shift in z
uniform int letters; uniform float depth;
uniform vec3 cam, aim; uniform float lens, roll;
uniform vec3 lamp; uniform float power, lampred, back, floor_, haze;   // back: brightness of the glow behind them
uniform float bright, tones, reach, pool; uniform vec2 spot;
uniform vec3 face, sides, ground, glow;
float ld(int i, vec2 q) { vec4 c = col[i]; vec2 k = clamp(q, c.xz, c.yw); float o = length(q - k); if (o > 0.) return o + .3; float s = sd(word, q); return ((int(own[i]) >> letter(word_cell, q)) & 1) == 1 ? s : abs(s) + 1.; }
void into(int i, vec3 o, vec3 d, out vec3 a, out vec3 b) {
  vec4 c = col[i], s = pose[i]; vec3 foot = vec3((c.x + c.y) * .5, c.w, 0);
  a = o - foot - vec3(s.z, 0, s.w); b = d;
  mat2 l = turn(s.y); a.yz = l * a.yz; b.yz = l * b.yz;
  mat2 t = turn(s.x); a.xz = t * a.xz; b.xz = t * b.xz;
  a += foot; if (abs(b.z) < 1e-5) b.z = 1e-5;
}
float hit(int i, vec3 o, vec3 d, float far, int steps, out vec3 n) {
  vec3 a, b; into(i, o, d, a, b); n = vec3(0);
  float u = (-depth - a.z) / b.z, v = (depth - a.z) / b.z, t = max(min(u, v), 0.), e = min(max(u, v), far), s = max(length(b.xy), 1e-5);
  vec4 c = col[i]; vec2 lo = (c.xz - a.xy) / b.xy, hi = (c.yw - a.xy) / b.xy, m = min(lo, hi), k = max(lo, hi);
  float t0 = max(t, max(m.x, m.y)); e = min(e, min(k.x, k.y)); if (e < t0) return FAR;
  float h = ld(i, a.xy + b.xy * t0);
  bool front = t0 == t; t = t0; vec3 w;
  if (h < 0. && front) { w = vec3(0, 0, -sign(b.z)); }
  else {
    bool got = false;
    for (int j = 0; j < steps; j++) { t += max(h, .5) / s; if (t > e) return FAR; h = ld(i, a.xy + b.xy * t); if (h < .3) { got = true; break; } }
    if (!got) return FAR;
    vec2 q = a.xy + b.xy * t; float g = 5.;
    w = vec3(normalize(vec2(sd(word, q + vec2(g, 0)) - sd(word, q - vec2(g, 0)), sd(word, q + vec2(0, g)) - sd(word, q - vec2(0, g))) + 1e-6), 0);
  }
  vec4 z = pose[i]; w.xz = turn(-z.x) * w.xz; w.yz = turn(-z.y) * w.yz; n = w; return t;
}
float dark(vec3 q) {
  vec3 l = lamp - q; float r = length(l); vec3 n; l /= r;
  for (int i = 0; i < letters; i++) if (hit(i, q + l * 4., l, r, 90, n) < r) return 0.;
  return 1.;
}
// flat inks: light falls in steps, like the plates of a print
float plates(float x) { return tones > 0. ? clamp(ceil(x * tones - .35), 0., tones) / tones : 1.; }
vec4 picture(vec2 p) {
  vec3 o, d, n = vec3(0), m; view(p, cam, aim, lens, roll, o, d);
  float t = FAR; int id = -1;
  for (int i = 0; i < letters; i++) { float h = hit(i, o, d, t, 160, m); if (h < t) { t = h; n = m; id = i; } }
  float fl = d.y > 0. ? (floor_ - o.y) / d.y : FAR;
  vec3 c = vec3(0);
  if (back > 0.) { vec2 g = vec2(d.x * .8, d.y * 1.25 + .08); c = fade(glow, power * pow(plates(1.15 - length(g) * 1.35), 2.)); }
  if (id >= 0 && t < fl) {
    vec3 q = o + d * t, l = lamp - q; float r = length(l), lit = dot(n, l) > 0. ? dark(q + n * 1.5) : 0.;
    vec3 a, b; into(id, q, d, a, b); bool fr = a.z < -depth + 1.5 || a.z > depth - 1.5;
    float k = plates(max(dot(n, l / r), 0.) * bright / (1. + pow(r / reach, 2.)));
    c = fade(fr ? face : sides, power * lit * (tones > 0. ? k * k : 1.));
    if (!fr && back > 0.) c = vec3(0);
  } else if (fl < FAR) {
    vec3 q = o + d * fl; float lit = dark(q - vec3(0, 1, 0));
    float k = pool > 0. ? step(length((q.xz - spot) / vec2(1., .8)), pool) : 1.;
    if (back > 0.) k = pow(plates(.3 + .9 * exp(-length(q.xz - lamp.xz) / reach)), 1.5);
    c = fade(ground, power * lit * k);
  }
  return vec4(c, 1.);
}
