// PULL THE PLUG, and everything runs down the hole. PULL IT OUT comes up out of it like chewing gum.
uniform sampler2D word, gum; uniform float g, bass, drain, h; uniform int act; uniform vec2 hole; uniform vec3 sea1, sea2;
const float Y0 = -12.;
vec4 picture(vec2 p) {
  vec3 c; vec2 e = p - hole; float r = length(e), a = atan(e.y, e.x);
  if (act == 0) {
    float R = sqrt(r * r + drain * drain), turn_ = drain * 1.1 / (r + 160.);
    vec2 src = hole + turn(-turn_) * (e / max(r, 1.) * R);
    vec2 es = src - hole; float l = log(R + 40.), as = atan(es.y, es.x);
    float s = g < .5 ? .99 : .95; vec2 q = src / s;
    float d = sd(word, q) * s;
    float sp = l * 1.6 + as * 5. / TAU + g * .06;
    c = lay(sea1, sea2, stripes(sp * 2., .5));
    c = lay(c, NIGHT, edge(d - 26.)); c = lay(c, YELLOW, edge(d));
    float run = l * 5. + as * 0. + g * .6;
    c = lay(c, hex(0xFF4A00), edge(d + 17.) * stripes(-d / 36. - g * .05, .30) * step(1.5, g));
    float big = 104. + drain * .06 + 20. * bass, k = r - big; 
    c = lay(c, YELLOW, edge(k - 20.)); c = lay(c, NIGHT, edge(k));
    c = lay(c, sea1, edge(k + 30.) * stripes(log(r + 6.) * 2.4 + a / TAU * 3. + g * .5, .3));
  } else {
    float pop = act == 1 ? (g < .5 ? .56 : g < 1.5 ? .90 : .95) : .95;
    vec2 home = mix(hole, vec2(0.), act == 1 ? min(1., .3 + g * .7) : 1.);
    vec2 q = (p - home) / pop; q += home * (1. - 1.) ;
    float lag = act == 1 ? exp(-g * .9) : 0.; q.x += lag * 260. * sin(q.y / 420.);
    float t = clamp(abs(q.y) / max(h, 1.), 0., 1.), side = q.y < 0. ? -1. : 1.;
    float sag = 34. * sin(q.x / 160. + g * .8) * (1. - t) * min(h / 300., 1.);
    float y = abs(q.y) < h ? Y0 + side * 60. * t * t * t : Y0 + side * (60. + abs(q.y) - h);
    if (h < 1.) y = q.y;
    vec2 u = vec2(q.x + sag, y);
    float d = (abs(q.y) < h && abs(u.x) < 1270. ? cubic(gum, u).r : sd(gum, u)) * pop;
    float beam = a / TAU * 26. + .25 * sin(r / 130. - g) ;
    c = act == 1 ? lay(YELLOW, hex(0xFF4A00), stripes(beam + g * .05, .5)) : three_inks(d / 120. - g * .05, YELLOW, hex(0xFF4A00), NIGHT);
    if (act == 1) c = lay(c, three_inks(d / 120. - g * .05, YELLOW, hex(0xFF4A00), NIGHT), edge(d - 60. - 2000. * step(.5, g)));
    c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, VIOLET, edge(d));
    c = lay(c, hex(0xFF8CF0), edge(d + 14.) * edge(-d - 25.));
    c = lay(c, hex(0xFF8CF0), edge(d + 46.) * stripes(-d / 38. - g * .06, .3) * step(2.5, g + float(act) * 3. - 3.));
  }
  return vec4(c, 1.);
}
