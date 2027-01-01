// Something alive grows over the screen and through its letters, over some of their lines and under others. way: 1 where it is solid (r), and how far a place of it is from the core, along its own lines (g). grown: how far it has come; writhe: how much its ends move.
uniform sampler2D ground, src, way; uniform float grown, seed, writhe; uniform vec2 core; uniform vec3 spark;
float there(vec2 q) { vec2 w = pic(way, q).xy; return w.x * smoothstep(12., -12., w.y + 80. * (noise(q * .012) - .5) - grown); }
vec4 picture(vec2 p) {
  vec2 q = p + writhe * smoothstep(260., 1200., length(p - core)) * (vec2(noise(p * .0045 + seed * 1.7), noise(p * .0045 + seed * 2.3 + 40.)) - .5);
  float on = there(q), dark = 0.; for (int k = 0; k < 8; k++) dark += there(q - vec2(9., 15.) * (1. + .5 * float(k / 4)) + 11. * vec2(cos(float(k) * 1.571), sin(float(k) * 1.571))) / 8.;
  vec3 c = pic(src, q).rgb, g = pic(ground, p).rgb; float r = pic(way, q).y + 80. * (noise(q * .012) - .5) - grown;
  vec3 o = mix(g * (1. - .82 * dark), c * (1. + .5 * clamp(luma(g) * 3., 0., 1.)), on);                                                  // its shadow on the glass, and the light of the letters under it
  float over = smoothstep(.44, .54, noise(p * .0056 + 8.3)) * smoothstep(300., 560., length(p - core)) * smoothstep(.12, .5, luma(g)); o = mix(o, max(o * .35, g), over * on);   // here the letter lies in front
  return vec4(o + luma(c) * spark * 4.5 * exp(-abs(r) / 34.) * pic(way, q).x, 1.);                                                      // the growing ends are hot
}
