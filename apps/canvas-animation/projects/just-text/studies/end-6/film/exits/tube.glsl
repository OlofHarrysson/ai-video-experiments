// An old screen that is switched off: the picture falls together into a line, the line into a dot.
uniform sampler2D src; uniform float high, wide; uniform vec3 glow_;
vec4 picture(vec2 p) {
  vec2 q = p / vec2(wide, high); float in_ = max((abs(q.x) - 1280.) * wide, (abs(q.y) - 720.) * high);
  vec3 c = high < .06 ? glow_ : pic(src, q).rgb; return vec4(lay(vec3(0.), c, cover(in_, px)), 1.);
}
