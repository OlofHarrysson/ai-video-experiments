// The place where a word is missing.
uniform sampler2D src; uniform vec2 at; uniform float radius; uniform vec3 dark;
vec4 picture(vec2 p) { return mix(pic(src, p), vec4(dark, 1.), cover(length(p - at) - radius, px)); }
