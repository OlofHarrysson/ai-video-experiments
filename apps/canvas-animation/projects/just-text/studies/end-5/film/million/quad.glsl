// STOP, said again: every tile that hears it falls apart into four, each saying it.
uniform sampler2D word, second; uniform vec4 word_box, second_box;
uniform float depth, seed, punch, slip; uniform vec3 paper[6], ink[6];
vec4 picture(vec2 p) {
  vec2 u = p / D + .5, cell = vec2(0.); float level = 0.;
  u.x += slip * (mod(floor(u.y * 4.), 2.) * 2. - 1.); u.x = fract(u.x);
  for (int i = 0; i < 6; i++) {
    float left = depth - level;
    if (left <= 0. || (left < 1. && hash(cell * 1.7 + seed + level * 9.1) > left)) break;
    level += 1.; cell = floor(u * exp2(level));
  }
  vec2 v = u * exp2(level) - cell;
  vec2 home = floor(u * exp2(min(level, 2.))); float h = hash(home + min(level, 2.) * 13.7 + 5.);  // a tile's children keep its inks
  int k = level < .5 ? 0 : int(mod(floor(h * 60.) , 6.));
  bool other = hash(cell + level * 3.3) > .62 && level > .5;
  float s = exp2(level);
  float d = other ? laid(second, second_box, clamp((v - .5) * 1.03 + .5, 0., 1.)) : laid(word, word_box, clamp((v - .5) * 1.03 + .5, 0., 1.));
  d = (d + (other ? 0. : 11.) - punch * 16.) / s;
  float w = px * 1.2;
  return vec4(mix(paper[k], ink[k], cover(d, w)), 1.);
}
