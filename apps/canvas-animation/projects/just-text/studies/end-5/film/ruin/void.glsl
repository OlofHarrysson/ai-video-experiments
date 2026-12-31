// Nearly nothing: four small letters on an empty sheet, and the O is a hole that opens.
uniform sampler2D word; uniform float r; uniform vec3 ground, black;
vec4 picture(vec2 p) { vec3 c = mix(ground, black, cover(sd(word, p - vec2(45., 0.)), px * 1.4)); return vec4(mix(c, black, cover(length(p) - r, px)), 1.); }
