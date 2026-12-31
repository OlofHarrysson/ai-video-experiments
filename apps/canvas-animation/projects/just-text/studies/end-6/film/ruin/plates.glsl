// Three plates off register on paper, one ink each; where they meet they mix as print does. Every plate has its own place and turn.
uniform sampler2D a, b, c; uniform vec3 at[3]; uniform vec2 size; uniform float dots, use3; uniform vec3 paper, inkA, inkB, inkC;
float plate(sampler2D t, vec3 k, vec2 p) { return cover(sd(t, turn(k.z) * (p - k.xy) / size) * min(size.x, size.y), px * 1.5); }
vec4 picture(vec2 p) {
  vec3 o = paper; mat2 m = turn(.42); vec2 u = m * p / 44., v = (floor(u) + .5) * 44.;
  float d = sd(a, turn(at[0].z) * (transpose(m) * v - at[0].xy) / size) * min(size.x, size.y);
  o *= mix(vec3(1.), inkA, dots * cover(length(u * 44. - v) - 30. * smoothstep(620., 0., d), px));
  o *= mix(vec3(1.), inkA, plate(a, at[0], p)); o *= mix(vec3(1.), inkB, plate(b, at[1], p));
  if (use3 > .5) o *= mix(vec3(1.), inkC, plate(c, at[2], p));
  return vec4(o, 1.);
}
