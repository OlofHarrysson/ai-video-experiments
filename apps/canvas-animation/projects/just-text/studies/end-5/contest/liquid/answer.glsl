// I WAS FINISHED, and it grows on. In the growth stands I GAVE YOU THE, and out of it opens the ANSWER.
uniform sampler2D done, coral, gave, word; uniform float g, bass, out_, in_, fan, spread; uniform int act;
vec4 picture(vec2 p) {
  vec3 c; float v = cubic(coral, p).g, lab = .19 - v; lab *= 100.;
  if (act == 0) {
    float s = g < .5 ? 1.05 : .9; vec2 b = p / s; float drown = max(0., g - 14.5); b += drown * 9. * vec2(sin(p.y / 60. + g), sin(p.x / 75. - g * 1.3)); float d = sd(done, b) * s; lab -= drown * step(d, 0.) * .9;
    float far = d > 0. ? d - out_ : -d - in_, wild = step(15.5, g);
    vec3 o1 = wild > .5 ? hex(0xFF1E8C) : ULTRA, o2 = wild > .5 ? NIGHT : hex(0x7FD4FF), i1 = wild > .5 ? ULTRA : NIGHT, i2 = wild > .5 ? CREAM : ORANGE;
    c = d > 0. ? lay(o1, o2, edge(lab) * edge(far - 20.)) : (far > 0. ? ORANGE : lay(i1, i2, edge(lab)));
    if (in_ > 4.) c = lay(c, i1, edge(abs(far) - 7.) * edge(d));
    if (out_ > 4.) c = lay(c, CREAM, edge(abs(far - 20.) - 9.) * edge(-d));
    if (in_ > 4.) c = lay(c, i2, edge(abs(d + 13.) - 9.));
    c = lay(c, NIGHT, edge(abs(d - 10.) - 12.) * step(2.5, g));
  } else if (act == 1) {
    float s = g < .5 ? 1.05 : .95; vec2 q = p / s; float crawl = g > 4.5 ? 46. : 10.; q += crawl * vec2(sin(p.y / 150. + g * 1.1) * .7, cos(p.x / 210. - g * 1.3)); float d = sd(gave, q) * s;
    bool late = g > 4.5; vec3 under = late ? lay(hex(0xFF1E8C), ORANGE, edge(lab)) : lay(NIGHT, hex(0xFF1E8C), edge(lab)), in2 = late ? lay(NIGHT, CREAM, edge(lab)) : lay(CREAM, ULTRA, stripes(-d / 40. - g * .3, .22) * edge(d + 26.));
    c = under; c = lay(c, NIGHT, edge(d - 22.)); c = lay(c, g < 1.5 ? CREAM : in2, edge(d));
    c = lay(c, CREAM, edge(d) * edge(-d - 18.));
  } else if (act == 2) {
    // a fan of letters opens; behind it stand its elders
    c = lay(hex(0xFF1E8C), NIGHT, edge(lab));
    vec2 foot = vec2(0., 760.);
    for (int i = 6; i >= 0; i--) {
      float I = float(i); vec2 e = p - foot; float r = length(e), a = atan(e.x, -e.y);
      float open = clamp(fan - I * .10, .03, 1.), big = (1. + I * spread) * mix(.75, 1., open);
      a /= open; r /= big; if (abs(a) > 2.6) continue;
      vec2 q = foot + r * vec2(sin(a), -cos(a)); q.x += 14. * sin(r / 90. - g * 1.4 + I);
      float d = sd(word, q / .96) * big * open;
      vec3 ink = i == 0 ? CREAM : i % 3 == 1 ? hex(0x00D98B) : i % 3 == 2 ? hex(0xFF1E8C) : YELLOW;
      c = lay(c, NIGHT, edge(d - 20.)); c = lay(c, ink, edge(d));
      if (i > 0) c = lay(c, NIGHT, edge(d + 20.) * stripes(-d / 40. + g * .3, .3)); else if (g > 2.5) c = lay(c, hex(0x00D98B), edge(d + 18.) * stripes(-d / 44. - g * .32, .34));
    }
  } else {
    // the fan has a twin, then more: they breed round one centre
    c = lay(hex(0xFF1E8C), NIGHT, edge(lab));
    float n = g < 3.5 ? 2. : 3.;
    for (int i = 3; i >= 0; i--) {
      float I = float(i), d = petals(word, p * vec2(.74, 1.), n, (mod(I, 2.) * 2. - 1.) * .11 * g + I * PI / n, (.53 + .03 * g) * pow(1.7, I));
      vec3 ink = i == 0 ? CREAM : i == 1 ? hex(0x00D98B) : i == 2 ? hex(0xFF1E8C) : YELLOW;
      c = lay(c, NIGHT, edge(d - 18.)); c = lay(c, ink, edge(d));
      c = lay(c, i == 0 ? hex(0xFF1E8C) : NIGHT, edge(d + 13.) * stripes(-d / 32. - g * .3 + .2, .3));
    }
  }
  return vec4(c, 1.);
}
