// Two pictures side by side with a straight cut between them, and the right one has slid up. cut: where; up: how far; gap: how wide the cut is.
uniform sampler2D a, b; uniform float cut, up, gap; uniform vec3 one;
vec4 picture(vec2 p) { vec4 c = mix(pic(a, p), pic(b, p + vec2(0., up)), step(cut, p.x)); return mix(c, vec4(one, 1.), cover(abs(p.x - cut) - .5 * gap, px)); }
