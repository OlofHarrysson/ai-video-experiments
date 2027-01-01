// Pieces of the broken screen on their way past us; each still shows its part of the word. from: x, y, how wide the break was, seed; ages: how many frames ago it broke; pieces: how many of them.
uniform sampler2D src, screen; uniform vec4 from[8]; uniform float ages[8]; uniform int pieces; uniform vec3 edge;
const int T = 5;
float piece(vec2 p, vec2 v[4]) {                                                                                          // the distance to a splinter with four corners
  float d = dot(p - v[0], p - v[0]), s = 1.;
  for (int i = 0, j = 3; i < 4; j = i, i++) { vec2 e = v[j] - v[i], w = p - v[i], b = w - e * clamp(dot(w, e) / dot(e, e), 0., 1.); d = min(d, dot(b, b)); bvec3 c = bvec3(p.y >= v[i].y, p.y < v[j].y, e.x * w.y > e.y * w.x); if (all(c) || !any(c)) s = -s; }
  return s * sqrt(d);
}
vec2 dir(float a) { return vec2(cos(a), sin(a)); }
vec4 picture(vec2 p) {
  vec3 o = pic(src, p).rgb;
  for (int i = 0; i < 8; i++) {
    vec4 h = from[i]; if (ages[i] < 0. || h.z <= 0.) continue;
    for (int j = 0; j < pieces; j++) {
      float f = float(j) + h.w * 17., a = TAU * (float(j) + .6 * hash1(f)) / float(pieces), b = a + TAU / float(pieces) * (hash1(f + 2.) < .5 ? .16 + .14 * hash1(f + 1.) : .5 + .5 * hash1(f + 1.));
      vec2 v[4] = vec2[4](dir(a) * h.z * (.10 + .40 * hash1(f + 3.)), dir(a) * h.z * (.70 + .5 * hash1(f + 5.)), dir(b) * h.z * (.55 + .6 * hash1(f + 7.)), dir(b) * h.z * (.16 + .30 * hash1(f + 9.))), g = (v[0] + v[1] + v[2] + v[3]) * .25, way = normalize(g + .5 * h.z * (hash2(vec2(f, 2.)) - .5));
      float speed = h.z * (.22 + .75 * hash1(f + 11.)), spin = (hash1(f + 13.) - .5) * 1.1, flip = .35 + .9 * hash1(f + 15.), grow = .05 + .55 * pow(hash1(f + 17.), 3.), w = 0.; vec3 c = vec3(0.);
      for (int t = 0; t < T; t++) {
        float age = ages[i] + .20 + .045 * (float(t) + .5) / float(T), z = 1. + grow * age, sq = cos(flip * age), thin = max(abs(sq), .14); vec2 q = turn(-spin * age) * (p - h.xy - g - way * speed * age - vec2(0., 8. * age * age)) / z; q.x /= thin;
        vec2 u = g + q + 26. * (vec2(noise(q * .011 + f), noise(q * .011 + f + 40.)) - .5) + 7. * (vec2(noise(q * .06 + f), noise(q * .06 + f + 9.)) - .5); float d = piece(u, v) * z * thin, in_ = cover(d, px * 1.5);
        if (in_ > 0.) { vec3 s = pic(screen, h.xy + g + q).rgb * (.35 + 1.1 * abs(sq)) + edge * (.02 + .30 * pow(abs(sin(flip * age * 1.9 + f)), 12.)) * noise(q * .01 + f); s += (edge * .8 + .35) * (line(d + 2.5, 3.) + .30 * line(d + 10. + 8. * noise(q * .03 + f), 1.6)); c += s * in_; w += in_; }
      }
      if (w > 0.) o = mix(o, c / w, w / float(T));
    }
  }
  return vec4(o, 1.);
}
