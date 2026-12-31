// CUT THE POWER: the strands of the gum are cut, the slabs slide, the current races through the letters and dies.
uniform sampler2D word, gum; uniform float g, bass, dead; uniform int act; uniform float slide[3]; uniform float more;
vec4 picture(vec2 p) {
  vec3 c; float lie = p.y + .0945 * p.x;
  float slab = lie < -375. ? 0. : lie < 170. ? 1. : 2., side = min(abs(lie + 375.), abs(lie - 170.));
  vec2 q = p; q.x += slide[int(slab)];
  if (more > .5) { // finer and finer slices
    float n = lie / (190. / more), i = floor(n); q.x += (mod(i, 2.) * 2. - 1.) * 70. * sin(g * 1.7 + i) ; side = min(side, abs(fract(n + .5) - .5) * 190. / more); }
  float d = sd(word, q / .97) * .97;
  vec2 u = vec2(q.x + 18. * sin(p.y / 200. + g), -12.); float s = sd(gum, u);
  vec3 strands = lay(NIGHT, VIOLET, stripes(s / 60. + g * .3, .45));
  if (act == 0) {
    c = strands;
    c = lay(c, BLACK, edge(d - 30.)); c = lay(c, ACID, edge(d));
    c = lay(c, BLACK, edge(d + 14.) * edge(-d - 23.));
    c = lay(c, BLACK, edge(side - 12.));
    if (g > .5 && g < 2.5) c = lay(c, CREAM, edge(side - 26. + 8. * g));
  } else if (act == 1) {
    // current: it runs along the edges of the letters
    bool hot = g > 2.5; vec3 A = hot ? CREAM : ACID, B = hot ? hex(0xFF1E8C) : ULTRA; if (hot) d = sd(word, q / .97 + 22. * vec2(sin(p.y / 90. + g * 2.) * step(.72, noise(vec2(floor(p.y / 40.), g))), 0.)) * .97;
    c = lay(BLACK, B, stripes(d / 74. - g * .5, .4) * step(0., d));
    c = lay(c, BLACK, edge(d - 26.)); c = lay(c, A, edge(d));
    float w = d + 9. * sin(p.x / 23. + g * 2.) * sin(p.y / 31. - g * 3.);
    c = lay(c, BLACK, edge(d + 12.) * stripes(-w / (hot ? 58. : 40.) - g * .5, hot ? .34 : .52));
    if (!hot) c = lay(c, CREAM, edge(d + 20.) * stripes(-w / 40. - g * .5 + .26, .10));
    c = lay(c, BLACK, edge(side - 10.));
  } else {
    // out: only the wires still glow
    float on = step(hash(vec2(floor(q.x / 250.), slab + g * 3.)), 1. - dead * .75);
    float wire = abs(d + 7.) - (7. - 4. * dead); float jag = 5. * (noise(p / 14. + g * 9.) - .5) * 2.; wire += jag * dead;
    vec3 heat = mix(ACID, RED, step(.45, dead));
    c = lay(BLACK, heat, edge(wire) * on);
    c = lay(c, hex(0x24104A), edge(abs(d + 7.) - 3.) * (1. - on));
    float in_ = abs(d + 34.) - 3.; c = lay(c, ULTRA, edge(in_) * on * step(dead, .5));
  }
  return vec4(c, 1.);
}
