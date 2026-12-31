// A full stop that divides: up to three circles (x, y, radius) which are drawn together by a neck as long as they are near each other.
uniform sampler2D src; uniform vec3 at[3]; uniform int n; uniform float neck; uniform vec3 one;
vec4 picture(vec2 p) {
  float d = 1e5; for (int i = 0; i < n; i++) d = smin(d, length(p - at[i].xy) - at[i].z, neck);
  return mix(pic(src, p), vec4(one, 1.), cover(d, px));
}
