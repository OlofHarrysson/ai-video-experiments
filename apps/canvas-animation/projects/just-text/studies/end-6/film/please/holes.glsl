// A picture that burns away from many places at once. at: x, y and when it begins; t: the time; what is behind it is `behind`.
uniform sampler2D src; uniform vec3 at[20]; uniform float t; uniform vec3 rim, coal, behind;
vec4 picture(vec2 p) {
  float d = 1e5;
  for (int i = 0; i < 20; i++) {
    float age = t - at[i].z; if (age <= 0.) continue;
    vec2 v = p - at[i].xy; float a = atan(v.y, v.x), r = 58. * pow(age, 1.55);
    d = smin(d, length(v) - r * (.72 + .5 * noise(vec2(a * 1.9 + 13., float(i) * 5.)) + .16 * noise(vec2(a * 8., float(i) * 3.))), 50.);
  }
  vec3 c = mix(pic(src, p).rgb, coal, cover(d - 58., px)); c = mix(c, rim, cover(d - 26., px)); return vec4(mix(c, behind, cover(d, px)), 1.);
}
