// Windows on top of a picture, the last one in front. rect: middle and half size; look: which picture is inside, turn, zoom of the inside, title colour.
uniform sampler2D under, s0, s1, s2, s3, s4, s5; uniform sampler2D t0, t1, t2, t3, t4, t5; uniform vec4 t0_box, t1_box, t2_box, t3_box, t4_box, t5_box; uniform vec4 rect[64], look[64]; uniform int n; uniform float bar, edge;
vec3 inside(int k, vec2 q) { return (k == 0 ? picm(s0, q) : k == 1 ? picm(s1, q) : k == 2 ? picm(s2, q) : k == 3 ? picm(s3, q) : k == 4 ? picm(s4, q) : picm(s5, q)).rgb; }
float one(sampler2D t, vec4 b, vec2 q, float h) { float w = min(h * (b.z - b.x) / (b.w - b.y) * 1.15, h * 7.); return fitd(t, b, q, vec2(w, 0), vec2(w, h)); }
float name(int k, vec2 q, float h) { return k == 0 ? one(t0, t0_box, q, h) : k == 1 ? one(t1, t1_box, q, h) : k == 2 ? one(t2, t2_box, q, h) : k == 3 ? one(t3, t3_box, q, h) : k == 4 ? one(t4, t4_box, q, h) : one(t5, t5_box, q, h); }
vec4 picture(vec2 p) {
  int hit = -1; float f = px * 1.2; vec3 c = pic(under, p).rgb;
  for (int i = n - 1; i >= 0; i--) {
    vec2 q = turn(-look[i].y) * (p - rect[i].xy), h = rect[i].zw; if (h.x < 1.) continue;
    float o = boxd(q, h);
    if (o > 0. && boxd(q - vec2(18, 22), h) > 0.) continue;
    if (o > 0.) { c = K; break; }
    float b = min(bar, h.y * .5), z = max(h.x / 1280., (h.y - .5 * b) / 720.);
    int t = int(look[i].w); vec3 head = t == 0 ? R : t == 1 ? W : K, mark = t == 1 ? K : W;
    vec2 u = q - vec2(h.x - b * .5 - edge, -h.y + b * .5 + edge);          // the closing cross
    if (q.y < -h.y + b + edge) {
      c = head; float x = max(min(abs(u.x - u.y), abs(u.x + u.y)) * .707 - b * .085, max(abs(u.x), abs(u.y)) - b * .27);
      c = mix(c, mark, cover(x, f));
      vec2 e = q - vec2(-h.x + b * .45, -h.y + edge + b * .5); float n_ = name(int(look[i].x), e, b * .36);
      if (n_ < 60. && e.x < b * 6. && e.x > 0.) c = mix(c, mark, cover(n_, f));
      else if (q.x < h.x - b * 1.35 && q.x > -h.x + b * .5) c = mix(c, mark, cover(abs(abs(q.y + h.y - edge - b * .5) - b * .16) - b * .045, f));
      if (q.y > -h.y + b) c = K;
    } else if (look[i].z < 0.) c = inside(int(look[i].x), (q - vec2(0, .5 * b)) / vec2(h.x / 1280., (h.y - .5 * b) / 720.));   // the whole picture, stretched
    else c = inside(int(look[i].x), (q - vec2(0, .5 * b)) / (z * look[i].z));
    c = mix(K, c, cover(o + edge, f)); break;
  }
  return vec4(c, 1.);
}
