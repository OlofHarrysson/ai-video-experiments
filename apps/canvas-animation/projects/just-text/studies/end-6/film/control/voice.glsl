// A picture lit by a voice.
uniform sampler2D src; uniform float v;
vec4 picture(vec2 p) { return vec4(fade(pic(src, p).rgb, v), 1.); }
