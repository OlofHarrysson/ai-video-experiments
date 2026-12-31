// The last lamp: a wedge of light over a dark word. Inside the light everything is the other way round.
uniform sampler2D word; uniform vec2 lamp; uniform float dir, wide, fall; uniform vec3 lit, night, faint, body;
vec4 picture(vec2 p) {
  vec2 v = p - lamp; float a = atan(v.y, v.x) - dir; a = atan(sin(a), cos(a));
  float l = length(v), e = (abs(a) - wide) * l, w = cover(sd(word, p), px * 1.4), in_ = cover(e, px * 1.5) * step(l, fall);
  float bulb = cover(l - 60., px);
  vec3 c = mix(mix(night, faint, w), mix(lit, body, w), in_);
  return vec4(mix(c, lit, bulb), 1.);
}
