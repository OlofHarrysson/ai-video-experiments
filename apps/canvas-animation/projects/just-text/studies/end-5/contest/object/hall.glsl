// A corridor whose four walls are the word in relief; at its end a door of light in the shape of the next word.
uniform sampler2D next; uniform vec3 one, two, three, four; uniform float half_x, half_y, end_, sunk, run, lamp;
float skip(vec2 x) { return 0.; }
float lift(int k, vec2 c) { return sunk * (.25 + .75 * hash(vec2(float(k) + c.x * 9., c.y + 3.))) ; }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); highest = sunk;
  // which wall
  vec3 a = vec3((sign(d.x) * half_x - o.x) / d.x, (sign(d.y) * half_y - o.y) / d.y, (end_ - o.z) / d.z);
  float reach = d.z > 0. ? a.z : FAR; Hit best; best.t = FAR; int w = -1;
  for (int k = 0; k < 2; k++) {
    // wall coordinates: u along the corridor, v across it, height towards the middle
    vec3 oo, dd; float half_ = k == 0 ? half_x : half_y, s = k == 0 ? sign(d.x) : sign(d.y);
    if (k == 0) { oo = vec3(o.z * s * -1., o.y, s * o.x - half_x); dd = vec3(d.z * s * -1., d.y, s * d.x); }
    else { oo = vec3(o.z, o.x * s, s * o.y - half_y); dd = vec3(d.z, d.x * s, s * d.y); }
    oo.xy = oo.xy / 1.; Hit h = relief(oo, dd, 0., min(reach, best.t), 110);
    vec3 q = o + d * h.t; if (h.t < best.t && abs(q.x) < half_x + 2. && abs(q.y) < half_y + 2.) { best = h; w = k; }
  }
  vec3 light;
  if (best.t > reach) { if (reach > 1e8) return vec4(0, 0, 0, 1);
    vec3 q = o + d * reach; float h = sd(next, q.xy * 1.); return vec4(h < 0. ? one : h < 26. ? four : fract(h / 90. - run) < .5 ? two : four, 1); }
  vec3 q = o + d * best.t; float z = (end_ - q.z);
  bool face = best.n.z != 0. && best.id >= 0, ground = best.n.z != 0. && best.id < 0;
  float ring = fract(q.z / 1500. - run), hot = step(ring, .34);
  vec3 c = face ? (w == 0 ? two : three) : ground ? four : mix(four, one, step(0., best.n.x * (w == 0 ? -sign(d.x) : 1.)));
  if (face && hot > .5) c = one;
  return vec4(c, 1);
}
