// A round hole in one picture through which another is seen, swollen as in the peephole of a door.
uniform sampler2D src, inner; uniform vec2 at, to; uniform float radius, zoom, barrel, rim, inner_on; uniform vec3 rim1, rim2;
vec4 picture(vec2 p) {
  vec2 v = p - at; float r = length(v); vec3 c = pic(src, p).rgb;
  c = lay(c, rim1, soft(r - radius - rim * 2.2, px)); c = lay(c, rim2, soft(r - radius - rim, px));
  vec2 m = v / zoom; float k = r / max(radius, 1.); m *= mix(1., .62 + .38 * k * k, barrel);
  c = lay(c, inner_on > 0. ? pic(inner, to + m).rgb : vec3(0.), soft(r - radius, px));
  return vec4(c, 1.);
}
