// Light on black. Everything here is light that is added up, so colours may be brighter than 1.
vec3 far3(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.); return texture(t, c / D + .5).rgb + length(q - c); }   // three distances at once
float line(float d, float w) { return clamp((w * .5 - abs(d)) / px + .5, 0., 1.) * min(1., w / px); }                                   // a line w wide along d = 0, dimmer when thinner than a pixel
float halo(float d, float r) { d = abs(d) / r; return 1. / (1. + d * d * 6.) * exp(-d * .8); }
vec3 dye(float t, vec3 a, vec3 b, vec3 c) { return t < .5 ? mix(a, b, t * 2.) : mix(b, c, t * 2. - 1.); }
