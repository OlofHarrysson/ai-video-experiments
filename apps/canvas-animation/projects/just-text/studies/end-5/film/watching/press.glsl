// The picture is a skin with stripes on it and the word is beaten into it from behind, each letter with its own blow.
uniform sampler2D word; uniform usampler2D word_cell; uniform float punch[5]; uniform float size, gap, run, dome, angle, tear; uniform vec2 at, light_;
uniform vec3 one, two, low1, low2, shine, dark; uniform sampler2D behind;
float blow(vec2 q) { return punch[clamp(letter(word_cell, q / size), 0, 4)]; }
float swell(vec2 q) { float r = length((q - at) / vec2(1300., 800.)); return dome * exp(-r * r * 2.); }
float height(vec2 q) { float d = sd(word, q / size) * size; return blow(q) * (smoothstep(0., -90., d) + .35 * smoothstep(-60., -170., d)); }
vec4 picture(vec2 p) {
  float s0 = swell(p); vec2 q = at + (p - at) / (1. + s0 / 1100.); vec2 k = vec2(cos(angle), sin(angle));
  float d = sd(word, q / size) * size, h = height(q); vec2 g = slope(word, q / size);
  // the ground sinks: straight stripes, pulled tight round every letter
  float reach = blow(q) * .55 * exp(-max(d, 0.) / 70.);
  vec3 c = mix(low1, low2, stripes((dot(q, k) - reach + s0 * .5) / gap + run, .5));
  // hard shadow of the letters
  float sh = 1e4; for (int i = 1; i <= 10; i++) { vec2 z = q + light_ * blow(q) * .030 * float(i); sh = min(sh, sd(word, z / size) * size); } 
  c = lay(c, dark, soft(sh, px)); c = lay(c, dark, soft(d - 12., px));
  // the letters: stripes that climb over them, a lit flank and a dark one
  vec3 a = mix(one, two, stripes((dot(q, k) - h * 1.25 + s0 * .5) / gap + run, .5));
  float l = dot(normalize(g + 1e-5), normalize(light_));
  a = lay(a, mix(dark, low1, stripes((dot(q, k) - h * 1.25 + s0 * .5) / gap + run, .5)), soft(-d - 84. * smoothstep(.0, .75, -l), px));
  a = lay(a, shine, smoothstep(.55, .62, l) * soft(abs(d + 42.) - 15. * smoothstep(.55, 1., l), px));
  c = lay(c, a, soft(d, px));
  if (tear > 0.) {
    float y = p.y / 720., x = p.x + 90. * (noise(vec2(p.y * .007, 3.)) - .5) * 2. + 50. * (noise(vec2(p.y * .03, 9.)) - .5);
    float w = tear * (1. - .55 * y * y), e = abs(x) - w;
    c = lay(c, dark, soft(e - 62., px)); c = lay(c, shine, soft(e - 50. - 22. * noise(vec2(p.y * .02, sign(x) * 7.)), px)); c = lay(c, dark, soft(e - 10., px)); c = lay(c, pic(behind, p).rgb, soft(e, px));
  }
  return vec4(c, 1.);
}
