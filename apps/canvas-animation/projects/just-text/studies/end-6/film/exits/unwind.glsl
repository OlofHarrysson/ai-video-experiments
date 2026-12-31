// Letters made of striped tape. A reel runs along their tops and winds every stroke up from below; `gone` says when each place of the drawing is taken.
uniform sampler2D word_ink, gone; uniform float now, zoom; uniform vec4 reel; uniform float hub; uniform vec3 ground, one, two;   // reel: x, y, radius, how far it has turned
vec4 picture(vec2 p) {
  vec2 q = p / zoom; vec3 c = ground; vec4 i = inks(word_ink, q) * zoom;
  float there = cover((now - pic(gone, q).r) * 260., px * 2.);
  c = lay(c, one, cover(i.x, px * 1.2) * there); c = lay(c, two, cover(i.y, px * 1.2) * there);
  vec2 v = turn(reel.w) * (p - reel.xy); float r = length(v), t = r / 84. - atan(v.y, v.x) / TAU;
  if (reel.z > 0.) { c = lay(c, ground, cover(r - reel.z - 20., px)); c = lay(c, mix(two, one, stripe(t, px / 84. * 1.5)), cover(r - reel.z, px)); c = lay(c, ground, cover(r - hub, px)); }
  return vec4(c, 1.);
}
