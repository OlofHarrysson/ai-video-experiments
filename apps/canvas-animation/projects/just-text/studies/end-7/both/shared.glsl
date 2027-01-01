float line(float d, float w) { return clamp((w * .5 - abs(d)) / px + .5, 0., 1.) * min(1., w / px); }                                   // a line w wide along d = 0
float luma(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
float halo(float d, float w) { return 1. / (1. + d * d / (w * w * .25)) * exp(-d / (w * 3.)); }                                       // the glow round something, w wide
vec2 boil(vec2 q, float seed) { return q + 2.4 * (vec2(noise(q * .007 + seed * 7.1), noise(q * .007 + seed * 3.7 + 50.)) - .5) + 1.2 * (vec2(noise(q * .03 + seed * 5.3), noise(q * .03 + seed * 2.9 + 9.)) - .5); }
