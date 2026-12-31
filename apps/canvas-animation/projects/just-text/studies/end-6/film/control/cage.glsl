// Seen from inside: the letters are bars, and what is behind them comes nearer.
uniform sampler2D word; uniform float run, red, thick, zoom, gap, lean; uniform vec3 face, side_, behind, rule, hot; uniform vec4 word_box; uniform vec2 at;
vec4 picture(vec2 p) {
  p = (p - at) / zoom; float f = px / zoom; vec3 c = vec3(0);
  float d = sd(word, p);
  vec2 v = p; float k = max(abs(v.x) / 1280., abs(v.y) / 720.); c = mix(behind, rule, step(.5, fract(log(max(k, .02)) * gap + run)));
  if (red > 0.) c = mix(hot, rgb(150., 0., 12.), step(.5, fract(atan(v.x, v.y) * 30. / TAU + run)));
  float lit = 0.;                                                     // the depth of the bars, seen from the middle
  for (int i = 1; i <= 60; i++) { float z = 1. - thick * float(i) / 60.; if (sd(word, p / z) < 0.) { c = mix(side_, vec3(0), step(.5, fract(float(i) / 60. * 3.))); break; } }
  c = mix(c, vec3(0), cover(d - 7., f)); c = mix(c, face, cover(d, f));
  return vec4(c, 1.);
}
