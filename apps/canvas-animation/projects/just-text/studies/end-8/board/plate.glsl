// A quiet oval from picture a in the middle of picture b.
uniform sampler2D a, b; uniform vec2 centre, size;
vec4 picture(vec2 p) { float d = (length((p - centre) / size) - 1.) * size.y; return vec4(mix(pic(b, p).rgb, pic(a, p).rgb, cover(d, px * 2.)), 1.); }
