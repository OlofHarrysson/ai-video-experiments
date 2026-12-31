// The dark inside a mouth: between the corner, two places on the lips and one in the middle.
uniform sampler2D src; uniform vec2 corner, high, mid, low; uniform vec3 one;
float tri(vec2 p, vec2 a, vec2 b, vec2 c) {
  vec2 e = b - a, f = c - b, g = a - c; float s = sign(e.x * g.y - e.y * g.x);
  return -min(min(s * (e.y * (p.x - a.x) - e.x * (p.y - a.y)) / length(e), s * (f.y * (p.x - b.x) - f.x * (p.y - b.y)) / length(f)), s * (g.y * (p.x - c.x) - g.x * (p.y - c.y)) / length(g));
}
vec4 picture(vec2 p) { return mix(pic(src, p), vec4(one, 1.), max(cover(tri(p, corner, high, mid), px), cover(tri(p, corner, mid, low), px))); }
