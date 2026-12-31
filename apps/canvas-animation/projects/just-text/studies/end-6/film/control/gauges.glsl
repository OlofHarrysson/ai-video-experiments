// CONTROL made of measuring instruments; its two dials are alive. Behind it the same rings and ticks, as large as the board.
uniform sampler2D word; uniform sampler2D word_ink; uniform vec2 stretch, at; uniform float needle[2]; uniform float run, slip, big, warn;
uniform vec3 one, two, ground, rule, back, hand;
float dial(vec2 v, float n, float f, out float inner) {          // v in dial radii
  float r = length(v), a = atan(v.x, -v.y), k = a / TAU * 60.; float t = abs(fract(k + .5) - .5) / 60. * TAU * r, five = abs(fract(k / 5. + .5) - .5) / 12. * TAU * r;
  float c = max(cover(t - .011, f) * step(.80, r) * step(r, .92), cover(five - .022, f) * step(.68, r) * step(r, .92));
  inner = r; return c;
}
vec4 picture(vec2 p) {
  vec3 c = ground; c = mix(c, rule, max(.5 * grid(p + vec2(run, 0), 80., .7, px), grid(p + vec2(run, 0), 320., 2.4, px)));
  float x; vec2 v = p / big; float ring = dial(turn(run * .002) * v, 0., px / big, x); c = mix(c, back, ring);
  c = mix(c, back, cover(abs(length(v) - 1.) * big - 5., px));
  vec2 q = (p - at) / stretch; float f = px / min(stretch.x, stretch.y);
  vec2 d = inks(word_ink, q).xy; float halo = min(d.x, d.y);
  c = mix(c, ground, cover(halo - 14., f)); c = mix(c, one, cover(d.x, f)); c = mix(c, two, cover(d.y, f));
  for (int i = 0; i < 2; i++) {
    vec2 m = vec2(i == 0 ? -730. : 726., -13.), u = (q - m) / vec2(181., 251.); float r = length(u), w = px / 260.;
    if (r > 1.) continue;
    c = i == 0 ? vec3(0) : vec3(0); float k = dial(u, 0., w, x); c = mix(c, two, k);
    float a = needle[i]; vec2 n = turn(-a) * u;                   // needle points up at 0
    if (slip > 0.) c = mix(c, warn > 0. ? hand : two, step(.42, r) * step(r, .6) * step(0., n.x) * step(atan(n.x, -n.y), slip));
    float hand_ = max(abs(n.x) - .055 * (1. + n.y * 1.05), max(n.y - .16, -n.y - .9)); c = mix(c, hand, cover(hand_, w));
    c = mix(c, one, cover(r - .12, w)); c = mix(c, vec3(0), cover(r - .045, w));
  }
  return vec4(c, 1.);
}
