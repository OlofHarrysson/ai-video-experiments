// DELETE eaten by its own cursor: every bar of the drawing is a row of text that is wiped from the right, one behind the other. eaten 0 to 1.
uniform sampler2D word, word_ink, under; uniform float eaten, wide, run; uniform vec3 ground, scan, one, two, cursor;
vec4 picture(vec2 p) {
  float f = px * 1.3, h = 66.5, r = floor((p.y + 712.) / h), order = r / 21.;
  float x = 1180. - 2700. * clamp(eaten * 2.1 - order * 1.1, 0., 1.); x = floor(x / 64.) * 64.;
  vec4 v = inks(word_ink, p); vec3 c = mix(ground, scan, step(.5, fract(p.y / 33.25 + run)));
  c = mix(c, mod(r + floor(run * 4.), 5.) < 1. ? two : one, cover(v.r, f));
  if (eaten <= 0.) return vec4(mix(c, cursor, cover(v.g, f)), 1.);
  c = mix(c, pic(under, p).rgb, step(x, p.x));
  return vec4(mix(c, cursor, step(x, p.x) * step(p.x, x + wide)), 1.);
}
