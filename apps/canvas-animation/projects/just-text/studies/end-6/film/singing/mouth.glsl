// TAKE THE WORDS. act 0 the lips part, 1 a tongue of words runs out of them, 2 it coils up and breeds, 3 the coils fill everything.
uniform sampler2D lips, words, one_; uniform sampler2D lips_ink; uniform float g, n, swell, open_, up, big, out_, runs; uniform int act; uniform int count; uniform sampler2D pour_ink; uniform sampler2D src, src2, outof; uniform vec4 coil[14];
vec3 band(vec2 cell, float k, vec3 ground, vec3 ink) { float d = sd(words, cell * vec2(2560., 1440.)); return lay(ground, ink, hard(d, k)); }
vec3 mouth(vec2 p, vec3 under, bool ground, out float hollow) {
  vec2 q = (p - vec2(0., up)) / big; float lens = max(0., 1. - pow(abs(q.x) / 1275., 2.)); q.y += 14. * sin(q.x / 210. - n * .6) * lens;
  float s = q.y > 0. ? 1. : -1.; float was = 260. * lens, now = was * open_, y = abs(q.y);           // the opening between the lips is `open_` of the drawn one
  vec2 u = vec2(q.x, s * (y < now ? y / max(open_, .001) : was + (y - now) * 1.)); float d = sd(lips, u) * big; vec4 w = inks(lips_ink, u);
  hollow = length(q) < 1600. ? (y - now * 1.05) : 1e4;
  vec3 c = under; if (ground) { float f = d / 250. - n * .06; c = four_inks(f, ULTRA, NIGHT, ULTRA, hex(0x0A6BFF)); }
  c = lay(c, NIGHT, edge(max(abs(q.x) - 1270., y - now - 60. * lens)));
  c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, RED, edge(d)); c = lay(c, ROSE, edge(w.g));
  c = lay(c, WINE, edge(d + 26.) * stripes(-d / 34. - n * .07, .30) * (1. - edge(w.g - 12.)) * step(3.5, n));
  return c; }
// the tongue itself: broad, round, with rows of WORDS running down it
vec3 tongue(vec2 p, vec3 c, float reach) {
  float y = p.y - up + 95. * big, wide = (350. + .12 * y) * big, x = p.x - 40. * sin(n * .5) * y / 400., b = x / wide;
  float round_ = 170. * big * (1. - sqrt(max(0., 1. - b * b))), end_ = reach - 260. * big * (1. - sqrt(max(0., 1. - b * b)));
  float d = max(max(abs(x) - wide, round_ - y), y - end_); if (d > 40.) return c;
  float v = pow(max(y, 0.) / big, .72) / 34. - n * .10 + .16 * b * b, row = floor(v); float hv = 1. / max(length(vec2(dFdx(v), dFdy(v))) / px, 1e-4);
  float w = sd(words, vec2(b * .53, fract(v) - .5) * vec2(2560., 1440.) * 1.04) * hv / 1440.; bool odd = mod(row, 2.) > .5;
  c = lay(c, NIGHT, hard(d - 14., 1.)); return lay(c, lay(odd ? RED : hex(0xD8004A), odd ? CREAM : ROSE, hard(w, 1.)), hard(d, 1.)); }
