// YOU, very near. Strings run from it to us, past the lens; the word is lit by nothing but the voice.
uniform sampler2D word; uniform vec4 cord[24]; uniform int cords; uniform float zoom, power, tremble, run; uniform vec3 face, string_, deep; uniform vec2 at;
vec4 picture(vec2 p) {
  vec2 q = (p - at) / zoom; float f = px / zoom, d = sd(word, q); vec3 c = vec3(0);
  for (int i = 14; i >= 1; i--) { float k = pow(.88, float(i)); float e = sd(word, q / k) * k; c = mix(c, deep * power * (i % 2 == 0 ? 1. : .0), cover(e, f)); }
  c = mix(c, vec3(0), cover(d - 12., f));
  float l = clamp(.35 + .65 * smoothstep(1000., -600., length(p - vec2(0, 200)) - 300.), 0., 1.);
  c = mix(c, fade(face, power * l), cover(d, f));
  for (int i = 0; i < cords; i++) {
    vec2 a = cord[i].xy * zoom + at, b = cord[i].zw, v = b - a; float t = dot(p - a, v) / dot(v, v);
    float w = mix(4., 46., clamp(t, 0., 1.) * clamp(t, 0., 1.)), s = tremble * sin(t * PI * 3. + run * 9. + float(i) * 1.7) * sin(clamp(t, 0., 1.) * PI);
    float x = abs(dot(p - a, normalize(vec2(-v.y, v.x))) + s) - w;
    if (t > 0.) { c = mix(c, vec3(0), cover(x - 7., px)); c = mix(c, string_ * (.25 + .75 * power), cover(x, px)); }
    float r = length(p - a); c = mix(c, string_ * (.25 + .75 * power), cover(r - 20., px)); c = mix(c, vec3(0), cover(r - 8., px));
  }
  return vec4(c, 1.);
}
