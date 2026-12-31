// Barriers slam down over everything. beams: how many have fallen.
uniform sampler2D src; uniform int beams; uniform float shake;
vec4 picture(vec2 p) {
  float f = px * 1.3; vec3 c = pic(src, p).rgb;
  for (int i = 0; i < beams; i++) {
    float a = i == 0 ? -.10 : i == 1 ? .13 : i == 2 ? -.22 : i == 3 ? .04 : .3, y = i == 0 ? 250. : i == 1 ? -330. : i == 2 ? -20. : i == 3 ? 560. : -560.;
    vec2 u = turn(-a) * (p - vec2(0, y - (i == beams - 1 ? shake : 0.))); float d = abs(u.y) - 76.;
    c = mix(c, K, cover(abs(u.y - 26.) - 100., f)); c = mix(c, stripe((u.x + u.y * (i % 2 == 0 ? 1. : -1.)) / 230. + float(i) * .3, px * 2. / 230.) > .5 ? R : W, cover(d, f));
  }
  return vec4(c, 1.);
}
