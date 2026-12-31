// Two fine rasters over each other; the letters are only the place where the second one is turned.
uniform sampler2D word; uniform vec4 one, two; uniform float gap, mode; uniform vec3 a, b, c_, line_;   // rasters: centre, turn, stretch
float raster(vec2 p, vec4 r) { vec2 v = p - r.xy; return mode < .5 ? length(v) / gap * r.w : (turn(r.z) * v).y / gap * r.w; }
vec4 picture(vec2 p) {
  float d = sd(word, p), f = px / gap * 1.4, x = stripes(raster(p, one), f), y = stripes(raster(p, two), f);
  vec3 in_ = mix(b, a, x), out_ = mix(b, c_, y); vec3 c = mix(out_, in_, cover(d, px * 1.4));
  c = mix(c, b, (1. - x) * (1. - y) * step(0., d));
  return vec4(mix(c, line_, cover(abs(d) - 9., px * 1.4)), 1.);
}
