// The round shutter that ends an old film: rings that run into the hole, and the picture in the hole.
uniform sampler2D src; uniform vec3 hole; uniform float run, many; uniform vec3 one, two, three, lip;
vec4 picture(vec2 p) {
  float r = length(p - hole.xy), l = log(max(r, 1.) / max(hole.z, 1.)) * many - run, f = many * px / max(r, 1.);
  float i = floor(l), b = clamp((l - i) / f, 0., 1.);
  vec3 a = mod(i, 4.) == 0. ? one : mod(i, 4.) == 2. ? three : two, z = mod(i - 1., 4.) == 0. ? one : mod(i - 1., 4.) == 2. ? three : two;
  vec3 c = mix(z, a, b);
  c = lay(c, lip, cover(r - hole.z - 16., px));
  return vec4(lay(c, pic(src, p).rgb, cover(r - hole.z, px)), 1.);
}
