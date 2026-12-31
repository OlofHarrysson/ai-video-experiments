// DELETE is made of what it deletes: the rows of the old picture go out block by block around the letters. spread: how far; eaten 0 to 1: then its own bars go, from the right.
uniform sampler2D word, word_ink, old, under; uniform float spread, eaten; uniform vec3 ground, one, two, cursor;
vec4 picture(vec2 p) {
  float f = px * 1.3, h = 66.5, r = floor((p.y + 712.) / h), mid = (r + .5) * h - 712., cell = 64., x = (floor(p.x / cell) + .5) * cell;
  float reach = spread * (.25 + 1.75 * hash1(r + 3.)), d = min(sd(word, p) - 26., sd(word, vec2(x, mid)) - reach);
  vec4 v = inks(word_ink, p); vec3 c = mix(pic(old, p).rgb, cursor, cover(d - 12. * step(40., spread), f)); c = mix(c, ground, cover(d, f));
  c = mix(c, hash1(r + 9.) < .25 ? two : one, cover(v.r, f)); c = mix(c, cursor, cover(v.g, f));
  if (eaten > 0.) { float e = floor((1400. - 2900. * clamp(eaten * 1.6 - .6 * r / 21., 0., 1.)) / cell) * cell; c = mix(c, pic(under, p).rgb, step(e, p.x)); c = mix(c, cursor, step(e, p.x) * step(p.x, e + 128.)); }
  return vec4(c, 1.);
}
