// Only the edges of the letters, as thin glowing lines: a white one on the edge and coloured ones that run beside it.
uniform sampler2D field; uniform vec2 at, pivot, zoom; uniform float rot;
uniform vec3 ground, core, tint[3]; uniform float gap, wide, count, run, glow;
vec4 picture(vec2 p) {
  vec2 q = unmove(p, at, pivot, zoom, rot); float z = min(zoom.x, zoom.y), d = dist(field, q); vec3 c = ground;
  for (float i = count; i >= 1.; i--) { float e = abs(abs(d) - (i - 1. + fract(run)) * gap - gap * .5) * z; vec3 t = tint[int(mod(i + floor(run), 3.))];
    float f = 1. - (i - 1. + fract(run)) / count; c += t * (cover(e - wide * .4 * z, px * 1.6) * (.35 + .65 * f) + glow * .25 * f * exp(-e / 14.)); }
  float e = abs(d) * z; c = mix(c, core, cover(e - wide * .8 * z, px * 1.6)); c += core * glow * .35 * exp(-e / 22.);
  return vec4(c, 1.); }
