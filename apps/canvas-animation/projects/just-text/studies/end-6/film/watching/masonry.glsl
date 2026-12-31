// A wall of small bricks inside a box. box: left, top, right, bottom; size: a brick with its joint; joint: how wide that is.
uniform sampler2D src; uniform vec4 box; uniform vec2 size; uniform float joint; uniform vec3 one, two;
vec4 picture(vec2 p) {
  vec2 e = max(box.xy - p, p - box.zw), q = p - box.xy; float row = floor(q.y / size.y); q.x += .5 * size.x * mod(row, 2.);
  vec2 m = abs(mod(q, size) - .5 * size) - .5 * (size - joint);
  return mix(pic(src, p), vec4(mix(two, one, cover(max(m.x, m.y), px)), 1.), cover(max(e.x, e.y), px));
}
