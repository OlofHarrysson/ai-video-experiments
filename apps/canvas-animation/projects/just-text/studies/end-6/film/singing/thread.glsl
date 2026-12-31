// One line that is a word: seg holds its pieces (x, y, x, y).
uniform vec4 seg[160]; uniform int count; uniform float wide; uniform vec3 ground, ink;
vec4 picture(vec2 p) {
  float d = 1e5; for (int i = 0; i < count; i++) { vec2 a = seg[i].xy, b = seg[i].zw - a, v = p - a; d = min(d, length(v - b * clamp(dot(v, b) / max(dot(b, b), 1e-3), 0., 1.))); }
  return vec4(mix(ground, ink, cover(d - wide, px)), 1.);
}
