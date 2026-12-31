// A word that is turned over its middle line: high goes from 1 (as it was drawn) through 0 to -1 (upside down).
uniform sampler2D word; uniform float high; uniform vec3 ground, ink;
vec4 picture(vec2 p) { float h = abs(high) < .02 ? .02 : high, d = sd(word, vec2(p.x / 1.04, p.y / (1.04 * h))) * min(1., abs(h)); return vec4(lay(ground, ink, edge(d)), 1.); }
