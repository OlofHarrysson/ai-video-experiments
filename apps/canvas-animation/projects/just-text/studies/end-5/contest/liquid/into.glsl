// The new picture arrives inside the letters of the old one.
uniform sampler2D old, new_, word; uniform float size, grow;
vec4 picture(vec2 p) { float d = (size > 0. ? sd(word, p / size) * size : (length((p - vec2(362., -13.)) * vec2(.8, 1.)) - 640.)) - grow; vec3 c = lay(pic(old, p).rgb, NIGHT, edge(d - 18.)); return vec4(lay(c, pic(new_, p).rgb, edge(d)), 1.); }
