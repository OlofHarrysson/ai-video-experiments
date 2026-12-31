// ME. One word that finds only itself: 0 whole, 1 combed, 2 wound between two eyes, 3 alone, 4 Escher's plane, 5 that plane as an endless road, 6 the road as rings, 7 all of it inside ME.
uniform sampler2D one_, hair, tile; uniform sampler2D hair_ink; uniform float g, n, swell, go, big; uniform int act; uniform vec2 at, shift; uniform float arms, spin, bar;
vec2 mul(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }
vec2 div(vec2 a, vec2 b) { return vec2(a.x * b.x + a.y * b.y, a.y * b.x - a.x * b.y) / max(dot(b, b), 1e-12); }
vec2 cj(vec2 a) { return vec2(a.x, -a.y); }
vec2 clog(vec2 z) { return vec2(log(max(length(z), 1e-9)), atan(z.y, z.x)); }
vec2 cexp(vec2 z) { return exp(z.x) * vec2(cos(z.y), sin(z.y)); }
// two colours of ink on two of ground, by a number of the tile; w is the size of a design pixel of the tile on screen
vec3 inked(float d, float w, float id, float bar) {
  int i = int(mod(id, 4.)); vec3 ink, un;
  if (bar < .5) { ink = i == 0 ? CREAM : i == 1 ? NIGHT : i == 2 ? CYAN : ORANGE; un = i == 0 ? RED : i == 1 ? CYAN : i == 2 ? NIGHT : CREAM; }
  else { ink = i == 0 ? YELLOW : i == 1 ? NIGHT : i == 2 ? CREAM : PINK; un = i == 0 ? PINK : i == 1 ? YELLOW : i == 2 ? ULTRA : NIGHT; }
  vec3 c = lay(un, ink, hard(d, w)); return mix(c, mix(un, ink, .7), smoothstep(.02, .004, w / px)); }
float four(float x) { float P = 4. * 2. * .7646 * 2. / PI; return mod(x + P * .5, P) - P * .5; }   // the road repeats after four words; near 0 numbers stay exact
// a wall of ME: u in tiles
vec3 wall(vec2 u, float k) { vec2 m = floor(u); vec2 q = (u - m - .5) * vec2(2470., 1400.); if (mod(m.y, 2.) > .5) q = q; float id = mod(m.x, 2.) + 2. * mod(m.y, 2.); return inked(sd(tile, q), k / 2470., id, bar); }
// Escher's plane: squares, 2*half_ of them round a corner; z in the unit disc, k its size on screen
vec3 plane(vec2 z, float k) {
  float l = length(z); if (l > 1.) { z /= l * l; k *= 1. / (l * l) ; k = k * l * l * dot(z, z) / max(dot(z, z), 1e-9); }
  // square {4,8}: centre c and radius R of the circle that holds an edge
  float A = PI / 4., B = PI / 8.; float ch = cos(B) / sin(A); float half_ = acosh(ch); float e = tanh(half_ * .5); float ctr = (1. + e * e) / (2. * e), R = ctr - e;
  float turnd = 0.; int steps = 0;
  for (int i = 0; i < 26; i++) {
    vec2 ax = abs(z.x) > abs(z.y) ? vec2(sign(z.x), 0.) : vec2(0., sign(z.y)); vec2 v = z - ax * ctr; float m = dot(v, v);
    if (m >= R * R) break;
    z = ax * ctr + v * R * R / m; k *= R * R / m; k = k; // mirrored over the edge
    vec2 t = vec2(-ax.y, ax.x); z -= 2. * dot(z, t) * t; steps++;                            // and turned back: together half a turn round the middle of the edge
  }
  float c0 = 1.; // the square, unrolled to straight sides
  vec2 u = 2. * z / (1. + dot(z, z)); float side = 2. * e / (1. + e * e); u /= side;     // Klein's model has straight edges
  float w = 1. / (k) * 0. + 1.; vec2 q = u * vec2(1235., 700.) ;
  return vec3(q, float(steps)); }
