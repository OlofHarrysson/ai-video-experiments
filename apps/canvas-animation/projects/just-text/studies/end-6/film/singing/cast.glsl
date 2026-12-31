// The shadow of a post, thrown towards us: half_ is half its width at the foot and at the lower edge of the frame.
uniform sampler2D src; uniform vec2 foot, half_; uniform vec3 one;
vec4 picture(vec2 p) {
  float t = (p.y - foot.y) / (720. - foot.y), d = abs(p.x - foot.x) - mix(half_.x, half_.y, t);
  return mix(pic(src, p), vec4(one, 1.), p.y > foot.y ? edge(d) : 0.);
}
