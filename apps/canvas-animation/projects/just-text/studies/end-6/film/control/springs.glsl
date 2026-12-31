// CONTROL on seven springs. lift: how high each letter has been thrown; its spring follows until `off`, then swings on alone.
uniform sampler2D src, mask1, mask2; uniform vec3 k_, w_, s_, t_; uniform float lift[7], spring[7], hop;
const float X[8] = float[8](-1290., -941., -566., -208., 190., 570., 917., 1290.);
float one(int i, vec2 p) { return i < 4 ? pic(mask1, p)[i] : pic(mask2, p)[i - 4]; }
vec4 picture(vec2 p) {
  vec3 o = k_; int n = 0; for (int i = 0; i < 7; i++) if (p.x > X[i]) n = i;
  float h = spring[n]; vec2 q = vec2(p.x, 720. - (720. - p.y) / max(1. + h / 520., .12));
  if (q.y > 130.) o = mix(o, s_, clamp(rgb5(pic(src, q)).b, 0., 1.));
  vec2 g = p + vec2(0., hop); vec3 c = rgb5(pic(src, g)); if (abs(g.y) < 719.) o = mix(o, t_, clamp(c.r + c.g, 0., 1.));
  for (int i = 0; i < 7; i++) { vec2 u = p + vec2(0., lift[i]); if (abs(u.y) < 719.) o = mix(o, w_, clamp(one(i, u), 0., 1.)); }
  return vec4(o, 1.);
}
