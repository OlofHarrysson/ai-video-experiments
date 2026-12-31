// The button in the middle of ABORT: rings run out of it through the letters, a siren beam turns and swaps the inks.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform vec3 button; uniform float shock, down, beam, wide, gap, run, force; uniform vec2 size; uniform float flash;
vec4 picture(vec2 p) {
  vec2 v = p - button.xy; float r = length(v), f = px * 1.3;
  float wave = force * exp(-pow((r - shock) / 150., 2.));                 // the blow pushes everything outwards as it passes
  vec2 q = p - normalize(v + 1e-3) * wave * smoothstep(button.z, button.z * 1.2, r);
  vec4 k = fiti(word_ink, word_box, q, vec2(0), size);
  float B0 = button.z, a = atan(v.y, v.x) - beam, s = abs(mod(a + PI / 2., PI) - PI / 2.) - wide; bool lit = s < 0. && r > button.z * 1.07;
  float t = (length(p - button.xy) - wave) / gap - run, ring = stripe(t, px * 1.5 / gap);
  vec3 g = lit ? mix(W, R, ring) : mix(K, R, ring), ink = lit ? K : W;
  vec3 c = g; float d = fitd(word, word_box, q, vec2(0), size);
  if (r > button.z * 1.07) { c = mix(c, lit ? W : K, cover(d - 26., f)); c = mix(c, ink, cover(max(min(k.x, k.y), B0 * 1.09 - length(q - button.xy)), f)); }
  float B = button.z;                                                     // the button: a collar, a side, a top that travels
  float up = 1. - down; vec2 lift = vec2(0, -up * .16 * B); float T = B * (.80 + .04 * up);
  c = mix(c, K, cover(r - B * 1.08, f)); c = mix(c, W, cover(r - B * 1.045, f)); c = mix(c, K, cover(r - B * .97, f));
  float seg = max(abs(v.x) - T, max(v.y, lift.y - v.y)), side = min(min(r, length(v - lift)) - T, seg);
  c = mix(c, mix(R, W, stripe(v.x / 52., px * 1.5 / 52.)), cover(side, f));
  float top = length(v - lift) - T; c = mix(c, K, cover(top - 14., f)); c = mix(c, flash > .5 ? W : R, cover(top, f));
  float w = stripe(length(v - lift) / 86. - run, px * 1.5 / 86.); c = mix(c, W, w * cover(top + 12., f) * down * step(flash, .5) * step(T * .30, length(v - lift)));
  return vec4(c, 1.);
}
