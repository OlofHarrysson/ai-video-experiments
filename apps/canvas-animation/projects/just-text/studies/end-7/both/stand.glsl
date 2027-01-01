// A drawing without its paper, standing in front of the screen. way: 1 where it is solid. at: x, y here; from: x, y of the same point in the drawing; zoom; seam: how bright the line of light is that it has just been, and how long.
uniform sampler2D ground, src, way; uniform vec2 at, from, seam; uniform float zoom, seed, lit; uniform vec3 hot;
float there(vec2 p) { vec2 q = from + (p - at) / zoom; return pic(way, q).x * step(max(abs(q.x) - 1276., abs(q.y) - 716.), 0.); }
vec4 picture(vec2 p) {
  vec2 q = from + (p - at) / zoom; float on = there(p), dark = 0.; for (int k = 0; k < 12; k++) { float a = float(k) * 2.4, r = 16. + 9. * float(k); dark += there(p - vec2(10., 18.) + r * vec2(cos(a), sin(a)) * .5) / 12.; }
  vec2 e = max(abs(q) - .5 * D + 3., 0.); vec3 c = pic(src, boil(q, seed)).rgb * lit, g = pic(ground, p).rgb;
  vec3 o = mix(g * (1. - .90 * dark), c, on); vec2 v = p - at;
  if (seam.x > 0.) { float d = length(vec2(max(abs(v.x) - seam.y, 0.), v.y)); o += seam.x * (vec3(1.) * 1.6 * cover(d - 5., px * 2.) + hot * (.9 * exp(-d / 26.) + .22 * exp(-d / 150.))); }   // the I, squeezed to a line, as an old screen goes out
  return vec4(o, 1.);
}
