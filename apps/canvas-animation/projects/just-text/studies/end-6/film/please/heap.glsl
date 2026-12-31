// A heap of the pictures seen so far, as cards. card: x, y, turn, size; the last lies on top. sorted: every letter of `word` holds only one of the pictures, else card i shows kind[i].
uniform sampler2D w0, w1, w2, w3, w4, w5, w6; uniform vec4 card[60]; uniform float n, sorted, size, kind[60]; uniform vec3 rim; uniform usampler2D word_cell; uniform sampler2D word;
vec3 seen(int k, vec2 v) { return k == 0 ? pic(w0, v).rgb : k == 1 ? pic(w1, v).rgb : k == 2 ? pic(w2, v).rgb : k == 3 ? pic(w3, v).rgb : k == 4 ? pic(w4, v).rgb : k == 5 ? pic(w5, v).rgb : pic(w6, v).rgb; }
vec4 picture(vec2 p) {
  int own = min(letter(word_cell, p / size), 6); if (own < 0) own = 0;
  for (int i = int(n) - 1; i >= 0; i--) {
    vec4 k = card[i]; vec2 q = turn(-k.z) * (p - k.xy) / k.w, a = abs(q) - vec2(1290., 730.); float d = max(a.x, a.y) * k.w;
    if (d > 0.) continue;
    int w = sorted > .5 ? own : int(kind[i] + .5); float e = px / k.w * .25; vec3 c = (seen(w, q + vec2(e, e)) + seen(w, q + vec2(-e, e)) + seen(w, q + vec2(e, -e)) + seen(w, q - vec2(e, e))) * .25;
    return vec4(mix(rim, c, cover(d + 11., px * 1.3)), 1.);
  }
  return vec4(0.);
}
