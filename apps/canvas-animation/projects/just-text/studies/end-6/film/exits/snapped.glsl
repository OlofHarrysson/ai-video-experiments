// A word hit so hard that it breaks: two halves on both sides of a jagged crack.
uniform sampler2D word; uniform vec4 word_box; uniform float open_, turn_, at; uniform vec2 size; uniform vec3 ground, face, lip;
float crack(float y) { float t = y / 210. + 40., i = floor(t), u = t - i; return at + mix(hash(vec2(i, 5.)) - .5, hash(vec2(i + 1., 5.)) - .5, u) * 300. - y * .16; }
vec4 picture(vec2 p) {
  vec3 c = ground;
  for (int s = -1; s <= 1; s += 2) {
    float S = float(s); vec2 h = vec2(at, 700.), q = turn(-S * turn_) * (p - vec2(S * open_, 0.) - h) + h; float e = (crack(q.y) - q.x) * S, d = fitd(word, word_box, q, vec2(0.), size);
    vec2 z = q - vec2(S * 46., -20.); float e2 = (crack(z.y) - z.x) * S, d2 = fitd(word, word_box, z, vec2(0.), size);
    c = lay(c, lip, cover(max(d2, e2), px * 1.2) * step(1., open_)); c = lay(c, face, cover(max(d, e), px * 1.2));
  }
  return vec4(c, 1.);
}
