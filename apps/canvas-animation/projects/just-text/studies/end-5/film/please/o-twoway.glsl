// One block that is `word` from the front and `other` from the side, in a corner whose two walls catch its two shadows.
uniform sampler2D other; uniform vec3 one, two, three, four, wall_, dusk; uniform float room, ground, run, slice; uniform float corner;
vec3 open(vec3 q) { if (slice > 0.) { float k = floor(q.y / 90.); q.xz += (vec2(hash1(k), hash1(k + 40.)) - .5) * slice; } return q; }
float map(vec3 q) { q = open(q); vec3 e = abs(q) - vec3(1290., 730., 1290.); float box = max(e.x, max(e.y, e.z)); if (box > 60.) return box; return max(sd(word, q.xy), sd(other, vec2(-q.z, q.y))); }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); float t = march(o, d, 0., 30000., 210, slice > 0. ? .6 : .97); vec3 c;
  if (t > 1e8) {
    float a = (room - o.z) / d.z, b = (room - o.x) / d.x, g = (ground - o.y) / d.y; if (a < 0.) a = FAR; if (b < 0.) b = FAR; if (g < 0.) g = FAR;
    if (corner < .5) { g = FAR; if (abs(d.x) > abs(d.z)) { a = FAR; if (d.x < 0.) b = 5000.; } else b = FAR; } float m = min(a, min(b, g)); vec3 q = o + d * m;
    if (m == g) { float s = march(q, normalize(vec3(-.25, -1., -.25)), 4., 5000., 80, .9); c = s > 1e8 ? three : two; }
    else {
      vec2 u = m == a ? q.xy : vec2(q.z, q.y); vec3 back = m == a ? vec3(0, 0, -1) : vec3(-1, 0, 0); float s = corner < .5 ? FAR : march(q, back, 4., 8000., 120, .9);
      vec3 base = m == a ? wall_ : dusk; 
      if (corner < .5) { float h = m == a ? sd(word, q.xy) : sd(other, vec2(-q.z, q.y)); c = fract(h / 120. - run * .25) < .5 ? wall_ : dusk; } else c = s > 1e8 ? base : four;
    }
    return vec4(c, 1);
  }
  vec3 q = o + d * t, n = normal(q, 3.), v = abs(n), l = normalize(vec3(-.6, -.8, -.7)); float s = march(q + n * 4., l, 4., 4000., 90, .9), lit = s > 1e8 && dot(n, l) > 0. ? 1. : 0.;
  c = v.z > .7 ? one : v.x > .7 ? two : mix(four, wall_, step(n.y, 0.)); 
  if (v.z <= .7 && v.x <= .7 && v.y < .8) c = v.z > v.x ? one : two;
  return vec4(c * mix(vec3(.45, .3, .5), vec3(1), max(lit, step(corner, .5) * .85)), 1);
}
