// Printing plates: a picture drawn in pure black, white, #FF0000, #00FF00 and #0000FF gets five inks. Soft edges mix the two inks that meet there.
uniform sampler2D src; uniform vec3 k_, w_, r_, g_, b_;
vec4 picture(vec2 p) {
  vec4 c = pic(src, p); float w = min(c.r, min(c.g, c.b)); vec3 q = c.rgb - w;
  float k = max(0., 1. - w - q.r - q.g - q.b);
  return vec4(k_ * k + w_ * w + r_ * q.r + g_ * q.g + b_ * q.b, 1.);
}
