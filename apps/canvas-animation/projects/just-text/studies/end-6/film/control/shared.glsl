// Shared by the shaders of this section. Space: x right, y down, z away from us; a word stands in the plane z = 0.
const float FAR = 1e9;
void view(vec2 p, vec3 cam, vec3 aim, float lens, float roll, out vec3 o, out vec3 d) {
  p = turn(-roll) * p; o = cam;
  vec3 f = normalize(aim - cam), r = normalize(cross(vec3(0, 1, 0), f)), n = cross(f, r);
  d = normalize(r * p.x + n * p.y + f * lens);
  if (abs(d.z) < 1e-5) d.z = 1e-5; if (abs(d.y) < 1e-6) d.y = 1e-6; if (abs(d.x) < 1e-6) d.x = 1e-6;
}
float grid(vec2 p, float gap, float w, float f) { vec2 a = abs(fract(p / gap + .5) - .5) * gap; return cover(min(a.x, a.y) - w, f); }
float seg(vec2 p, vec2 a, vec2 b) { vec2 v = b - a, u = p - a; return length(u - v * clamp(dot(u, v) / dot(v, v), 0., 1.)); }
// a voice that dies does not turn grey: white goes through ice and blue to black, red only gets darker
vec3 fade(vec3 c, float v) { return c.r > 3. * c.b ? c * v : c * pow(vec3(max(v, 0.)), vec3(2.6, 1.15, .72)); }
float edge(float d) { return clamp(.5 - d / max(fwidth(d), 1e-5), 0., 1.); }
// how much of each plate of a five-plate drawing is at a place: black and white, then red, green, blue
vec2 kw(vec4 c) { float w = min(c.r, min(c.g, c.b)); return vec2(max(0., 1. - w - (c.r - w) - (c.g - w) - (c.b - w)), w); }
vec3 rgb5(vec4 c) { return c.rgb - min(c.r, min(c.g, c.b)); }
