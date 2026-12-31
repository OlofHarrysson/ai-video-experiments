// THIS ISN'T ME: teeth clenched on the lower lip; nothing in this row ever moves. TALKING gets out below, here as teeth that come loose one by one.
uniform sampler2D up, up_ink, down, down_ink, below; uniform usampler2D down_cell; uniform float rattle, drop[7], run; uniform vec3 tooth, gum, gum2, ink_;
vec3 paint(vec3 c, float t, float g, float y, float w) {
  c = lay(c, ink_, soft(min(t, g) - 22., w));
  vec3 a = lay(tooth, mix(tooth, gum, .55), soft(abs(t + 24.) - 4., w)); a = lay(a, mix(tooth, gum, .25), step(t, -30.) * stripes(y / 30., .16));
  vec3 b = lay(gum, gum2, stripes(g / 26., .34) * step(g, -12.));
  c = lay(c, a, soft(t, w)); return lay(c, b, soft(g, w));
}
vec4 picture(vec2 p) {
  vec3 c = pic(below, p).rgb;
  if (rattle > 0.) {
    float s = .90; vec2 q = vec2(p.x, (p.y + 78.) / s - 116.); float t = 1e4;
    for (int n = 0; n < 7; n++) { vec2 z = q - vec2(0., drop[n]); float e = inks(down_ink, z).r; t = min(t, letter(down_cell, z) == n ? e : max(e, 23.)); }
    c = paint(c, t, inks(down_ink, q).g, q.y, px / s); if (q.y > 660.) c = gum;
  }
  float s = .66; vec2 q = vec2(p.x, (p.y + 116.) / s + 264.); vec4 i = inks(up_ink, q);
  if (p.y < -90.) { c = p.y < -160. ? ink_ : c; }
  c = paint(c, i.r, i.g, q.y, px / s); if (q.y < -570.) c = gum;
  // the lip they bite on
  float x = abs(fract(p.x / 256. + .5) - .5) * 2., top = -150. + 34. * x * x, foot = -58. - 10. * x; float d = max(top - p.y, p.y - foot);
  c = lay(c, ink_, soft(d - 13., px)); c = lay(c, lay(gum, gum2, soft(abs(p.y - mix(top, foot, .5)) - 6., px)), soft(d, px));
  return vec4(c, 1.);
}
