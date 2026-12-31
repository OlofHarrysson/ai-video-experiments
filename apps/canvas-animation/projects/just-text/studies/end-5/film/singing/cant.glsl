// I CAN'T. act 0 colour floods out of the letters, 1 a choir of itself sways behind it, 2 it grows wild and its apostrophe falls, a tear, 3 the tear lands.
uniform sampler2D word, wild; uniform sampler2D word_ink; uniform float g, n, swell; uniform int act; uniform float flood, pan, big; uniform vec2 tear;
vec3 current(vec2 p, float d, float t) {
  float y = p.y + 120. * sin(p.x / 430. + t * .5) + 46. * sin(p.x / 190. - t * .33 + p.y / 400.);
  float f = y / 260. + .95 * exp(-max(d, 0.) / 70.) - t * .035;
  return four_inks(f, ORANGE, WINE, RED, ORANGE * .0 + hex(0xFFB000));
}
vec4 picture(vec2 p) {
  vec3 c;
  if (act == 0) {
    float s = g < .5 ? 1.10 : g < 1.5 ? .94 : .97; vec2 q = p / s;
    q.x += (38. + 40. * swell) * sin(q.y / 330. + n * .42);
    float d = sd(word, q);
    c = lay(NIGHT, current(p, d, n), edge(d - flood + 40. * sin(p.x / 90. + n) * step(80., flood)));
    c = lay(c, NIGHT, edge(d - 22.)); c = lay(c, PINK, edge(d));
    if (g > 4.5) c = lay(c, WINE, edge(d + 16.) * stripes((-d - 16.) / 34. - (g - 5.) * .25, .34) * edge(-d - 16. - 34. * (g - 4.)));
    float w = inks(word_ink, q).g; c = lay(c, NIGHT, edge(w - 20.)); c = lay(c, TURQ, edge(w)); c = lay(c, CREAM, edge(w + 34.) * edge(-w - 48.));
  } else if (act == 1) {
    c = current(p, 900., n);
    for (int k = 6; k >= 0; k--) {
      float K = float(k), a = min(1., (g + 1.) / 3.); vec2 q = p; q.y += K * 74. * a - 90.; 
      q.x += (150. - K * 8.) * sin(n * .42 - K * .55) * (q.y - 700.) / -1400. * 1.3 + 60. * sin(q.y / 260. + n * .42 - K * .5);
      q /= .98 + .03 * K; float d = sd(word, q);
      vec3 ink = k == 0 ? PINK : k % 3 == 1 ? CREAM : k % 3 == 2 ? RED : hex(0xFFB000);
      c = lay(c, NIGHT, edge(d - (k == 0 ? 24. : 14.))); c = lay(c, ink, edge(d));
      if (k > 0) c = lay(c, WINE, edge(d + 14.) * edge(-d - 24.));
      float w = inks(word_ink, q).g; if (k == 0) { c = lay(c, NIGHT, edge(w - 22.)); c = lay(c, TURQ, edge(w)); c = lay(c, CREAM, edge(w + 34.) * edge(-w - 48.)); }
    }
  } else {
    vec2 q = p, v = p - vec2(27., 0.); float r = length(v), a = atan(v.y, v.x), R = act == 3 ? flood : 0.;
    if (act == 3) { r += min(R, 300.) * .13 * (sin(a * 7. + 1. + g * .2) + .7 * sin(a * 12. - g * .3)) * exp(-g * .30); q = drop(p, vec2(27., 0.), R); q += normalize(v) * 90. * sin(length(q) / 90. - g * .9) * exp(-g * .16); }
    q.x += pan; q.y += 30. * sin(q.x / 300. + n * .42) ; q.x += 60. * sin(q.y / 330. + n * .42);
    vec2 u = q; u.x = mod(q.x + 1290., 2580.) - 1290.;
    float d = min(sd(wild, u * .985), min(sd(wild, (u - vec2(2580., 0.)) * .985), sd(wild, (u + vec2(2580., 0.)) * .985)));
    c = lay(ORANGE, hex(0xFFB000), stripes(d / 74. - n * .08, .5)); c = lay(c, NIGHT, edge(d - 12.)); c = lay(c, PINK, edge(d));
    c = lay(c, CREAM, edge(d + 15.) * edge(-d - 25.)); c = lay(c, WINE, edge(d + 38.) * stripes(-d / 30. - g * .2, .5));
    if (act == 2) {
      vec2 e = (p - tear) / big + vec2(656., -460.); float w = inks(word_ink, e).g * big;
      float m = sd(word, -(p - tear - vec2(0., 95. * big)) * 16.5 / big) * big / 16.5;
      vec3 in_ = lay(TURQ, NIGHT, stripes(w / 46. + g * .15, .3) * edge(w + 40.)); in_ = lay(in_, TURQ, edge(m - 12.)); in_ = lay(in_, NIGHT, edge(m));
      c = lay(c, NIGHT, edge(w - 26.)); c = lay(c, CREAM, edge(w)); c = lay(c, in_, edge(w + 14.));
    } else {
      float i = floor((R - r) / 164.), f = fract((R - r) / 164.);
      vec3 ring = i == 5. || i == 6. ? RED : mod(i, 4.) == 1. ? CREAM : TURQ;
      if (!(i == 6.)) ring = lay(ring, NIGHT, edge(R - r - (i * 164. + 22.)) ); 
      ring = lay(ring, i == 5. || i == 6. ? RED : NIGHT, edge(abs(f - .6) * 164. - 7.));
      c = lay(c, NIGHT, hard(min(r, length(v)) - R - 20., 1.)); c = lay(c, ring, edge(r - R));
    }
  }
  return vec4(c, 1.);
}
