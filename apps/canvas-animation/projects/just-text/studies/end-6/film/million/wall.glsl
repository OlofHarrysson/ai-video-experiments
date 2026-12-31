// Every picture of the film so far, side by side without end, seen from any distance. cell: how wide one of them is on the screen. The word is written in them: those
// in its letters keep their colours (or, with `toned`, take the colour the letter has in `tone`), all others are printed in two dark inks. wide: how many of them the word is across.
uniform sampler2D wall, mid, word, tone; uniform float toned, cell, wide, count, light_, rows, written, seed; uniform vec3 deep, high;
vec4 picture(vec2 p) {
  vec2 size = vec2(cell, cell * .5625), q = p / size + .5, i = floor(q), u = q - i;
  if (i == vec2(0.)) { vec3 s = vec3(0.); float w = min(px / cell, .25); for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) s += texture(mid, clamp(u + ((vec2(x, y) + .5) / 4. - .5) * w * vec2(1., 1.778), .002, .998)).rgb; return vec4(s / 16., 1.); }
  float on = written * step(sd(word, i * vec2(1., .5625) * 2400. / wide), -8.);
  float h = hash(i + seed), n = floor(written < .5 ? h * count : on > .5 ? h * light_ : light_ + h * (count - light_));
  vec2 grid = vec2(10., rows); float lod = clamp(log2(640. * px / cell), 0., 9.), rim = min(.5, .5 * exp2(lod) / 640.);
  vec3 c = textureLod(wall, (vec2(mod(n, 10.), floor(n / 10.)) + clamp(u, vec2(rim, rim * 1.778), 1. - vec2(rim, rim * 1.778))) / grid, lod).rgb;
  if (written > .5 && on < .5) { float l = pow(dot(c, vec3(.2126, .7152, .0722)), .6); c = mix(deep, high, l); }
  else if (toned > .5) { float l = sqrt(dot(c, vec3(.2126, .7152, .0722))); vec3 t = pic(tone, i * vec2(1., .5625) * 2400. / wide).rgb; c = mix(t * .3, mix(t, vec3(1.), .05), smoothstep(.2, .75, l)); }
  else if (written > .5) c = max(mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, 1. + .7 * smoothstep(60., 14., cell)), 0.);
  return vec4(c, 1.);
}
