// One picture inside the letters, another outside, and a rim between them of two inks.
uniform sampler2D word, in_, out_; uniform vec4 word_box; uniform float swell, rim; uniform vec2 size, at; uniform vec3 r1, r2;
vec4 picture(vec2 p) {
  float f = px * 1.2, d = fitd(word, word_box, (p - at) / swell, vec2(0), size) * swell;
  vec3 c = mix(pic(out_, p).rgb, r2, cover(d - rim, f)); c = mix(c, r1, cover(d - rim * .45, f));
  return vec4(mix(c, pic(in_, p).rgb, cover(d + rim * .3, f)), 1.);
}
