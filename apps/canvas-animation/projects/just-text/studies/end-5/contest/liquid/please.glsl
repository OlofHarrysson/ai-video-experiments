// PLEASE begs. act 0 it strikes and echoes, 1 its E breeds, 2 it melts, 3 it folds into an animal, 4 it goes round a throat.
uniform sampler2D word, sway, drip; uniform usampler2D word_cell;
uniform float g, bass; uniform int act; uniform float mid[6]; uniform float hole; uniform sampler2D next_;
float one_letter(vec2 q, int k) { return letter(word_cell, q) == k && abs(q.x) < 1279. && abs(q.y) < 719. ? sd(word, q) : 60.; }
vec3 ground(float d, float t) { return three_inks(d / 132. - t, ACID, NIGHT, PINK); }
vec4 picture(vec2 p) {
  vec3 c = NIGHT;
  if (act == 0) {
    float s = g < .5 ? 1.02 : g < 1.5 ? .80 : .86 + .01 * g; vec2 q = p / s;
    q.y += 26. * sin(q.x / 210. + g * 1.3) * (g < .5 ? 0. : .6 + bass);
    float d = sd(word, q) * s;
    c = ground(d + 12. * sin(atan(p.y, p.x) * 9. + g), g * .23);
    c = lay(c, NIGHT, edge(d - 26.)); c = lay(c, CREAM, edge(d - 13.)); c = lay(c, PINK, edge(d));
    c = lay(c, NIGHT, edge(d + 16.) * stripes((-d - 16.) / 30. - g * .34, .30) * step(1.5, g) * edge(-d - 16. - 28. * g));
  } else if (act == 1) {
    // P L E A S E: the first E has young ones, pushed out to both sides
    float n = 2. + g * 2.; int N = int(n);
    c = mix(ACID, YELLOW, 0.); c = lay(ACID, NIGHT, stripes(p.y / 60. + .35 * sin(p.x / 170. + g), .22));
    float total = 5. + float(N), wide = 2500. / total * 1.0;
    for (int i = 0; i < 5 + N; i++) {
      int k = i < 2 ? i : i < 2 + N ? 2 : i - N + 1;
      float at = (float(i) + .5) * wide - 1250., young = float(i - 2);
      bool e = i >= 2 && i < 2 + N;
      vec2 q = p - vec2(at, e ? 70. * sin(young * .9 + g * 1.4) : 0.);
      float sx = wide / 400. , sy = e ? .80 + .18 * cos(young * .9 + g * 1.4) : .97;
      sx *= e ? 1.35 : 1.15;
      q = q / vec2(sx, sy); q.x += mid[k];
      float d = one_letter(q, k) * sqrt(sx * sy) ;
      vec3 ink = e ? (i % 3 == 0 ? CREAM : i % 3 == 1 ? PINK : ORANGE) : PINK;
      c = lay(c, NIGHT, edge(d - 15.)); c = lay(c, ink, edge(d));
      c = lay(c, NIGHT, edge(d + 13.) * edge(-d - 21.) );
    }
  } else if (act == 2) {
    // curtains of itself running down, the nearest is the word
    c = PINK;
    for (int k = 7; k >= 0; k--) {
      float K = float(k), t = max(0., g * .55 + K * .36);
      vec2 q = p; q.y += 60. - K * 34.; q.x += 22. * sin(q.y / 190. + g * .9 + K * .5) * smoothstep(-300., 700., q.y);
      float run = .35 + 1.5 * pow(noise(vec2(q.x / 74. , 3.7)), 1.5), y0 = 170.;
      q.y = q.y < y0 ? q.y : y0 + (q.y - y0) / (1. + run * t);
      q /= .97;
      float d = sd(drip, q);
      vec3 ink = k == 0 ? CREAM : k % 3 == 1 ? PINK : k % 3 == 2 ? ACID : ULTRA;
      float line = k == 0 ? 20. : 10.;
      c = lay(c, NIGHT, edge(d - line)); c = lay(c, ink, edge(d));
      if (k == 0) c = lay(c, PINK, edge(d + 15.) * stripes(-d / 26. - g * .5, .55));
    }
  } else if (act == 3) {
    // a wall of pleas, and something swells behind it
    float swell = g < .5 ? .4 : g < 1.5 ? 1.15 : .95 + .12 * sin(g * 2.); vec2 m = vec2(420. * sin(g * .5 - .4), 60. * cos(g * .9)); 
    vec2 e = p - m; float r = length(e * vec2(.80, 1.)) / 640.; float k = r < 1. ? sqrt(1. - r * r) : 0.;
    vec2 q = m + e * mix(1., .30, k * min(swell, 1.1)); q.y += 34. * sin(q.x / 260. + g * .8);
    vec2 cell = vec2(640., 268.); float row = floor(q.y / cell.y + .5); q.x += (mod(row, 2.) - .5) * (g * 46. + 320.);
    float col = floor(q.x / cell.x + .5); vec2 u = (q - vec2(col, row) * cell) / vec2(.246, .182);
    bool odd = mod(row + col, 2.) > .5; float d = sd(word, u);
    vec3 A = odd ? PINK : ACID, B = odd ? ACID : PINK; if (r < 1.) { A = odd ? CREAM : ULTRA; B = odd ? ULTRA : PINK; }
    c = lay(B, A, edge(d));
    c = lay(c, NIGHT, edge(abs(r - 1.) * 640. - 14.));
  } else {
    // the word round and round a throat, and the throat opens
    float l = logr(p), a = atan(p.y, p.x) / TAU;
    float turns = l * 1.3 - g * .42 + a * 2.0, row = floor(turns);
    float along = a * 3. + g * .07; vec2 q = vec2((fract(along) - .5) * 2560., (.5 - fract(turns)) * 1520.);
    float d = sd(word, q);
    bool odd = mod(row, 2.) > .5; vec3 one = odd ? ACID : PINK, two = odd ? PINK : ACID;
    float w = clamp(60. / max(length(p), 60.), 0., 1.);
    d *= length(p) / 1500.;
    c = lay(one, two, clamp(.5 - d / px, 0., 1.)); c = lay(c, NIGHT, clamp(.5 - (abs(d - 4.) - 4.) / px, 0., 1.));
    float h = length(p * vec2(1., 1.35)) - hole + 18. * sin(atan(p.y, p.x) * 7. + g * 2.);
    c = lay(c, NIGHT, edge(h - 46.)); c = lay(c, ORANGE, edge(h - 30.)); c = lay(c, TURQ, edge(h));
    c = lay(c, NIGHT, edge(h + 14.)); c = lay(c, picm(next_, turn(max(0., 900. - hole) * .001) * p * 1330. / max(hole, 1.)).rgb, edge(h + 26.));
  }
  return vec4(c, 1.);
}
