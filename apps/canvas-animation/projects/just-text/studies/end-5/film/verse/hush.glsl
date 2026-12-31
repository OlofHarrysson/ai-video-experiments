// The word is one plain stroke, and the noise stands on it: a tick on both sides for every bit of sound along the line. Louder is longer.
uniform vec4 seg[112]; uniform float along[112]; uniform float count, loud, core, gap, seed; uniform vec3 stop, paper, tick, tick2, line_;
vec4 picture(vec2 p) {
  float best = 1e9, s = 0., side = 0., seat = 0.;
  for (int i = 0; i < int(count); i++) {
    vec2 a = seg[i].xy, b = seg[i].zw, v = b - a; float L = length(v); v /= L; float t = dot(p - a, v), c = clamp(t, 0., L); vec2 r = p - a - v * c; float d = dot(r, r);
    if (d < best - .01) { best = d; float n = dot(p - a, vec2(-v.y, v.x)), e = t - c; side = sign(n); s = along[i] + c + sign(e) * atan(abs(e), abs(n)) * 95.; }
  }
  float d = sqrt(best), i = floor(s / gap), x = abs(fract(s / gap) - .5) * gap;
  float h = hash(vec2(i, side * 3. + 7.)), g = hash(vec2(i * 1.7 + 3., side + seed)), swell = .5 + .5 * sin(i * .21 + side);
  float high = core + loud * (.25 + .75 * swell) * (.35 + .5 * h + .35 * g);
  float w = gap * .30, a = cover(max(x - w, d - high), max(px, 1.)) * step(1., loud);
  vec3 c = lay(paper, h > .86 ? tick2 : tick, a);
  c = lay(c, paper, cover(d - core * 1.75, px)); c = lay(c, line_, cover(d - core, px));
  float o = length(p - stop.xy) - stop.z; c = lay(c, paper, cover(o - 24., px)); c = lay(c, line_, cover(o, px));
  return vec4(c, 1.);
}
