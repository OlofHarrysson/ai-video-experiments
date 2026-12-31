// EVERYTHING holds all that was said, one phrase in each letter, and loses it from the end; what is left swells.
uniform sampler2D all_, w0, w1, w2, w3, w4, w5, w6, w7, w8, w9; uniform usampler2D all__cell;
uniform float g; uniform float left_[10], right_[10], from[10], to[10]; uniform int n;
float inside(int k, vec2 q) { return k == 0 ? sd(w0, q) : k == 1 ? sd(w1, q) : k == 2 ? sd(w2, q) : k == 3 ? sd(w3, q) : k == 4 ? sd(w4, q) : k == 5 ? sd(w5, q) : k == 6 ? sd(w6, q) : k == 7 ? sd(w7, q) : k == 8 ? sd(w8, q) : sd(w9, q); }
vec4 picture(vec2 p) {
  vec3 c;
    int k = 0; for (int i = 0; i < n; i++) if (p.x >= from[i]) k = i;
    float sx = (to[k] - from[k]) / (right_[k] - left_[k]); vec2 q = vec2(left_[k] + (p.x - from[k]) / sx, p.y / (1. - (g < .5 ? .30 : g < 1.5 ? .12 : .035) * (.5 + .5 * sin(float(k) * 2.6 + g * 1.9))));
    q.x += 7. * sin(p.y / 130. + g * .4 + float(k));
    float d = letter(all__cell, q) == k ? sd(all_, q) : 30.;
    vec3 A[10] = vec3[10](PINK, ORANGE, YELLOW, VIOLET, ACID, YELLOW, CYAN, ORANGE, hex(0x00D98B), CREAM), B[10] = vec3[10](ACID, TURQ, VIOLET, YELLOW, BLACK, RED, RED, ULTRA, hex(0x8A0050), RED);
    float mid = (from[k] + to[k]) * .5, wide = to[k] - from[k];
    // the old word stands on its side in the letter, and climbs
    float rows = max(1., floor(wide / 330.)), z = wide / rows / 1440. * 1.02, lane = floor((p.x - from[k]) / wide * rows), at = from[k] + (lane + .5) * wide / rows;
    vec2 u = vec2(p.y + (mod(float(k) + lane, 2.) * 2. - 1.) * g * 12., at - p.x) / z; u.x = mod(u.x + 1280., 2560.) - 1280.;
    float e = inside(k, u) * z;
    vec3 fill = lay(B[k], A[k], edge(e)); 
    float D1 = d * sqrt(max(sx, 1.)); c = lay(NIGHT, k % 2 == 0 ? ULTRA : hex(0xFF1E8C), stripes(D1 / 46. - g * .08, .42) * step(16., D1) * float(letter(all__cell, q) == k));
    c = lay(c, NIGHT, edge(d - 18.)); c = lay(c, A[k], edge(d)); c = lay(c, fill, edge(d + 16.));
    c = lay(c, NIGHT, edge(abs(d + 12.) - 4.));
  return vec4(c, 1.);
}
