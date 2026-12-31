// Printing plates, like paint.glsl, with the drawing shifted sideways so that two of its letters stand where they stand in all the others.
// off: how far the middle of the H and the middle of the I are from their places at -320 and 320; the edges of the picture stay where they are.
uniform sampler2D src; uniform vec2 off; uniform vec3 k_, w_, r_, g_, b_;
vec4 picture(vec2 p) {
  float e = p.x < -320. ? off.x * smoothstep(-1280., -320., p.x) : p.x < 320. ? mix(off.x, off.y, smoothstep(-320., 320., p.x)) : off.y * smoothstep(1280., 320., p.x);
  vec4 c = pic(src, p + vec2(e, 0.)); float w = min(c.r, min(c.g, c.b)); vec3 q = c.rgb - w;
  float k = max(0., 1. - w - q.r - q.g - q.b);
  return vec4(k_ * k + w_ * w + r_ * q.r + g_ * q.g + b_ * q.b, 1.);
}
