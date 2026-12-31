// STOP. act 0 it stands in its own ripples, 1 it is a river and runs, 2 four rivers against each other while the full stop breeds, 3 the full stop has it all.
uniform sampler2D word, run, someone; uniform sampler2D word_ink, run_ink; uniform usampler2D word_cell; uniform float g, n, swell, slam, far, big; uniform int act; uniform vec3 dot_[7]; uniform float marks; uniform sampler2D next_;
// the river: the end of every STOP flows into the start of the next, 1059 higher
vec2 along(vec2 q, float by) { float m = floor((q.x + 1280.) / 2560.) + by; q -= m * vec2(2560., -1059.); float k = 1. - smoothstep(-1280., -760., q.x); q.y = 480. + (q.y - 480.) * mix(1., 1.206, k); return q; }
float stream(vec2 q) { return min(sd(run, along(q, 0.)), min(sd(run, along(q, 1.)), sd(run, along(q, -1.)))); }
vec3 river(vec2 q, vec3 under, vec3 a, vec3 b, float line) {
  vec2 u = along(q, 0.); vec4 w = inks(run_ink, u); vec3 c = lay(under, NIGHT, hard(stream(q) - line, 1. / max(fwidth(q.x) / px * 0. + length(vec2(dFdx(q.x), dFdy(q.x))) / px, 1e-3)));
  float k = px / max(length(vec2(dFdx(q.x), dFdy(q.x))), 1e-3); c = lay(c, a, hard(w.r, k)); return lay(c, b, hard(w.g, k)); }
vec4 picture(vec2 p) {
  vec3 c; vec2 o = p; float inside = 1e4; vec3 ball = YELLOW;
  for (int i = int(marks) - 1; i >= 0; i--) { float r = length(o - dot_[i].xy); if (r < dot_[i].z && inside > 0.) { inside = r - dot_[i].z; float f = -inside;
      ball = lay(YELLOW, i % 2 == 0 ? RED : NIGHT, stripes(f / 90. - g * .07, .35) * edge(28. - f)); } else if (inside > 0.) { inside = min(inside, r - dot_[i].z); o = drop(o, dot_[i].xy, dot_[i].z); } }
  if (act == 0) {
    float r = length(p - vec2(27., 0.));
    c = lay(TURQ, NIGHT, stripes((r - n * 18.) / 164., .15)); c = lay(c, CREAM, stripes((r - n * 18. - 25.) / 328., .16));
    vec2 q = p; int k = letter(word_cell, p); 
    float best = 1e4;
    for (int i = 0; i < 4; i++) { vec2 u = p; float e = abs(float(i) - 2.); if (i != 2) { u.x += slam * (i < 2 ? 1. : -1.); u.y += slam * .5 * (i == 1 ? 1. : -1.); }
      u.x += 26. * sin(u.y / 260. + n * .4) * step(.5, abs(float(i) - 2.));
      float d = letter(word_cell, u) == i ? sd(word, u) : 1e3; best = min(best, d); }
    c = lay(c, NIGHT, edge(best - 24.)); c = lay(c, RED, edge(best));
    c = lay(c, CREAM, edge(best + 18.) * edge(-best - 30.)); if (g > 4.5) c = lay(c, NIGHT, edge(best + 46.) * stripes(-best / 40. + g * .1, .3));
    float w = length(p - vec2(1064. , 482. - slam)) - 196.; c = lay(c, NIGHT, edge(w - 24.)); c = lay(c, YELLOW, edge(w)); c = lay(c, RED, edge(w + 30.) * stripes(-w / 60. - g * .1, .45));
  } else if (act == 1) {
    vec2 q = p / big; q += vec2(far, -far * .4137); q.y += 60. * sin(q.x / 520. - n * .5);
    float d = stream(q); c = four_inks(d / 230. - n * .06, TURQ, TURQ, NIGHT, hex(0x009E9A)); c = river(q, c, RED, CREAM, 22.);
  } else {
    // the same river many times, against each other, all climbing
    vec2 q = o / big; q.y += 90. * sin(q.x / 900. + n * .45); float y = q.y + q.x * .4137, high = 1250., row = floor(y / high + .5); bool odd = mod(row + slam, 2.) > .5;
    q.y -= row * high; q += (odd ? 1. : -1.) * vec2(far, -far * .4137); c = odd ? TURQ : RED; c = river(q, c, odd ? RED : CREAM, odd ? CREAM : TURQ, 46.);
    c = lay(c, NIGHT, edge(inside - 26.)); c = lay(c, ball, edge(inside));
  }
  return vec4(c, 1.);
}
