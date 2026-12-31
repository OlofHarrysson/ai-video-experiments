// A straight cord over a picture. a, b: its ends; thick: how thick it is.
uniform sampler2D src; uniform vec2 a, b; uniform float thick; uniform vec3 one;
vec4 picture(vec2 p) {
  vec2 d = b - a, q = p - a; float t = clamp(dot(q, d) / dot(d, d), 0., 1.);
  return mix(pic(src, p), vec4(one, 1.), cover(length(q - d * t) - .5 * thick, px));
}
