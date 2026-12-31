// The last character: torn in two along a row of fangs it is a mouth, and the mouth is over us. open_ 0 shut.
uniform sampler2D word, deep; uniform float open_, zoom, teeth, run, crack; uniform vec3 night, bone, red;
vec4 picture(vec2 p) {
  float bend = 1. - .62 * pow(min(abs(p.x) / 1500., 1.), 2.), lift = open_ * bend, f = px * 1.5; vec2 up = vec2(p.x, p.y + lift), dn = vec2(p.x, p.y - lift);
  float a = teeth * min(1., open_ / 160. + crack), z = tri(p.x / 330. + .25) * a * (.75 + .5 * hash1(floor((p.x / 330. + .25) * 2. + .5)));
  float top = up.y - z - 40., low = z + 40. - dn.y;      // below 0 inside a jaw
  vec3 c; float jaw = open_ + crack < .01 ? -1e3 : min(top, low);
  if (jaw < f) { vec2 q = (top < low ? up : dn) / zoom; c = mix(night, bone, cover(sd(word, q), f / zoom));
    float base = top < low ? -a - 40. - up.y : dn.y - a - 40.;      // below 0 in the row of fangs
    c = mix(c, bone, cover(base, f) * step(100., open_)); c = mix(c, night, cover(abs(base) - 12., f) * step(100., open_)); }
  // the throat: the same character again and again, further and further down
  vec3 t = night; vec2 o = vec2(0., 20.);
  for (int i = 0; i < 5; i++) { float s = pow(.52, float(i) - run) * .95; vec2 q = turn(float(i) * .12) * (p - o) / s; float d = sd(deep, q); t = i % 2 == 0 ? mix(t, red, cover(d, f / s)) : mix(t, night, cover(d - 30., f / s)); }
  c = mix(t, c, cover(jaw, f));
  float edge = abs(top) - 1e4 * step(100., open_) * 0. - (open_ > 1. ? 13. : 9. * crack); if (open_ > 1.) edge = abs(jaw) - 13.; c = mix(c, open_ > 1. ? red : night, cover(edge, f) * step(.01, open_ + crack) * step(.01, crack));
  return vec4(c, 1.);
}
