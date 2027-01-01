// The silence in the wall of text opens, and what is in it is skin. The same silence as in wall.glsl. fists: x, y, how far each pushes the wall out towards us before it tears.
uniform sampler2D screen, under, word; uniform float open_, skin; uniform vec4 stop, place; uniform vec3 fists[2], hot, low;
float silence(vec2 p) { float w = sd(word, (p - place.xy) / place.z) * place.z, r = length(p - stop.xy); return min(w, r - stop.z) - open_; }
vec4 picture(vec2 p) {
  vec2 s = p; float light_ = 1.;
  for (int i = 0; i < 2; i++) { vec2 v = p - fists[i].xy; float h = fists[i].z * exp(-dot(v, v) / (430. * 430.)); s -= v * h * .42; light_ += h * 1.5 * dot(normalize(v + .001), normalize(vec2(-.5, -.8))) * smoothstep(0., 300., length(v)) + h * .35; }
  float d = silence(s); vec3 o = pic(screen, s).rgb * clamp(light_, .2, 2.6);
  if (skin > 0.) { float torn = d + 34. * (noise(p * .018) - .5) + 16. * (noise(p * .07) - .5); vec3 b = pic(under, p).rgb * mix(.10, 1., smoothstep(0., -70., torn)); o = mix(o * mix(1., .55 + .9 * smoothstep(0., 60., torn), skin), b, cover(torn, px * 1.5) * skin); o += skin * (hot * .9 * line(torn - 3., 5.) + low * .30 * exp(-max(torn, 0.) / 40.) * step(0., torn)); }
  return vec4(o, 1.);
}
