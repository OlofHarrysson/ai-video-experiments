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
    // the word goes under and its reflection stays; then the world hangs upside down and the letters of the reflection go out, one by one
    if (act == 3) p.y = -p.y;
    float H = act == 2 ? -60. : -400.; bool sea = p.y > H; float deep = p.y - H, wave = log(1. + max(deep, 0.) / 60.) * 13. - n * .5; vec2 q = p;
    if (sea) { q.y = H - deep * (act == 2 ? .92 : .82); q.x += sin(wave + .6 * sin(p.x / 300.)) * rough * (.15 + deep / 620.); q.y += rough * .16 * cos(wave); }
    vec2 S = vec2(0., H - sun); float r = length(q - S);
    vec3 A = sea ? VIOLET : ORANGE, B = sea ? hex(0x4A00D8) : hex(0xFF8A00); c = lay(A, B, stripes((r - 480.) / 150. - n * .04, .5));
    if (act == 2) { c = lay(c, NIGHT, edge(r - 400.)); c = lay(c, sea ? hex(0xC8008C) : PINK, edge(r - 380.)); }
    vec2 u = q; if (!sea) u.y -= part; else { u.x -= big; u.x += 26. * sin(u.y / 240. + n * .3); } u.y += base - H; float d = sd(word, u);
    if (sea || act == 2) {
      int k = letter(word_cell, u); int order[7] = int[7](0, 3, 2, 4, 9, 1, 5); bool gone = sea && act == 3 && float(order[k]) < swell; vec3 under = c;
      c = lay(c, NIGHT, edge(d - 22.) * (gone && swell > 6.5 ? 0. : 1.)); c = lay(c, gone ? under : sea ? YELLOW : CREAM, edge(d)); if (!gone) c = lay(c, NIGHT, edge(d + 13.) * edge(-d - 21.));
    }
    c = lay(c, CREAM, edge(abs(p.y - H) - 5.));
  }
  return vec4(c, 1.);
}
