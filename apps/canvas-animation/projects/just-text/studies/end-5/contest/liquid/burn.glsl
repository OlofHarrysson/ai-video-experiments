// The heat as four flat inks, and the word that makes it. Later the picture itself burns through.
uniform sampler2D word, heat, next_; uniform float g, bass, gone; uniform int act; uniform float cold; uniform vec2 size;
vec3 flames(float h, vec3 night) { bool b = cold > .5; vec3 c = night; c = lay(c, b ? ULTRA : RED, edge(.10 - h)); c = lay(c, b ? hex(0xFF1E8C) : ORANGE, edge(.36 - h)); c = lay(c, b ? hex(0xFF1E8C) : YELLOW, edge(.62 - h)); return c; }
vec4 picture(vec2 p) {
  float h = cubic(heat, p).r; vec3 c;
  vec2 q = p / size; float up = smoothstep(500., -700., p.y);
  q.x += up * (26. * sin(p.y / 120. + g * 1.9 + p.x / 400.) + 12. * sin(p.y / 47. + g * 3.1));
  if (act == 1) { float run = .25 + 1.3 * noise(vec2(q.x / 90., 7.)), y0 = 60.; q.y = q.y < y0 ? q.y : y0 + (q.y - y0) / (1. + run * max(0., g - 1.) * .22); }
  float d = sd(word, q);
  if (act == 0) {
    c = flames(h, hex(0x3A0046));
    float lines = stripes(h * 9. + g * .2, .22); c = lay(c, hex(0x3A0046), lines * step(.1, h) * step(h, .9));
    c = lay(c, hex(0x1C0022), edge(d - 24.)); c = lay(c, g < 1.5 || cold > .5 ? CREAM : YELLOW, edge(d));
    float in_ = -d + 60. * noise(vec2(p.x / 90., p.y / 130. + g * .7));
    if (g > 1.5) { bool b = cold > .5; c = lay(c, b ? hex(0xFFB3E2) : ORANGE, edge(d + 12.) * edge(46. - in_)); c = lay(c, b ? ULTRA : RED, edge(d + 12.) * edge(72. - in_)); c = lay(c, hex(0x3A0046), edge(d + 12.) * edge(98. - in_)); }
  } else {
    c = flames(h, hex(0x3A0046));
    c = lay(c, hex(0x1C0022), edge(d - 24.)); c = lay(c, CREAM, edge(d));
    float melt = p.y + 160. * (noise(vec2(p.x / 110., g * .3)) - .5) - 330. + g * 120.;
    c = lay(c, hex(0xFF1E8C), edge(d + 13.) * edge(-melt)); c = lay(c, hex(0x1C0022), edge(d + 13.) * stripes(-d / 34. + g * .3, .36) * edge(-melt));
    c = lay(c, YELLOW, edge(d + 13.) * edge(abs(melt) - 9.));
  }
  if (gone > 0.) {
    float n = noise(p / 230. + 5.) * 420. + noise(p / 95. + 2.) * 150. + noise(p / 42.) * 34.; float away = min(min(length(p - vec2(505., -480.)), length(p - vec2(-700., 330.)) + 60.), length(p - vec2(620., 460.)) + 160.);
    float k = away + n - gone;
    c = lay(c, hex(0x1C0022), edge(k - 120.)); c = lay(c, RED, edge(k - 88.)); c = lay(c, ORANGE, edge(k - 58.)); c = lay(c, CREAM, edge(k - 26.));
    float b = sd(next_, p); vec3 u = lay(BLACK, CYAN, edge(b)); c = lay(c, u, edge(k));
  }
  return vec4(c, 1.);
}
