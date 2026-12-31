// Shared by every shader of this clip, after tools/glsl/stage.glsl. Space: x right, y down, z away from us; a word stands in the plane z = 0.
uniform vec3 cam, aim; uniform float roll, lens; uniform vec2 shift;   // shift: where on screen `aim` lands without turning the camera
uniform sampler2D word; uniform usampler2D word_cell; uniform vec4 word_box;
uniform vec2 tile;            // size of one repeat of the word, or 0
const float FAR = 1e9;

void ray(vec2 p, out vec3 o, out vec3 d) {
  p = turn(-roll) * (p - shift); o = cam;
  vec3 f = normalize(aim - cam), r = normalize(cross(vec3(0, 1, 0), f)), n = cross(f, r);
  d = normalize(r * p.x + n * p.y + f * lens);
  if (abs(d.z) < 1e-5) d.z = 1e-5; if (abs(d.y) < 1e-6) d.y = 1e-6; if (abs(d.x) < 1e-6) d.x = 1e-6;
}
vec2 side(sampler2D t, vec2 q) { float e = 5.; return normalize(vec2(sd(t, q + vec2(e, 0)) - sd(t, q - vec2(e, 0)), sd(t, q + vec2(0, e)) - sd(t, q - vec2(0, e))) + 1e-6); }

// a word cut out of a block between z0 and z1, hit exactly: steps are taken in the plane of the word
float prism(sampler2D w, vec3 o, vec3 d, float z0, float z1, int steps, out vec3 n) {
  float a = (z0 - o.z) / d.z, b = (z1 - o.z) / d.z, t = max(min(a, b), 0.), e = max(a, b), s = max(length(d.xy), 1e-5); n = vec3(0);
  if (e < t) return FAR;
  float h = sd(w, o.xy + d.xy * t);
  if (h < 0.) { n = vec3(0, 0, -sign(d.z)); return min(a, b) > 0. ? t : FAR; }
  for (int i = 0; i < steps; i++) {
    t += max(h, .4) / s; if (t > e) return FAR;
    h = sd(w, o.xy + d.xy * t);
    if (h < .3) { n = vec3(side(w, o.xy + d.xy * t), 0); return t; }
  }
  return FAR;
}

// a landscape of letters: letter k of repeat c stands lift(k, c) above the ground z = 0 (towards us) or, when negative, is a hole in it
struct Hit { float t; vec3 n; int id; vec2 cell; vec2 q; float h; };   // id -1: the ground
float lift(int id, vec2 cell);
float skip(vec2 x);            // how far one may surely go sideways without meeting a letter that stands or a hole; 0 when not known
float highest, lowest;
void place(vec2 x, out vec2 q, out vec2 cell, out float room) {
  if (tile.x > 0.) { cell = floor(x / tile + .5); q = x - cell * tile; vec2 e = .5 * tile - abs(q); room = min(e.x, e.y) + 1.; }
  else { cell = vec2(0); q = x; room = FAR; }
}
Hit relief(vec3 o, vec3 d, float t, float far, int steps) {
  Hit r = Hit(FAR, vec3(0, 0, -1), -1, vec2(0), vec2(0), 0.);
  float s = max(length(d.xy), 1e-5), into = (-highest - o.z) / d.z;
  if (o.z < -highest) { if (d.z <= 0.) return r; t = max(t, into); }
  vec2 q, c; float room;
  for (int i = 0; i < steps && t < far; i++) {
    vec3 x = o + d * t; place(x.xy, q, c, room);
    if (d.z < 0. && x.z < -highest) return r;
    float h = sd(word, q); int id = h < 0. ? letter(word_cell, q) : -1;
    float z = id < 0 ? 0. : -lift(id, c), next = t + max(max(min(abs(h), room), skip(x.xy)), .5) / s;
    r.q = q; r.cell = c; r.id = id; r.h = h;
    if (x.z > z + .8) {                       // walked into something from the side
      vec2 g = side(word, q); r.t = t; r.n = vec3(id < 0 ? -g : g, 0); return r;
    }
    float top = (z - o.z) / d.z;
    if (d.z > 0. && top <= next) { r.t = max(top, t); r.n = vec3(0, 0, -1); vec2 y = (o + d * r.t).xy; place(y, r.q, r.cell, room); r.h = sd(word, r.q); return r; }
    t = next;
  }
  r.t = FAR; return r;
}

// for freely bent things: the shader defines map(q) and calls march
float map(vec3 q);
float march(vec3 o, vec3 d, float t, float far, int n, float k) {
  for (int i = 0; i < n && t < far; i++) { float h = map(o + d * t); if (h < .0007 * t + .1) return t; t += h * k; }
  return FAR;
}
vec3 normal(vec3 q, float e) { vec2 u = vec2(e, 0); return normalize(vec3(map(q + u.xyy) - map(q - u.xyy), map(q + u.yxy) - map(q - u.yxy), map(q + u.yyx) - map(q - u.yyx))); }
