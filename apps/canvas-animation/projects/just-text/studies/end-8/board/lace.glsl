// Engraved lace round a word: its rings flow along their ovals, each band against the next. The ovals lie round a line of half length `long_`.
uniform sampler2D a; uniform vec2 centre; uniform float long_, flow, first;   // flow: how far along (radians), first: bands begin at this distance
vec4 picture(vec2 p) {
  vec2 v = p - centre; float lo = 0., hi = 2400.;
  for (int i = 0; i < 20; i++) { float m = .5 * (lo + hi); vec2 e = v / vec2(long_ + m, m); if (dot(e, e) > 1.) lo = m; else hi = m; }
  float d = .5 * (lo + hi), t = atan(v.y / d, v.x / (long_ + d)), band = log2(max(d, first) / first) * 1.9;
  t += flow * sin(band * 3.14159) * smoothstep(0., .25, band);
  return vec4(picm(a, centre + vec2((long_ + d) * cos(t), d * sin(t))).rgb, 1.); }
