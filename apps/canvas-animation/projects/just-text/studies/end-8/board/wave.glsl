// A landscape of lines heaves, the near more than the far.
uniform sampler2D a; uniform float by, horizon, phase;
vec4 picture(vec2 p) { float k = clamp((p.y - horizon) / (720. - horizon), 0., 1.); vec2 q = p + vec2(.35 * by * k * sin(p.y / 180. + phase * .7), by * k * sin(p.x / 330. + phase + k * 3.)); return vec4(picm(a, q).rgb, 1.); }
