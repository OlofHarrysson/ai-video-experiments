// A pitchd barrier that comes down round `hinge` in front of a word.
uniform sampler2D src;
uniform vec2 hinge; uniform float turn_, thick, pitch, rim; uniform vec3 one, two, line_;
vec4 picture(vec2 p) {
  vec2 q = turn(-turn_) * (p - hinge); float d = abs(q.y) - .5 * thick, u = q.x - q.y * .8;
  vec3 c = mix(pic(src, p).rgb, line_, cover(d - rim, px));
  float s = abs(fract(u / pitch) - .5) * pitch - .25 * pitch;
  return vec4(mix(c, mix(one, two, cover(s, px * 1.3)), cover(d, px)), 1.);
}
