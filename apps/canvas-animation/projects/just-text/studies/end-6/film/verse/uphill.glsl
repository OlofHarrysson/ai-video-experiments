// The word pushes the full stop up a hill, everything in silhouette. ball: where along the hill, height of its middle, radius, how far it has rolled.
uniform sampler2D word; uniform float lean, at, zoom, squeeze; uniform vec4 ball; uniform vec2 foot_; uniform vec3 sky, hill, face, red;
vec4 picture(vec2 p) {
  vec2 u = turn(-lean) * (p - foot_), b = u - ball.xy; vec3 c = sky;
  vec2 q = vec2(u.x - at, u.y) / zoom; q.x /= squeeze; q.y *= squeeze; q += vec2(0., 700.);
  float d = sd(word, q) * zoom;
  c = lay(c, face, cover(d, px)); c = lay(c, hill, cover(-u.y, px));
  c = lay(c, sky, cover(length(b) - ball.z - 16., px) * cover(u.y, px)); c = lay(c, red, cover(length(b) - ball.z, px) * step(u.y, 2.));
  return vec4(c, 1.);
}
