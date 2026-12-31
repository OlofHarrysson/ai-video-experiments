// A round place in which another picture is seen, swollen like behind glass.
uniform sampler2D src, inside; uniform vec2 at, from; uniform float radius, zoom;
vec4 picture(vec2 p) {
  vec2 q = p - at; float r = length(q) / radius;
  vec4 a = pic(src, p), b = pic(inside, from + q / zoom * (.75 + .5 * r * r));
  return mix(a, b, cover((r - 1.) * radius, px));
}
