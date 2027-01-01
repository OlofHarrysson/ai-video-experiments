// Pencil on black paper. The drawings are used with all their tones; what moves is the paper under the lens, the light, and the drawings themselves.
float luma(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
vec2 boil(vec2 q, float seed) { return q + 2.4 * (vec2(noise(q * .007 + seed * 7.1), noise(q * .007 + seed * 3.7 + 50.)) - .5) + 1.2 * (vec2(noise(q * .03 + seed * 5.3), noise(q * .03 + seed * 2.9 + 9.)) - .5); }
vec3 drawing(sampler2D t, vec2 q) { vec2 e = max(abs(q) - .5 * D + 3., 0.); return pic(t, q).rgb * smoothstep(36., 0., length(e)); }
