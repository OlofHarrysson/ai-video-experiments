// Gray and Scott's reaction, let loose from the outline of a word: r is the food, g the coral.
uniform sampler2D last, word; uniform float start, out_, in_, was, seed, feed, kill, size;
vec4 picture(vec2 p) {
  float d = sd(word, p / size) * size;
  if (start > .5) return vec4(1., 0., 0., 1.);
  vec2 n = 1. / vec2(textureSize(last, 0)), u = p / D + .5; vec2 c = texture(last, u).rg;
  vec2 L = .2 * (texture(last, u + vec2(n.x, 0)).rg + texture(last, u - vec2(n.x, 0)).rg + texture(last, u + vec2(0, n.y)).rg + texture(last, u - vec2(0, n.y)).rg)
         + .05 * (texture(last, u + n).rg + texture(last, u - n).rg + texture(last, u + vec2(n.x, -n.y)).rg + texture(last, u + vec2(-n.x, n.y)).rg) - c;
  float r = c.r * c.g * c.g;
  c += vec2(1.0 * L.x - r + feed * (1. - c.r), .5 * L.y + r - (feed + kill) * c.g);
  float far = d > 0. ? d - out_ : -d - in_;
  if (((far > 0. && far < 34.) || (seed > .5 && d > was && far < 34.)) && hash(floor(p / 26.) + 7.) < .55) c = vec2(.4, .35);
  if (far >= 34.) c = vec2(1., 0.);
  return vec4(clamp(c, 0., 1.), 0., 1.);
}
