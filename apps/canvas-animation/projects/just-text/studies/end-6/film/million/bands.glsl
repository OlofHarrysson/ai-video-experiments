// Words in layers, the newest on top; each presses on what lies under it. edge: where the layers end, bend: how far their middle sags.
uniform sampler2D one, two, three, four, field; uniform int n; uniform float edge[5], bend[5]; uniform vec3 ground[4], ink[4], seam;
vec4 picture(vec2 p) {
  float bow = 1. - p.x * p.x / 1638400., top = -720.;
  for (int i = 0; i < n; i++) {
    float low = edge[i] + bend[i] * bow;
    if (p.y < low) {
      float high = low - top, k = 480. / high; vec2 q = vec2(p.x, ((p.y - top) / high - .5) * 480.);
      float d = i == 0 ? sd(one, q) : i == 1 ? sd(two, q) : i == 2 ? sd(three, q) : sd(four, q);
      vec3 c = mix(ground[i], ink[i], cover(d, px * max(1., k)));
      return vec4(mix(c, seam, cover(low - p.y - 9., px)), 1.);
    }
    top = low;
  }
  return vec4(pic(field, vec2(p.x, ((p.y - top) / (720. - top) - .5) * 1440.)).rgb, 1.);
}
