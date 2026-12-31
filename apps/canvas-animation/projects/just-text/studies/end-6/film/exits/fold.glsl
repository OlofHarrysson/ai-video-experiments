// A printed sheet that is turned over by its corner: the crease lies halfway between where the corner was and where it is now.
uniform sampler2D word; uniform vec2 corner, to; uniform float size; uniform vec3 paper, face, back, ghost, under, dark;
vec3 print_(vec2 p, vec3 a, vec3 b) { return lay(a, b, cover(sd(word, p / size) * size, px)); }
float sheet(vec2 r) { vec2 e = abs(r) - vec2(1280., 720.); return max(e.x, e.y); }
vec4 picture(vec2 p) {
  vec2 d = corner - to, n = d / max(length(d), 1.), m = .5 * (corner + to); float s = dot(p - m, n); vec2 r = p - 2. * s * n;
  vec3 c = print_(p, paper, face);
  vec2 z = p + n * 46. + vec2(0., -30.); float sz = dot(z - m, n); vec2 rz = z - 2. * sz * n;       // the hard shadow of the flap
  c = lay(c, dark, cover(sheet(rz), px) * cover(sz, px));
  c = lay(c, print_(r, back, ghost), cover(sheet(r), px));
  return vec4(lay(c, under, cover(-s, px)), 1.);
}
