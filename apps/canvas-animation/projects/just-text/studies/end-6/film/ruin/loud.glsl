// Three cones shout at each other: rings against rings, and where they cross the word shakes.
uniform sampler2D word, word_ink; uniform vec3 cone[3]; uniform float gap, phase, amp; uniform vec3 one, two, face, second, line_;
vec4 picture(vec2 p) {
  float b = 0.; vec2 push = vec2(0.);
  for (int i = 0; i < 3; i++) { vec2 v = p - cone[i].xy; float l = length(v); push += v / max(l, 1.) * tri(l / 150. - phase * 2.) * exp(-l / 900.); float s = stripes(l / gap - phase, px / gap * 1.4); b = b + s - 2. * b * s; }
  vec3 c = mix(one, two, b); float d = sd(word, p + push * amp);
  c = mix(c, line_, cover(d - 26., px * 2.)); vec4 k = inks(word_ink, p + push * amp); vec4 still = inks(word_ink, p); c = mix(c, face, cover(k.r, px * 2.)); c = mix(c, second, cover(still.g, px * 1.5));
  return vec4(c, 1.);
}
