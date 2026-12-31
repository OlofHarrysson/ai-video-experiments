// The full stop. at: x, y, radius, and how long it is along `lean` (1 is round, 1.3 stretched by speed, .7 flattened by a blow; its area stays the same).
uniform sampler2D src; uniform vec4 at[8]; uniform float lean[8]; uniform int n; uniform vec3 one, rim; uniform float wide;
vec4 picture(vec2 p) {
  vec4 c = pic(src, p);
  for (int i = 0; i < n; i++) {
    vec4 b = at[i]; if (b.z <= 0.) continue;
    vec2 q = turn(lean[i]) * (p - b.xy); q /= vec2(b.w, 1. / b.w);
    float d = (length(q) - b.z) * min(b.w, 1. / b.w);
    if (wide > 0.) c = mix(c, vec4(rim, 1.), cover(d - wide, px));
    c = mix(c, vec4(one, 1.), cover(d, px));
  }
  return c;
}
