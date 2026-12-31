// The upper lid of an eye comes down column by column until its edge lies on the lettering that is the lower lid (shut = 1), or goes up a little further (below 0).
// upper: lid, lashes and skin over the eye, see-through under the lid; above: what is over the frame; under: the rest of the picture.
uniform sampler2D upper, above, under; uniform float shut;
vec4 picture(vec2 p) {
  float u = clamp(1. - pow(abs(p.x) / 1272., 2.1), 0., 1.);
  vec2 q = vec2(p.x, p.y - shut * (475. + 78.) * u); vec4 c = q.y < -719. ? pic(above, q + vec2(0., 1440.)) : pic(upper, q);
  return c + pic(under, p) * (1. - c.a);
}
