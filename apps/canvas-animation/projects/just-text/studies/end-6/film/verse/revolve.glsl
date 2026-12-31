// A thick card that is hit on its edge and spins round its upright axis. The back carries the same word seen from behind, except that one letter is put right again.
uniform sampler2D word; uniform float a, far, thick; uniform vec2 half_, size; uniform vec4 fix_;  // fix_: left, right and middle of the letter to put right, 1 if wanted
uniform vec3 ground, face1, ink1, face2, ink2, edge, shade, red; uniform vec4 ball;  // ball: x, y, r, 1 if it is behind the card
float at(vec2 q) { return sd(word, q / size) * min(size.x, size.y); }
vec4 picture(vec2 p) {
  float c = cos(a), s = sin(a); vec3 o = vec3(0, 0, -far), d = normalize(vec3(p, far));
  mat3 r = mat3(c, 0, s, 0, 1, 0, -s, 0, c); o = r * o; d = r * d;  // into the card's own space
  vec3 h = vec3(half_, thick), m = 1. / d, k = abs(m) * h, n = -m * o, t1 = n - k, t2 = n + k;
  float tn = max(max(t1.x, t1.y), t1.z), tf = min(min(t2.x, t2.y), t2.z);
  if (tn > tf) return vec4(lay(ground, red, ball.w * cover(length(p - ball.xy) - ball.z, px)), 1.);
  vec3 q = o + d * tn; float f = px * (tn / far) / max(abs(d.z), .06);
  if (t1.z == tn) { bool back = d.z < 0.; vec2 u = q.xy;
    if (back && fix_.w > 0. && u.x > fix_.x && u.x < fix_.y) u.x = 2. * fix_.z - u.x;
    vec3 x = lay(back ? face2 : face1, back ? ink2 : ink1, cover(at(u), max(f, px))); return vec4(x, 1.); }
  return vec4(t1.x == tn ? edge : shade, 1.);
}