vec4 picture(vec2 p) {
  vec3 c;
  if (act == 0) {
    vec2 q = p / big; q.x += 40. * sin(q.y / 330. + n * .4) * swell; q.y += 20. * sin(q.x / 400. - n * .4);
    float d = sd(one_, q); float f = (d - 20.) / 190. - n * .05;
    c = four_inks(f, CYAN, NIGHT, CYAN, CREAM); c = lay(c, NIGHT, edge(d - 26.)); c = lay(c, RED, edge(d));
    if (g > 5.5) c = lay(c, ORANGE, edge(d + 24.) * stripes(-d / 62. + (g - 5.) * .08, .4) * edge(-d - 24. - 60. * (g - 5.)));
  } else if (act == 1) {
    vec2 q = p / big; q.x += 36. * sin(q.y / 300. + n * .4); q.y += 26. * sin(q.x / 330. - n * .4);
    float d = sd(hair, q); vec4 w = inks(hair_ink, q);
    c = lay(RED, NIGHT, stripes(d / 120. - n * .08, .5)); c = lay(c, NIGHT, edge(d - 26.)); c = lay(c, g < 5. ? CREAM : CYAN, edge(w.r)); c = lay(c, g < 5. ? CYAN : CREAM, edge(w.g));
  } else if (act == 3) {                                   // nobody else: a held breath
    vec2 q = turn(spin) * (p - at) / big; q.x += 60. * sin(q.y / 330. + n * .7); q.y *= 1. + .06 * sin(n * .9);
    float d = sd(one_, q); c = lay(RED, CREAM, edge(d));
  } else if (act == 2) {
    vec2 z = p / 720.; float k = 720.;
    vec2 a = z - at, b = z + at, w = div(a, b); k *= length(b) * length(b) * length(w) / (2. * length(at));       // one eye drinks, the other pours
    vec2 u = clog(w) / TAU; vec2 s = vec2(arms, spin); const float tall = .5668; s.y *= tall; vec2 t = mul(u, s); k *= TAU / length(s); t = vec2(t.y, t.x / 1.); t = vec2(t.x, t.y / tall); t += vec2(0., go * 1.4);
    // one turn round an eye is `arms` words across and `spin` rows down: even numbers, so the colours meet
    c = wall(t, k / 1.0);
  } else {
    vec2 z = p / 760.; float k = 760.;
    if (act == 5) { vec2 w = p; w.y += 130. * sin(w.x / 520. - n * .45) + 40. * sin(w.x / 210. + n * .5); float H = 520.; vec2 y = vec2(w.x, mod(w.y + H, 2. * H) - H) / H; bool o = mod(floor((w.y + H) / (2. * H)), 2.) > .5; y.x += (o ? -1. : 1.) * go * .6; y.x = four(y.x); vec2 e = cexp(y * PI * .5); z = div(e - vec2(1., 0.), e + vec2(1., 0.)); z = vec2(z.x, z.y); }
    if (act == 6 || act == 7) { vec2 l = clog(p / 330.); l = vec2(l.y, l.x); float N = 4. * PI / (3. * 3.8942); /* three times four words round, two roads side by side: the ends meet */ l.y += 2. * N * l.x / TAU; vec2 y = vec2(l.x, mod(l.y + go * .1 + .5 * N, N) - .5 * N) / (.5 * N); y.x += go * .5 * (mod(floor((l.y + go * .1 + .5 * N) / N), 2.) > .5 ? 1. : -1.); y.x = four(y.x);
       vec2 e = cexp(y * PI * .5); z = div(e - vec2(1., 0.), e + vec2(1., 0.)); }
    if (act == 4) { z = p / big; float l = dot(z, z); if (l > 1.) z /= l; vec2 a = shift; z = div(z + a, vec2(1., 0.) + mul(cj(a), z)); }
    vec3 h = plane(z, k); float d = sd(tile, h.xy); float id = mod(h.z, 4.);
    c = inked(d, 1. / max(fwidth(d) / px, 1e-4), id, bar); vec2 b = abs(h.xy) - vec2(1235., 700.);
    if (act == 7) { vec2 q = p / big; float D_ = sd(one_, q); vec3 i = inked(d, 1. / max(fwidth(d) / px, 1e-4), id, 0.); c = four_inks((D_ - 30.) / 200. - n * .08, PINK, YELLOW, PINK, NIGHT); c = lay(c, NIGHT, edge(D_ - 34.)); c = lay(c, i, edge(D_)); }
  }
  return vec4(c, 1.);
}
