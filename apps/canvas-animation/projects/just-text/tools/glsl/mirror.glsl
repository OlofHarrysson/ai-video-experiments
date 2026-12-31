// A kaleidoscope: the picture folded into `blades` mirrored wedges.
uniform sampler2D src; uniform float blades, spin, zoom; uniform vec2 from;
vec4 picture(vec2 p) {
  float r = length(p), a = atan(p.y, p.x) + spin, w = PI / blades;
  a = abs(mod(a, 2. * w) - w);
  return picm(src, from + turn(spin * .5) * vec2(cos(a), sin(a)) * r / zoom);
}
