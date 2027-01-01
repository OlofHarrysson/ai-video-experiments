// Nerve cells. way: how far a place is along the branches from the letters (r) and from the cell body in the H (g), 1 inside the letters (b). grown: how far the fine
// branches have come; fired: how far the sparks have run. over: the same cells strangled by roots; choke: how far the roots have come out of the cell body.
uniform sampler2D src, way, over, wayOver; uniform float grown, choke, seed, zoom, rot; uniform vec3 fired, spark; uniform vec2 pivot;
vec4 picture(vec2 p) {
  vec2 q = pivot + turn(-rot) * (p - pivot) / zoom, b = boil(q, seed); vec3 o = drawing(src, b), w = texture(way, b / D + .5).rgb; float l = luma(o);
  float d = w.r - grown, show = mix(smoothstep(26., -26., d), 1., smoothstep(.4, .7, w.b)); o *= show;
  o += l * spark * 5. * exp(-abs(d) / 30.) * (1. - w.b) * smoothstep(40., 0., d);                                  // the growing ends are hot
  if (choke > 0.) {
    float r = texture(wayOver, b / D + .5).g + 90. * noise(b * .012) - choke, in_ = smoothstep(14., -14., r); vec3 x = drawing(over, b);
    o = mix(o * mix(1., .35, smoothstep(150., 0., r) * (1. - in_)), x, in_); o += luma(x) * spark * 2.6 * exp(-abs(r) / 26.);   // they throw a shadow ahead of them
    l = luma(o);
  }
  for (int k = 0; k < 3; k++) if (fired[k] > 0.) { float r = w.g - fired[k]; o += (l * 1.15 + l * l * 2.) * spark * (r > 0. ? exp(-r / 14.) : exp(r / 210.)) * 3.2 * show * exp(-fired[k] / 2600.); }
  return vec4(o, 1.);
}
