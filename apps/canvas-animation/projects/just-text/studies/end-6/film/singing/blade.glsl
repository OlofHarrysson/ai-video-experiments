// A sword goes into a head at the mouth, is pulled out again, and the cut it leaves opens. src: the head shut, cut: the head with the hole in it, open_: how far from the line the hole shows;
// a slit runs from left to right along the line; tip: how far the blade is in.
uniform sampler2D src, cut; uniform float line, open_, left, right, slit, tip, wide; uniform vec3 light_, steel, lip;
vec4 picture(vec2 p) {
  float y = p.y - line;
  vec4 c = mix(pic(src, p), pic(cut, p), cover(abs(y) - open_, px) * step(.5, open_));
  float t = clamp((p.x - left) / max(right - left, 1.), 0., 1.);
  c = mix(c, vec4(light_, 1.), cover(max(abs(y) - slit * pow(4. * t * (1. - t), .35), max(left - p.x, p.x - right)), px) * step(.5, slit));
  float in_ = clamp((tip - p.x) / 520., 0., 1.), half_ = wide * (1. - (1. - in_) * (1. - in_));
  float d = max(abs(y) - half_, p.x - tip);
  c = mix(c, vec4(lip, 1.), cover(d, px)); return mix(c, vec4(steel, 1.), cover(max(d, y - half_ + 15.), px));
}
