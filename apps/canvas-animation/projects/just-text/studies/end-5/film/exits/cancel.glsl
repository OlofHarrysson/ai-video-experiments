// Every stroke through the word also strikes out the strokes before it. bar: angle, offset, half width, how far it has come (0 to 1).
uniform sampler2D word; uniform vec4 word_box; uniform vec4 bar[20]; uniform int n; uniform vec2 size; uniform float slip;
vec4 picture(vec2 p) {
  int c = 0; float near = 1e5; vec2 q = p;
  for (int i = 0; i < n; i++) {
    vec2 a = vec2(cos(bar[i].x), sin(bar[i].x)); float across = dot(p, vec2(-a.y, a.x)) - bar[i].y, along = dot(p, a) * (i % 2 == 0 ? 1. : -1.);
    float d = max(abs(across) - bar[i].z, along - mix(-1700., 1700., bar[i].w));
    if (d < 0.) { c++; q += a * slip * (i % 2 == 0 ? 1. : -1.); }
    near = min(near, abs(d));
  }
  float d = fitd(word, word_box, q, vec2(0), size), f = px * 1.3;
  vec3 g = c % 2 == 0 ? W : R, w = c % 2 == 0 ? K : W;      // struck, and struck back
  vec3 o = mix(g, w, cover(d, f));
  return vec4(mix(o, K, cover(near - 5., f)), 1.);
}
