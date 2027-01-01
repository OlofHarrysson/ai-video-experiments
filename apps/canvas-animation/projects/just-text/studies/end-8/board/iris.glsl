// The picture is left only inside a circle.
uniform sampler2D a; uniform vec2 centre; uniform float radius; uniform vec3 under;
vec4 picture(vec2 p) { return vec4(mix(under, pic(a, p).rgb, cover(length(p - centre) - radius, px * 1.6)), 1.); }
