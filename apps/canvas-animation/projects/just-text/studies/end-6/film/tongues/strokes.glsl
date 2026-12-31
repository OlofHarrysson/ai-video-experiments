// The first `n` strokes of a character in black on white; order: see strokes.py. at: the paper jumps under the brush.
uniform sampler2D src, order; uniform float n; uniform vec2 at; uniform vec3 ink, ground;
vec4 picture(vec2 p) {
  vec2 q = p - at; vec4 c = pic(src, q); float red = clamp((c.r - c.g) * 4. - .5, 0., 1.), k = clamp((.5 - c.g) * 1.8 + .5, 0., 1.) * (1. - red);
  float number = floor(pow(pic(order, q).r, 1. / 2.2) * 255. / 20. + .5);
  return vec4(mix(ground, ink, number < n - .5 ? k : 0.), 1.);
}
