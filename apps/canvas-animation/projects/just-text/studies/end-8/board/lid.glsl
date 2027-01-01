// Two lids close over the picture; `open` from 1 to 0.
uniform sampler2D a; uniform float open, mid; uniform vec3 skin, rim;
vec4 picture(vec2 p) { float x = p.x / 1500., h = open * 1150. * (1. - x * x), d = abs(p.y - mid - 60. * (1. - open) * (1. - x * x)) - h; vec3 c = mix(skin, pic(a, p).rgb, cover(d, px * 1.6)); return vec4(mix(c, rim, cover(abs(d) - 4., px * 1.6) * step(.02, open)), 1.); }
