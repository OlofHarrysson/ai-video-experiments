// A chequered track that runs to a horizon near the top of the frame, the word painted on it as long as road markings are, one after the other.
uniform sampler2D word; uniform float run, roll, cell, high, wide, first, rise; uniform vec3 a, b, face, face2, rim, sky, sky2;
vec4 picture(vec2 p) {
  p = turn(roll) * (p - vec2(0., 60.)) + vec2(0., 60.); float f = px * 1.4, y = p.y - rise;
  float rays = atan(y, p.x) / TAU * 44. + run * 2., rw = min(.5, px * 7. / max(length(vec2(p.x, y)), 1.));
  vec3 c = mix(sky2, sky, clamp(min(fract(rays), .5 - fract(rays)) / rw + .5, 0., 1.));
  if (y > 2.) {
    float z = 1240. / y, fz = z * z / 1240. * f, fx = z * f; vec2 g = vec2(p.x * z, z + run), w = vec2(fx / cell, fz / (cell / 700.));
    vec2 u = vec2(g.x / cell, g.y / (cell / 700.)), e = clamp((abs(fract(u * .5) - .5) * 2. - .5) / w + .5, 0., 1.);
    float m = max(w.x, w.y) > .8 ? 0. : e.x * e.y + (1. - e.x) * (1. - e.y); c = mix(a, b, m);
    float row = floor((g.y - first) / high), v = fract((g.y - first) / high);
    if (z > 30.) row = -1.; vec2 q = vec2(g.x * 2560. / wide, (.5 - v) * 1440. * 1.12); float d = z > 30. ? 1e4 : sd(word, q), k = min(wide / 2560. / z, high * 1240. / (z * z) / 1610.);
    c = mix(c, rim, cover((d - 24.) * k, f)); c = mix(c, mod(row, 2.) < 1. ? face : face2, cover(d * k, f));
    c = mix(c, rim, cover(y - 14., f));
  }
  return vec4(c, 1.);
}
