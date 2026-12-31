// A skin of level lines; the word presses through it from behind.
uniform sampler2D word; uniform float press, gap, width, sway, seed; uniform vec3 one, two; uniform float amp; uniform vec2 size;
float lump(vec2 q) {
  q /= size; float s = 0., w = 0.;                           // a sheet over the letters: soft shoulders, round tops
  for (int i = 0; i < 9; i++) { vec2 e = vec2(float(i % 3 - 1), float(i / 3 - 1)) * 34.; float k = exp(-dot(e, e) / 2200.); s += k * smoothstep(46., -70., sd(word, q + e)); w += k; }
  s /= w; return s;
}
float high(vec2 q) { return press * lump(q) + sway * (fbm(q * .0018 + seed) - .5); }
vec4 picture(vec2 p) {
  float hit = 0.; vec3 c = vec3(0); float top = 1e9;
  float base = ceil((p.y - 60.) / gap) * gap;
  for (int i = 46; i >= 0; i--) {                            // from the nearest line, lowest on screen, to the farthest
    float y = base + float(i) * gap, h = high(vec2(p.x, y)), at = y - h * amp;
    float e = 3., s = (high(vec2(p.x + e, y)) - high(vec2(p.x - e, y))) * amp / (2. * e), dd = (p.y - at) / sqrt(1. + s * s);
    if (dd > width) { return vec4(c, 1.); }                  // under a nearer line: hidden by the skin
    float a = cover(abs(dd) - width, px * 1.3);
    if (a > 0.) { vec3 ink = mix(two, one, smoothstep(.05, .6, h)); return vec4(mix(c, ink, a), 1.); }
  }
  return vec4(c, 1.);
}
