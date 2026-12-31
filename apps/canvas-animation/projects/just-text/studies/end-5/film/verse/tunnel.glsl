// The word waves and goes; every place it has been stays behind as a bigger copy, so the farewell becomes a tunnel.
uniform sampler2D word, word_ink; uniform float gone, zoom, ratio, count, flap; uniform vec2 mid, to; uniform vec3 face, dot_; uniform vec3 trail[4];
vec2 wave(vec2 q, float i) { return q + vec2(18. * sin(q.y / 160. - i * .2), flap * sin(q.x / 330. - i * .23)) ; }
vec4 picture(vec2 p) {
  vec2 q = wave((p - to) / zoom + mid, -gone); float f = px / zoom; vec4 k = pair(word_ink, q);
  float a = max(cover(k.r, f), cover(k.g, f)); vec3 c = inked(trail[3], word_ink, q, f, face, dot_) * 1.;
  if (a > .996) return vec4(c, 1.);
  vec3 o = trail[3]; float got = 0.; vec3 sum = vec3(0.);
  for (int i = 0; i < int(count); i++) {
    float z = zoom * pow(ratio, float(i)); q = wave((p - to) / z + mid, float(i) - gone);
    float v = cover(sd(word, q) - (i == 0 ? 16. / zoom * .5 : 0.), px / z) * (1. - got); sum += trail[int(mod(float(i) - gone + 400., 4.))] * v; got += v; if (got > .996) break;
  }
  o = sum + o * (1. - got);
  return vec4(lay(lay(o, face, cover(k.r, f)), dot_, cover(k.g, f)), 1.);
}
