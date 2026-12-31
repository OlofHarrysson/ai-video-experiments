// ONLY stands alone on an empty floor; one light goes round it and throws the word towards us, enormous and upside down.
uniform sampler2D word, word_ink; uniform float size, foot, sway, spread, long_, pool, run; uniform vec3 floor_, line_, wall_, one, two, shade, light_;
vec4 picture(vec2 p) {
  float w = px / size, dy = p.y - foot; vec3 c;
  float r = length(vec2(p.x, dy < 0. ? dy * 1.02 : dy * 1.9));
  if (dy < 0.) c = lay(wall_, line_, stripes((r - pool) / 60. - run, .30) * step(pool, r)); else c = floor_;
  c = lay(c, light_, soft(r - pool, px)); 
  if (dy >= 0.) { float t = dy / long_, z = 1. + spread * t; vec2 q = vec2((p.x - sway * dy) / z / size, 709. - t * 1417.); c = lay(c, shade, edge(sd(word, q)) * step(t, 1.04)); }
  vec2 q = vec2(p.x, dy) / size + vec2(0., 709.); vec4 k = inks(word_ink, q);
  if (q.y < 730.) { c = lay(c, shade, soft(sd(word, q) - 20., w)); c = lay(c, one, soft(k.r, w)); c = lay(c, two, soft(k.g, w)); }
  return vec4(c, 1.);
}
