// The word pushes the full stop up a hill, everything in silhouette; a thin line of sky stays between the feet and the ground.
// ball: where along the hill, height of its middle, radius, how far it has rolled. apart: how far the first letter still stands below the others.
uniform sampler2D word; uniform usampler2D word_cell; uniform float lean, at, zoom, squeeze, apart; uniform vec4 ball; uniform vec2 foot_; uniform vec3 sky, hill, face, red;
vec4 picture(vec2 p) {
  vec2 u = turn(-lean) * (p - foot_), b = u - ball.xy; vec3 c = sky;
  vec2 q = vec2(u.x - at, u.y + 15.) / zoom; q.x /= squeeze; q.y *= squeeze; q += vec2(0., 700.);
  vec2 i = q + vec2(apart, 0.);
  float d = min(letter(word_cell, q) == 0 ? 1e3 : sd(word, q), letter(word_cell, i) == 0 ? sd(word, i) : 1e3) * zoom;
  c = lay(c, hill, cover(-u.y, px)); c = lay(c, face, cover(d, px) * step(u.y, 0.));
  c = lay(c, sky, cover(length(b) - ball.z - 16., px) * cover(u.y, px)); c = lay(c, red, cover(length(b) - ball.z, px) * step(u.y, 2.));
  return vec4(c, 1.);
}
