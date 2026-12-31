// DELETE falls into the flower and bites it to nothing.
uniform sampler2D word, food; uniform usampler2D word_cell; uniform float g, eaten, swell; uniform float drop[6];
vec4 picture(vec2 p) {
  vec3 c;
    c = NIGHT; float n = 3.;
    for (int i = 3; i >= 0; i--) {
      float I = float(i), G = g + 5., d = petals(food, p * vec2(.74, 1.), n, (mod(I, 2.) * 2. - 1.) * .11 * G + I * PI / n, (.53 + .03 * G) * pow(1.7, I)) + eaten * 30.;
      vec3 ink = i == 0 ? YELLOW : i == 1 ? hex(0x00D98B) : i == 2 ? hex(0xFF1E8C) : YELLOW;
      c = lay(c, ink, edge(d)); c = lay(c, NIGHT, edge(d + 13.) * stripes(-d / 32. - G * .3 + .2, .3)); }
    vec2 q = p / .96; int k = letter(word_cell, q); 
    float best = 1e4;
    for (int i = 0; i < 6; i++) { vec2 u = q - vec2(0., drop[i]); int m = letter(word_cell, u); if (m == i && abs(u.y) < 719.) best = min(best, sd(word, u)); else if (abs(u.y) < 719.) best = min(best, 60.); }
    // it swells until there is no room for anything else
    best = mix(best, best - swell, step(.5, swell));
    c = lay(c, NIGHT, edge(best - 26.)); c = lay(c, CREAM, edge(best));
    if (g > 2.5) c = lay(c, RED, edge(best + 18.) * stripes(-(best + swell) / 50. + g * .35, min(.62, .1 * (g - 2.))));
    if (swell > .5) c = lay(c, NIGHT, edge(abs(best + swell) - 9.));
  return vec4(c, 1.);
}
