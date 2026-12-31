// SOMEONE. act 0 it stands on the water before a sun that was a full stop, 1 its letters drift apart, 2 the water is still: word and mirror image are lips, 3 they breathe.
uniform sampler2D word; uniform usampler2D word_cell; uniform float g, n, swell, rough, sun, part, big, base; uniform int act; uniform float mid[7];
float words(vec2 q, float apart) {
  if (apart < .01) return sd(word, q);
  float d = 1e4; for (int i = 0; i < 7; i++) { float K = float(i); vec2 u = q; u.y += apart * 70. * sin(K * 1.9 + n * .30) ; vec2 m = vec2(mid[i] , base); u = m + turn(apart * .13 * sin(K * 2.3 + n * .26)) * (u - m);
    float e = letter(word_cell, u) == i ? sd(word, u) : 1e3; d = min(d, e); } return d; }
vec4 picture(vec2 p) {
  vec3 c;
  if (act < 2) {
    float H = 110.; bool sea = p.y > H; vec2 q = p; 
    if (sea) { float deep = p.y - H, w = 24. + deep * .16; q.y = H - deep * 1.05; float s = sin(log(1. + deep / 60.) * 13. - n * .5 + .6 * sin(p.x / 300. + n * .2)); q.x += s * rough * (.15 + deep / 620.); q.y += rough * .16 * cos(log(1. + deep / 60.) * 13. - n * .5); }
    vec2 S = vec2(0., H - sun); float r = length(q - S);
    vec3 A = sea ? hex(0x3A00B8) : VIOLET, B = sea ? NIGHT : hex(0x4A00D8); if (act == 1) { A = sea ? VIOLET : PINK; B = sea ? hex(0x3A00B8) : hex(0xC8008C); }
    c = lay(A, B, stripes((r - 480.) / 150. - n * .05, .5)); 
    vec3 disc = lay(ORANGE, PINK, stripes((q.y - S.y) / 92. - n * .04, clamp(.15 + (q.y - S.y + 480.) / 1300., .1, .9)));
    if (act == 1) disc = lay(ORANGE, YELLOW, stripes((q.y - S.y) / 92. - n * .04, .4)); c = lay(c, NIGHT, edge(r - 500.)); c = lay(c, sea ? lay(PINK, hex(0xB00060), stripes((q.y - S.y) / 92. - n * .04, .5)) : disc, edge(r - 480.));
    vec2 u = q; u.y += base - H + (act == 1 ? 40. : 0.); float d = words(u, rough > 100. ? min(1., (g + 1.) / 4.) : 0.); 
    bool loose = act == 1; float line = loose ? 9. : 22.;
    c = lay(c, NIGHT, loose && !sea ? hard(d - line, 1.) : edge(d - line)); c = lay(c, act == 1 ? (sea ? YELLOW : CREAM) : sea ? ROSE : YELLOW, loose && !sea ? hard(d, 1.) : edge(d)); if (!sea) c = lay(c, NIGHT, hard(d + 13., 1.) * hard(-d - 21., 1.));
    c = lay(c, CREAM, edge(abs(p.y - H) - 5.));
  } else {
    vec2 q = p; float lens = max(0., 1. - pow(abs(p.x) / 1290., 2.)); float up = step(p.y, 0.);
    q.y *= 1. + .05 * sin(q.x / 260. - n * .5) * swell; float gap = part * lens, y = abs(q.y) - gap; float slot = -y; y = max(y, 0.) * (1. + .12 * part / 100.);
    y /= up > .5 ? 1.08 : .98; vec2 u = vec2(q.x, base - y + 0.) ; u.x += 18. * sin(u.x / 150. + n * .5); u /= big;  u.y += base * (1. - 1. / big);
    float d = sd(word, u) * big; float body = d;
    vec3 k = four_inks(max(d, 0.) / 330. - n * .05, VIOLET, NIGHT, PINK, hex(0x4A00D8));
    c = k; c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, YELLOW, edge(d)); c = lay(c, up > .5 ? ORANGE : PINK, edge(d + 16.) * stripes(-d / 34. - n * .1, .42));
    c = lay(c, CREAM, edge(d + 8.) * edge(-d - 16.));
    float t = gap > 1. ? abs(q.y) - gap : 1e3; c = lay(c, NIGHT, edge(max(t, abs(p.x) - 1290.)));
  }
  if (act == 3) {                                          // the lips call, and the call is lips
    c = NIGHT;
    for (int k = 5; k >= 0; k--) {
      float K = float(k), e = k == 0 ? 0. : K + min(1., g / 11.) * 1.; float S = big * pow(1.36, e); vec2 q = p / S; float lens = max(0., 1. - pow(abs(q.x) / 1290., 2.));
      float gap = part * lens * (1. + .5 * sin(K * 1.3 - g * .8)), y = abs(q.y) - gap; vec2 u = vec2(q.x + 18. * sin(q.x / 150. + n * .5), base - max(y, 0.) / 1.03); float d = sd(word, u);
      vec3 ink = k == 0 ? YELLOW : k % 3 == 1 ? PINK : k % 3 == 2 ? ORANGE : YELLOW; float solid = min(d, y < 0. && abs(q.x) < 1290. ? y : 1e3);
      float around = min(d, y < 0. ? y : 1e3); c = lay(c, k % 2 == 0 ? VIOLET : hex(0x3A00B8), edge((around - 60.) * S)); c = lay(c, NIGHT, edge((around - 26.) * S)); c = lay(c, ink, edge(d * S) * step(0., y)); c = lay(c, NIGHT, edge((d + 13.) * S) * edge((-d - 21.) * S) * step(0., y));
    }
  }
  return vec4(c, 1.);
}
