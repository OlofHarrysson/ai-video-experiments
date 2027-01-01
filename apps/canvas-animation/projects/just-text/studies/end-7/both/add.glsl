// Light on top of a picture.
uniform sampler2D a, b; uniform float more;
vec4 picture(vec2 p) { return vec4(pic(a, p).rgb + more * pic(b, p).rgb, 1.); }
