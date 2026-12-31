// The word pushes a great red O up a hill of stripes. ball: where along the hill, height of its middle, radius, how far it has rolled.
uniform sampler2D word; uniform float lean, at, zoom, squeeze, run; uniform vec4 ball; uniform vec2 foot_; uniform vec3 night, ray, hill1, hill2, face, red;
vec4 picture(vec2 p) {
  vec2 u = turn(-lean) * (p - foot_); vec2 b = u - ball.xy; float r = length(b), a = atan(b.y, b.x) - ball.w;
  float t = log(max(r / ball.z, .01)) * 5.5 - run; vec3 c = mix(night, ray, stripe(t, .42, foot(t)));
  c = lay(c, night, cover(r - ball.z - 26., px));
  float y = max(u.y, 0.), h = sqrt(y / 11.) + .0001; c = lay(c, mix(hill2, hill1, stripe(h - run * 0., .5, foot(h))), cover(-u.y, px));
  vec2 q = vec2(u.x - at, u.y) / zoom; q.x /= squeeze; q.y *= squeeze; q += vec2(0., 700.);
  float d = sd(word, q) * zoom;
  c = lay(c, night, cover(d - 22., px)); c = lay(c, face, cover(d, px));
  float ring = max(r - ball.z, ball.z * .53 - r);
  vec3 o = lay(red, night, stripe(a / TAU * 9. + .8 * log(max(r / ball.z, .1)), .16, 9. * px / (TAU * max(r, 1.))));
  c = lay(c, night, cover(r - ball.z - 14., px)); c = lay(c, o, cover(ring, px));
  return vec4(c, 1.);
}
