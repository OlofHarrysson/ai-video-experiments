// The ring that something left on a table.
uniform sampler2D src; uniform vec2 at, size; uniform vec3 one;
vec4 picture(vec2 p) { vec2 q = (p - at) / size; float d = (length(q) - 1.) * size.y; return mix(pic(src, p), vec4(one, 1.), cover(d, max(fwidth(d), px))); }
