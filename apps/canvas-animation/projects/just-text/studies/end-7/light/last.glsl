// The picture, what the ones before it left on the glass, and the typed line: the sentence that is being said, and the one before it, paler, above.
uniform sampler2D src, before, typed, said; uniform float stay, chars, wide_, left_, half_, base, cursor, line_, old_; uniform vec3 stain;
float letters(sampler2D t, vec2 q) { return cover(sd(t, q), px) * step(abs(q.y), 60.); }
vec4 picture(vec2 p) {
  vec3 o = pic(src, p).rgb, b = pic(before, p).rgb; float red = smoothstep(.25, .6, o.r - max(o.g, o.b) * 1.6);
  o += stay * stain * dot(b, vec3(.3, .5, .2)) * 1.4 * (1. - red) * (1. - .8 * clamp(max(o.r, max(o.g, o.b)), 0., 1.));   // only where it is dark, and never on the full stop
  if (line_ > 0.) {
    vec2 q = p - vec2(0., base); float shade = length(vec2(max(abs(q.x) - half_, 0.) / 240., max(abs(q.y + 10.) - 20., 0.) / 120.)), end = left_ + chars * wide_; o *= 1. - .90 * line_ * exp(-shade * shade * 1.7);
    if (q.x < end) o += vec3(.95) * letters(typed, q);
    o += vec3(.95) * cursor * cover(max(abs(q.x - end - wide_ * .5) - wide_ * .40, abs(q.y + 1.) - 33.), px);
    o += vec3(.32) * old_ * letters(said, q + vec2(0., 82.));
  }
  return vec4(o, 1.);
}
