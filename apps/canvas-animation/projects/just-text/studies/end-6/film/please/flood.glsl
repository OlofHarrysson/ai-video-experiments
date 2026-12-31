// The letters burst from their marrow: ink wells up along their middles, reaches the skin, throws drops and takes the frame. t: distance reached.
uniform sampler2D word, src; uniform float t, rough; uniform vec3 blue, rim, rim2;
vec4 picture(vec2 p) {
  float f = px * 1.5, a = noise(p / 190. + 3.) - .5, b = noise(p / 85. + 11.) - .5; float d = sd(word, p) - t - rough * (a * 1.6 + b * .5);
  vec3 c = pic(src, p).rgb; c = mix(c, rim2, cover(d - 46., f)); c = mix(c, rim, cover(d - 26., f)); return vec4(mix(c, blue, cover(d, f)), 1.);
}
