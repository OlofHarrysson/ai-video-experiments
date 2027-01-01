// The sheet of black paper everything is drawn on: what was there before is wiped out but can still be seen, the tooth of the paper, the folds round the pin, and the
// typed line: the sentence that is being said, and the one before it, paler, above. folds: real crumpled paper; leans: which way it leans; pin: where its folds meet, in its own picture, and its scale; buckle: x, y of the pin here and how much the paper is crumpled.
uniform sampler2D src, before, typed, said, folds, leans; uniform float ghost, smear, chars, wide_, left_, base, cursor, line_, old_, seed, lit, half_, lean; uniform vec3 dust, buckle, pin;
vec2 there(vec2 p) { return pin.xy + turn(lean) * (p - buckle.xy) * pin.z; }
float letters(sampler2D t, vec2 q) { return cover(sd(t, q), px) * step(abs(q.y), 60.); }
vec4 picture(vec2 p) {
  vec2 s = p; float fold = 0., k = buckle.z, off = smoothstep(50., 260., length(p - buckle.xy));
  if (k > 0.) { fold = luma(picm(folds, there(p)).rgb); s += picm(leans, there(p)).xy * 30. * min(k, 1.5) * off; }
  float relief = mix(1., .34 + 1.5 * (1. - exp(-fold * 17.)), min(k, 1.) * off);                                                      // the light on the drawing follows the folds of the sheet
  vec3 o = pic(src, s).rgb * lit * relief, b = vec3(0.);
  if (ghost > 0.) { vec2 w = vec2(1., .16) * smear * (.6 + .8 * noise(p * vec2(.0012, .012) + seed)); for (int k = 0; k < 9; k++) b += pic(before, s + w * (float(k) / 8. - .5)).rgb / 9.;
    float wipe = .45 + .75 * noise(vec2(p.x * .002, p.y * .03) + 7.); o += luma(b) * dust * ghost * wipe * (1. - clamp(luma(o) * 5., 0., 1.)); }
  vec2 c = floor(p / 2.2); float tooth = .5 * hash(c) + .5 * noise(p * .32); o *= .80 + .42 * tooth; o += dust * .0075 * tooth * tooth * (1. - .5 * length(p / D));
  o += dust * fold * k * 1.5 * (.55 + .6 * tooth) * exp(-luma(o) * 9.);                                            // and the bare paper catches it
  if (line_ > 0.) {
    vec2 q = s - vec2(0., base); float shade = length(vec2(max(abs(q.x) - half_, 0.) / 240., max(abs(q.y + 10.) - 20., 0.) / 120.)); o *= 1. - .90 * line_ * exp(-shade * shade * 1.7);
    float end = left_ + chars * wide_, ink = mix(1., clamp(.55 + fold * 14., 0., 1.25), min(k, 1.));
    if (q.x < end) o += vec3(.92) * ink * letters(typed, q);
    o += vec3(.92) * ink * cursor * cover(max(abs(q.x - end - wide_ * .5) - wide_ * .40, abs(q.y + 1.) - 33.), px);
    o += vec3(.30) * ink * old_ * letters(said, q + vec2(0., 82.));
  }
  return vec4(o, 1.);
}
