// A blow: rings run off the word and one hard wave travels out through them. The letters crack along their own contour while it passes.
uniform sampler2D word, word_ink; uniform vec2 size, at; uniform float front, amp, gap, run, crack; uniform vec3 ball, face, dot_, one, two;
vec4 picture(vec2 p) {
  vec2 q = (p - at) / size; float k = min(size.x, size.y), d = sd(word, q) * k;
  float push = amp * exp(-pow((d - front) / 150., 2.));
  float t = (d + push) / gap - run; vec3 c = mix(one, two, stripe(t, .5, px * 1.6 / gap * (1. + amp / 150.)));
  c = lay(c, two, cover(d - 20., px));
  c = inked(c, word_ink, q, px / k, face, dot_);
  if (crack > 0.) c = lay(c, two, cover(d + 6., px) * stripe(-d / 34. + run, .5 * crack, px / 34.) * step(.5, crack));
  if (ball.z > 0.) c = lay(lay(c, two, cover(length(p - ball.xy) - ball.z - 40., px)), dot_, cover(length(p - ball.xy) - ball.z, px));
  return vec4(c, 1.);
}
