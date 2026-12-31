// POWER as five towers on a wet street, again and again behind one another; the windows are small letters of the word and go out floor by floor.
uniform sampler2D pane; uniform vec3 one, two, three, four, sky; uniform float floor_, thick, dark, run, storeys, embers; uniform int rows;
vec3 heaven(vec3 d) {
  float up = clamp(-d.y * 1.6, 0., 1.); vec3 c = mix(sky, four, smoothstep(.0, .75, up));
  for (int i = 0; i < 5; i++) { float a = atan(d.x, -d.y + .12), s = (float(i) - 2.) * .42 + .25 * sin(run * .7 + float(i) * 2.1); float w = .055; if (abs(a - s) < w && d.y < .1) c = mix(c, two, .8); }
  return c; }
vec3 facade(vec3 q, vec3 n, float seed, vec2 room) {
  vec2 u = n.z != 0. ? q.xy : abs(n.x) > abs(n.y) ? vec2(q.z, q.y) : vec2(q.x, q.z); vec2 T = vec2(5., 1.15) * storeys; u.x += seed * 77.; 
  vec2 i = floor(u / T), v = u - (i + .5) * T; float col = floor((v.x / T.x + .5) * 5.); v = v * vec2(2560. / T.x, 1440. / T.y) * vec2(.96, 1.12);
  float h = sd(pane, v) / (2560. / T.x); float rnd = hash(vec2(i.x * 5. + col, i.y) + seed * 13.);
  float level = (floor_ - q.y) / 1400.;       // 0 street, 1 roof
  bool out_ = level + (rnd - .5) * .35 > 1.2 - dark * 1.5 || rnd < .12 || hash(vec2(i.y, i.x + col) + floor(run * .5)) < .10;
  vec3 wall = n.z != 0. ? four : abs(n.x) > abs(n.y) ? four * .35 : one * .35;
  if (h > 0.) return n.z != 0. && room.x > -10. ? (dark > .9 ? one : two) : wall;
  return out_ ? mix(wall, two, .10) : n.z != 0. ? (rnd > .8 ? vec3(1.3) : one * 1.2) : two * .9; }
float hit(vec3 o, vec3 d, out vec3 n, out float seed) {
  float best = FAR; seed = 0.; n = vec3(0);
  for (int i = 0; i < rows; i++) { vec3 m; float z = float(i) * thick * 3.4, x = (float(i % 2) * 2. - 0.) * 330. * (i > 0 ? 1. : 0.); float t = prism(word, o - vec3(x, 0, 0), d, z, z + thick, 70, m); if (t < best) { best = t; n = m; seed = float(i) + x * .0001; } }
  return best; }
vec4 picture(vec2 p) {
  vec3 o, d, n; ray(p, o, d); float seed, t = hit(o, d, n, seed), g = (floor_ - o.y) / d.y; float wet = 1.; vec3 c;
  if (g > 0. && g < t) { vec3 q = o + d * g; vec2 r = vec2(noise(q.xz * vec2(.004, .02)), noise(q.xz * vec2(.012, .03) + 9.)) - .5; d = normalize(vec3(d.x + r.x * .10, -d.y + r.y * .05, d.z)); o = q - vec3(0, 1, 0); t = hit(o, d, n, seed); wet = .55; }
  if (t < 1e8) { vec3 q = o + d * t; float x = seed; vec2 w = q.xy; c = facade(q, n, floor(seed + .5), vec2(sd(word, q.xy - vec2(mod(floor(seed + .5), 2.) * 660. * step(.5, seed), 0)))); c = mix(c, sky, smoothstep(3000., 9000., t) * .7); }
  else c = heaven(d);
  return vec4(c * wet, 1);
}
