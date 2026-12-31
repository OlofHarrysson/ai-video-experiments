// YOU is a balloon, blown up in our face; spikes from all sides point at it, until it bursts and what was inside comes out.
uniform sampler2D word, word_ink, inside_; uniform float size, tip, hole, run; uniform vec3 rubber, shine, dark, ground, ground2, spike1, spike2;
vec4 picture(vec2 p) {
  float r = length(p * vec2(.60, 1.)), a = atan(p.y, p.x * .60) / TAU + .5;
  vec2 q = p / size; if (hole > 0.) q *= 1. - .45 * hole / max(r, hole * .7) * .6;        // the torn rubber snaps back outwards
  float d = sd(word, q) * size; vec4 i = inks(word_ink, q) * size; float w = hole > 0. ? px * 1.5 : px;
  vec3 c = lay(ground, ground2, stripes(d / 58. - run, .5));
  c = lay(c, dark, soft(d - 22., w));
  vec3 b = lay(mix(rubber, spike1, .55), rubber, soft(d + 26., w)); b = lay(b, shine, soft(i.g, w)); c = lay(c, b, soft(d, w));
  if (hole > 0.) {                                                                           // a star with torn points
    float n = 11., k = a * n, t = abs(fract(k) - .5) * 2., far = hole * (.72 + .75 * t * (.6 + .8 * hash1(mod(floor(k + .5), n) + 3.)));
    float e = r - far; c = lay(c, dark, soft(e - 30., px * 2.)); c = lay(c, shine, soft(e - 18., px * 2.)); c = lay(c, pic(inside_, p).rgb, soft(e, px * 2.));
  }
  float n = 26., k = a * n + .5, id = mod(floor(k), n), x = abs(fract(k) - .5), at = tip + 90. * hash1(id + 9.); float wide = TAU * max(r, 1.) / n;
  float s = (x - .46 * (r - at) / 420.) * wide; s = max(s, (x - .46) * wide); s = max(s, at - r);
  c = lay(c, dark, soft(s - 9., px * 1.6)); c = lay(c, mod(id, 2.) < .5 ? spike1 : spike2, soft(s, px * 1.6));
  return vec4(c, 1.);
}
