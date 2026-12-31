// A picture cut in tiles that were put back wrongly: turned, mirrored, in each other's place. wrong 0 to 1.
uniform sampler2D src; uniform vec2 grid; uniform float wrong, seed, line_; uniform vec3 joint;
vec4 picture(vec2 p) {
  vec2 cell = D / grid, u = p / cell + .5 * grid, id = floor(u), v = (fract(u) - .5);
  float r = hash(id + seed); vec2 e = .5 - abs(v);
  if (r < wrong) { float k = floor(hash(id + seed + 5.) * 4.); v = k < 1. ? -v : k < 2. ? vec2(-v.x, v.y) : k < 3. ? vec2(v.x, -v.y) : turn(PI / 2.) * v;
    id += floor(hash2(id + seed * 3.) * 3.) - 1.; id = clamp(id, vec2(0.), grid - 1.); }
  vec3 c = pic(src, (id + v + .5 - .5 * grid) * cell).rgb;
  return vec4(mix(c, joint, cover(min(e.x * cell.x, e.y * cell.y) - line_, px)), 1.);
}
