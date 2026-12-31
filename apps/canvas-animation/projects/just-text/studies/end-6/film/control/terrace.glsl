// A word of nested parts, each lifted out of the board like the floors of a model; seen from far away, without perspective.
uniform sampler2D word; uniform sampler2D word_ink; uniform usampler2D word_cell;
uniform float lift[16]; uniform vec2 off[16];                  // of every part: height above the board, slip along it
uniform float yaw, pitch, scale, spin, run, unit, bands; uniform vec2 at; uniform vec3 one, two, wall1, wall2, ground, rule;
float top_(vec2 q, out float h, out int id) {
  float z = 0.; h = sd(word, q); id = -1;
  if (h < 0.) { id = letter(word_cell, q); return lift[id & 15]; }
  return 0.;
}
vec4 picture(vec2 p) {
  p = turn(-spin) * (p - at) / scale; float f = px / scale;
  float cy = cos(yaw), sy = sin(yaw), cp = cos(pitch), sp = sin(pitch);
  vec3 X = vec3(cy, 0, -sy), Y = vec3(sy * sp, cp, cy * sp), Z = normalize(cross(X, Y));
  float hi = 0.; for (int i = 0; i < 16; i++) hi = max(hi, lift[i]);
  vec3 o = X * p.x + Y * p.y; o -= Z * ((o.z + hi + 1.) / Z.z);   // start on the highest floor
  float t = 0., s = max(length(Z.xy), 1e-4), h; int id; vec3 c;
  for (int i = 0; i < 220; i++) {
    vec3 x = o + Z * t; float z = -top_(x.xy, h, id);
    if (x.z > z + 1.) {                                          // a wall
      vec2 g = slope(word, x.xy); float b = step(.5, fract(-x.z / bands)); vec3 w = abs(g.x) > abs(g.y) ? wall1 : wall2;
      return vec4(mix(w, vec3(0), b * .999 * step(1., bands)), 1.);
    }
    float next = t + max(abs(h) * .8, .6) / s, down = (z - o.z) / Z.z;
    if (down <= next) {
      vec2 q = (o + Z * down).xy; float z2 = -top_(q, h, id);
      if (abs(z2 - z) > 1.) { t = max(down, t + .5); continue; }
      if (id < 0) { c = mix(ground, rule, max(.5 * grid(q + vec2(run, 0), unit, .8, f), grid(q + vec2(run, 0), unit * 4., 3., f))); return vec4(c, 1.); }
      vec2 k = inks(word_ink, q).xy; c = mix(vec3(0), one, cover(k.x, f)); return vec4(mix(c, two, cover(k.y, f)), 1.);
    }
    t = next;
  }
  return vec4(vec3(0), 1.);
}
