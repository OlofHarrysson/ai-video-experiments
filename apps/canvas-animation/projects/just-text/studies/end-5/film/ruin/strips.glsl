// The same question in another hand on every strip.
uniform sampler2D a, b, c, d; uniform float count, seed, slip; uniform vec3 ink_[4], paper[4];
vec4 picture(vec2 p) {
  float h = 1440. / count, i = floor((p.y + 720.) / h), y = p.y; int k = int(mod(i * 3. + seed + floor(i / 4.), 4.));
  vec2 q = vec2(p.x + slip * (hash(vec2(i, seed)) - .5) * 2., y);
  float s = k == 0 ? sd(a, q) : k == 1 ? sd(b, q) : k == 2 ? sd(c, q) : sd(d, q);
  vec3 o = mix(paper[k], ink_[k], cover(s, px * 1.4));
  return vec4(o, 1.);
}
