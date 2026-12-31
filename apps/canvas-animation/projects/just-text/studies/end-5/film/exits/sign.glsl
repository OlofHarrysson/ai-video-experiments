// A STOP sign that comes up out of a picture. big: its half height; the tail of its edges stays behind it.
uniform sampler2D word, src; uniform vec4 word_box; uniform float big, echo; uniform vec2 at;
vec4 picture(vec2 p) {
  float f = px * 1.2; vec2 v = p - at; float o = oct(v) - big; vec3 c = pic(src, p).rgb;
  c = mix(c, K, cover(o - big * .03, f)); c = mix(c, W, cover(o, f)); c = mix(c, R, cover(o + big * .055, f));
  float d = fitd(word, word_box, v, vec2(0), vec2(.86, .46) * big);
  if (echo > 0. && d > 0.) { float t = d / 44., i = floor(t); int k = int(mod(i, 3.)); c = k == 0 ? K : k == 1 ? R : W; }   // the last blow is heard round the letters
  return vec4(mix(c, W, cover(d, f)), 1.);
}
