// SOMEONE stands in the sea before the red sun and goes under; the reflection stays, and then it swims away on its own.
uniform sampler2D word; uniform float n, under, off, sun, rough, base; uniform vec3 sky, sea, sea2, sun_, glow, face, twin, dark;
vec4 picture(vec2 p) {
  float H = -60.; bool wet = p.y > H; float deep = p.y - H, wave = log(1. + max(deep, 0.) / 60.) * 13. - n * .7; vec2 q = p;
  if (wet) { q.y = H - deep * .92; q.x += sin(wave + .6 * sin(p.x / 300.)) * rough * (.15 + deep / 620.); q.y += rough * .16 * cos(wave); }
  vec3 c = wet ? lay(sea, sea2, stripes(log(1. + deep / 90.) * 3.1 - n * .10 + .10 * sin(p.x / 260. + n * .3), .5)) : sky;
  float r = length(q - vec2(0., H - sun)); c = lay(c, wet ? glow : sun_, edge(r - 390.));
  vec2 u = q; if (wet) u.x -= off - 26. * sin(u.y / 240. + n * .3); else u.y -= under; u.y += base * .88 - H; u /= .88;
  float d = sd(word, u) * .88; c = lay(c, dark, edge(d - 22.)); c = lay(c, wet ? twin : face, edge(d));
  return vec4(lay(c, face, edge(abs(p.y - H) - 5.)), 1.);
}
