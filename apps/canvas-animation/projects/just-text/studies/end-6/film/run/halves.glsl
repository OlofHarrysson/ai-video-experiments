// The picture itself breaks: what is right of its middle has gone up by `up`; `gap` is what can be seen where it was.
uniform sampler2D src; uniform float up; uniform vec3 gap;
vec4 picture(vec2 p) {
  if (p.x < 0.) return pic(src, p);
  vec2 q = p + vec2(0., up);
  return abs(q.y) > .5 * D.y ? vec4(gap, 1.) : pic(src, q);
}
