// THIS ISN'T ME hangs from the upper gum, TALKING stands in the lower one; the jaws meet, open and chatter. Another mouth waits in the throat.
uniform sampler2D up, up_ink, down, down_ink; uniform float gape, bend, run, tilt, twist; uniform vec2 slip; uniform usampler2D up_cell, down_cell; uniform float hop, hopseed;
uniform vec3 tooth1, tooth2, gum1, gum2, ink_, throat1, throat2; uniform sampler2D deep; uniform float deepsize; uniform vec2 upat, downat; uniform vec2 size;
vec4 jaw(sampler2D t, sampler2D k, usampler2D cells, vec2 q, vec3 tooth, vec3 gum, float s) {
  vec4 i = inks(k, q); 
  if (hop > 0.) { i.r = 1e4;                       // every tooth at its own height, whole even where it leaves its place
    for (int n = 0; n < 10; n++) { vec2 z = q + vec2(0., hop * (hash1(float(n) * 3.7 + hopseed) - .15) * s); float e = inks(k, z).r; i.r = min(i.r, letter(cells, z) == n ? e : max(e, 23.)); } }
  float d = min(i.r, i.g), w = px / size.y;
  vec3 c = ink_;
  vec3 a = tooth; a = lay(a, mix(tooth, gum, .55), soft(abs(i.r + 24.) - 4., w)); a = lay(a, mix(tooth, gum, .25), step(i.r, -28.) * stripes(q.y / 30. + run * .4, .16));
  vec3 b = gum; b = lay(b, gum2, stripes(i.g / 26. + run, .34) * step(i.g, -12.)); 
  c = lay(c, a, soft(i.r, w)); c = lay(c, b, soft(i.g, w));
  return vec4(c, soft(d - 22., w));
}
vec4 picture(vec2 p) {
  p = turn(tilt) * p; float x = p.x / 1280.; vec2 z = p; 
  float r = length(p * vec2(.62, 1.)), a = atan(p.y, p.x * .62);
  vec3 c = mix(throat1, throat2, band(log(max(r, 1.)) * 2.6 - run * .35 + twist * a / TAU, .5, px * (2.6 + twist / TAU) / max(r, 1.)));   // no seam where the angle starts again
  if (deepsize > 0.) { vec2 m = p / deepsize; vec2 e = abs(m) - .5 * D; float b = length(max(e + 200., 0.)) - 200.; c = lay(c, ink_, soft(b * deepsize - 16., px)); c = lay(c, pic(deep, m).rgb, soft(b * deepsize, px)); }
  vec2 u = vec2(p.x - slip.x, p.y + gape * .5 * (1. - bend * x * x)) / size, v = vec2(p.x + slip.x, p.y - gape * .5 * (1. - bend * x * x)) / size;
  vec4 A = jaw(up, up_ink, up_cell, u - upat, tooth1, gum1, 1.), B = jaw(down, down_ink, down_cell, v - downat, tooth2, gum1, -1.);
  c = lay(c, B.rgb, B.a); c = lay(c, A.rgb, A.a);
  if ((u - upat).y < -690.) c = gum1; if ((v - downat).y > 690.) c = gum1;
  return vec4(c, 1.);
}
