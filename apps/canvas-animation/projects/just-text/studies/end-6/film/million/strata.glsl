// Words that land on words. rows: top edge, which drawing, which pair of inks, how hard it is being hit.
uniform sampler2D w0, w1, w2, w3, w4, w5; uniform vec4 w0_box, w1_box, w2_box, w3_box, w4_box, w5_box;
uniform sampler2D under; uniform float underTop; uniform vec4 rows[60]; uniform int n; uniform float sag, tilt; uniform vec3 paper[6], ink[6];
float top(int i, float x) { float e = rows[i].x, k = x / 1280.; return e + (sag * (1. - k * k) + tilt * k) * exp(-float(i) * .55) * smoothstep(720., 300., e); }
vec4 picture(vec2 p) {
  if (n > 0 && p.y < top(0, p.x)) return vec4(paper[int(rows[0].z)] * 0. , 0.);
  int i = 0; for (; i < n - 1; i++) if (p.y < top(i + 1, p.x)) break;
  float a = top(i, p.x), b = i == n - 1 ? underTop + (top(n - 1, p.x) - rows[n - 1].x) * .5 : top(i + 1, p.x);
  if (p.y > b) return texture(under, vec2(p.x / D.x + .5, (p.y - b) / (720. - b)));
  float h = b - a, gap = min(10., h * .07);
  vec2 u = vec2(p.x / 2520. + .5, (p.y - a - gap) / (h - 2. * gap));
  float d = 1e3; int k = int(rows[i].y);
  if (u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) {
    vec4 x; float t;
    if (k == 0) { x = w0_box; t = laid(w0, x, u); } else if (k == 1) { x = w1_box; t = laid(w1, x, u); } else if (k == 2) { x = w2_box; t = laid(w2, x, u); }
    else if (k == 3) { x = w3_box; t = laid(w3, x, u); } else if (k == 4) { x = w4_box; t = laid(w4, x, u); } else { x = w5_box; t = laid(w5, x, u); }
    d = (t + 7.) * min(1., h / (x.w - x.y));
  }
  int c = int(rows[i].z);
  return vec4(mix(paper[c], ink[c], cover(d, px * 1.3)), 1.);
}
