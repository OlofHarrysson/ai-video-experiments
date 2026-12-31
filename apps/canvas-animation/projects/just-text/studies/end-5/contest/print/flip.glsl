// The squares of the flag open on the next picture, first the black ones, then the white ones, from one corner to the other. go 0 to 1.
uniform sampler2D src, next; uniform float go, cell; uniform vec2 from; uniform vec3 rim;
vec4 picture(vec2 p) {
  vec2 g = floor(p / cell), m = (g + .5) * cell, v = abs(p - m); float far = length(m - from) / 2900.;
  float t = clamp((go * 2.1 - far - .35 * mod(g.x + g.y, 2.)) / .55, 0., 1.), e = max(v.x, v.y) - t * cell * .5;
  if (t <= 0.) return vec4(pic(src, p).rgb, 1.); if (t >= 1.) return vec4(pic(next, p).rgb, 1.);
  return vec4(mix(mix(pic(src, p).rgb, rim, cover(e - 9., px * 1.4)), pic(next, p).rgb, cover(e, px * 1.4)), 1.);
}
