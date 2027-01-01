// Scraps of the wall of text, torn out by the fists, on their way past us. at: x, y, size, angle; way: how far each flies in one frame, and how far it is turned away (two angles); cut: half its width and height on the wall, where its text begins, seed.
uniform sampler2D src, row; uniform vec4 at[12], way[12], cut[12]; uniform float period, tall, type; uniform int count; uniform vec3 hot, mid_, low;
const int T = 6;
vec4 picture(vec2 p) {
  vec3 o = pic(src, p).rgb;
  for (int i = 0; i < count; i++) {
    float z = at[i].z; vec2 h = cut[i].xy, face = cos(way[i].zw); if (length(p - at[i].xy) > z * length(h) + 260.) continue;
    vec3 sum = vec3(0.); float w = 0., dark = 0., s = cut[i].w;
    for (int t = 0; t < T; t++) {
      float u = (float(t) + .5) / float(T) - .5; vec2 v = p - at[i].xy - way[i].xy * .10 * u, q = turn(-at[i].w - .008 * u) * v / z / face;
      q.y += 9. * sin(q.x * .016 + s);                                                                                   // it is not flat
      vec2 b = abs(q) - h; float d = length(max(b, 0.)) + min(max(b.x, b.y), 0.) + 44. * (noise(q * .022 + s) - .5) + 17. * (noise(q * .09 + s * 2.) - .5) + 6. * (noise(q * .3 + s) - .5), in_ = cover(d * z, px * 1.5);
      dark += smoothstep(60., -10., d + 12.) / float(T);
      if (in_ <= 0.) continue;
      float k = floor(q.y / tall + .5), y = q.y - k * tall, x = mod(q.x + cut[i].z + k * 517. + .5 * period, period) - .5 * period, g = sd(row, vec2(x, y) * type) / type, shade = .55 + .45 * cos(q.x * .016 + s) * face.x;
      vec3 c = low * (.05 + .05 * noise(q * vec2(.9, .07) + s) + .04 * noise(q * .6)) + hot * 1.7 * cover(g * z, px * 1.3) + mid_ * .20 * halo(max(g, 0.), 9.); c *= shade;
      c += (hot * 1.5 * line((d + 2.) * z, 4.) + hot * .20 * smoothstep(-15., -2., d + 7. * noise(q * .2)) + mid_ * .35 * exp(-abs(d) / 7.)) * (.5 + .5 * shade);                                            // the torn edge is hot, like that of the hole it comes from
      sum += c * in_; w += in_;
    }
    o *= 1. - .55 * dark; if (w > 0.) o = mix(o, sum / w, w / float(T));
  }
  return vec4(o, 1.);
}
