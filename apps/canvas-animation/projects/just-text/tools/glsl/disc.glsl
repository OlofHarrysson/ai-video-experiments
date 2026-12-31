// A round hole in a picture. at: x, y, radius.
uniform sampler2D src; uniform vec3 at, one;
vec4 picture(vec2 p) { return mix(pic(src, p), vec4(one, 1.), cover(length(p - at.xy) - at.z, px)); }