vec4 picture(vec2 p) {
  vec3 c; float hollow;
  if (act == 0) c = mouth(p, NIGHT, true, hollow);
  if (act == 0 && out_ > 0.) c = tongue(p, c, out_);
  if (act == 1) {                                          // a ribbon folds out of the mouth, every fold nearer than the last
    c = tongue(p, mouth(p, NIGHT, true, hollow), 520.);
    vec3 at[7] = vec3[7](vec3(330., up - 60., 3.), vec3(-330., -250., 74.), vec3(520., -60., 124.), vec3(-760., 170., 178.), vec3(980., 430., 236.), vec3(-1200., 800., 300.), vec3(1500., 1200., 380.));
    for (int i = 0; i < 7; i++) { at[i].x += (20. + 26. * float(i)) * sin(n * .55 - float(i) * .8); at[i].y += 14. * float(i) * sin(n * .5 - float(i)); }
    for (int i = 1; i < 6; i++) { if (float(i) >= out_) break;
      vec3 a = at[i], b = at[i + 1]; bool right = b.x > a.x; vec3 l = right ? a : b, r = right ? b : a; float t = (p.x - l.x) / (r.x - l.x);
      float h = mix(l.z, r.z, clamp(t, 0., 1.)), y = mix(l.y, r.y, t) + h * .5 * sin(clamp(t, 0., 1.) * PI) * (right ? 1. : -1.) * .6;
      float over = max(l.x - p.x, p.x - r.x) / (h * .55); float hh = over > 0. ? h * sqrt(max(0., 1. - over * over)) : h; float d = over > 1. ? 1e3 : abs(p.y - y) - hh;
      float u = t * 2. + (right ? -1. : 1.) * (n * .09) ; vec2 cell = vec2((fract(u) - .5) * 1.07, (p.y - y) / (2. * h * .93));
      vec3 un = i % 2 == 0 ? RED : hex(0x9C0034), ink = i % 2 == 0 ? CREAM : ROSE; float w = sd(words, cell * vec2(2560., 1440.)) * (2. * h) / 1440.;
      vec3 b_ = lay(un, ink, hard(w, 1.)); c = lay(c, NIGHT, hard(over > 1. ? 1e3 : abs(p.y - y) - hh - 16., 1.)); c = lay(c, b_, hard(d + 3., 1.)); }
  }
  if (act == 4) { c = mouth(p, pic(src, p).rgb, false, hollow); vec2 q = (p - vec2(0., up)) / big; c = lay(c, pic(src2, p).rgb, edge(max(hollow * big + 30., (abs(q.x) - 1240.) * big))); return vec4(c, 1.); }
  if (act == 6) {                                          // the whole flood at once
    vec2 q = p / big; q.x += 30. * sin(q.y / 260. + n * .6) * smoothstep(-500., 700., q.y); q.y += 22. * sin(q.x / 300. - n * .5) * smoothstep(-500., 700., q.y); vec4 w = inks(pour_ink, q); float d = w.g, e = min(d - 26., w.r);
    c = four_inks(e / 230. - n * .06, ULTRA, NIGHT, ULTRA, hex(0x0A6BFF)); float in_ = max(length((q - vec2(-800., -270.)) * vec2(.62, 1.)) - 330., 0.);
    c = lay(c, NIGHT, edge(in_ - 1.)); c = lay(c, NIGHT, edge(w.r - 22.)); c = lay(c, RED, edge(w.r)); c = lay(c, ROSE, edge(w.r + 22.) * edge(-w.r - 34.));
    c = lay(c, NIGHT, edge(d - 50.)); c = lay(c, RED, edge(d - 32.)); c = lay(c, CREAM, edge(d)); c = lay(c, PINK, edge(d + 20.) * stripes(-d / 46. - g * .1, .4)); return vec4(c, 1.); }
  if (act == 5) {                                          // a choir of mouths
    vec2 cell = vec2(1040., 620.) * big, w = p; w.y += 40. * sin(p.x / 400. + n * .5); float row = floor(w.y / cell.y + .5); w.x += mod(row, 2.) * cell.x * .5 + (mod(row, 2.) > .5 ? 1. : -1.) * n * 5.; float col = floor(w.x / cell.x + .5);
    vec2 q = (w - vec2(col, row) * cell) / (.40 * big); float phase = col * 1.7 + row * 2.3 + 1.2; int kind = int(mod(col + row * 2. + 30., 3.));
    float o = .85 + .75 * sin(n * .75 + phase) ; float lens = max(0., 1. - pow(abs(q.x) / 1275., 2.)), was = 260. * lens, now = was * o, y = abs(q.y), s = q.y > 0. ? 1. : -1.;
    vec2 u = vec2(q.x, s * (y < now ? y / max(o, .001) : was + y - now)); float d = sd(lips, u) * .4 * big; vec4 ww = inks(lips_ink, u);
    vec3 ink = kind == 0 ? PINK : kind == 1 ? ACID : CREAM, un = kind == 0 ? ACID : kind == 1 ? VIOLET : PINK;
    c = lay(un, NIGHT, stripes(d / 58. - n * .1, .3)); c = lay(c, NIGHT, max(edge(d - 14.), edge(max((y - now) * .4 * big, abs(q.x) * .4 - 500.)))); c = lay(c, ink, edge(d)); c = lay(c, CREAM, edge(ww.g));
    vec2 t = vec2(q.x / .62, q.y / max(.30 * o, .01)); float od = sd(outof, t) * .3; c = lay(c, un, edge(od) * edge(y - now + 20.));
    return vec4(c, 1.); }
  if (act >= 2) {
    // the plane is shared out between coils; each is one endless line of WORDS wound up
    float best = 1e9, second = 1e9; int id = 0; vec2 a = vec2(0.), b = vec2(0.);
    vec2 q = p + 26. * vec2(sin(p.y / 210. + n * .5), cos(p.x / 240. - n * .4));
    for (int i = 0; i < count; i++) { float r = length(q - coil[i].xy) - coil[i].z; if (r < best) { second = best; b = a; best = r; id = i; a = coil[i].xy; } else if (r < second) { second = r; b = coil[i].xy; } }
    vec2 v = q - a; float r = length(v), w = coil[id].w, hand = id % 2 == 0 ? 1. : -1., th = atan(v.y * hand, v.x) / TAU + n * .03;
    float kk = r / w - th, m = floor(kk), across = fract(kk) - .5, turns = m + th + .5 + 0.; float s = PI * w * turns * turns + n * 14.;
    float L = w * 1.95; vec2 cell = vec2(fract(s / L * hand) - .5, -across * 1.10); float K = w / 1440. * .9;
    float word_ = mod(floor(-s / L * hand), 2.);
    int kind = id % 4; vec3 ink = kind == 0 ? CREAM : kind == 1 ? ROSE : kind == 2 ? RED : ULTRA, un = kind == 0 ? RED : kind == 1 ? ULTRA : kind == 2 ? NIGHT : CREAM; if (act == 3) { vec3 t = ink; ink = un; un = t; }
    c = band(cell, K, un, ink); c = lay(c, un, clamp(.5 - (r - w * .55) / px, 0., 1.)); c = lay(c, ink, clamp(.5 - (r - w * .3) / px, 0., 1.));
    if (act == 3) { float pit = open_ * (id == 0 ? 1. : .34); c = lay(c, NIGHT, hard(r - pit - 16., 1.));  }
    c = lay(c, NIGHT, clamp(.5 - (second - best - 24.) / (2. * px), 0., 1.));
  }
  return vec4(c, 1.);
}
