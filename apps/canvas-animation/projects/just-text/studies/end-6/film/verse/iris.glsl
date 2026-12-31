// The round shutter that ends an old film: three rings that close in round the hole, and one flat ink outside them.
uniform sampler2D src; uniform vec3 hole; uniform float wide; uniform vec3 one, two, three, lip;
vec4 picture(vec2 p) {
  float r = length(p - hole.xy), d = r - hole.z; vec3 c = two;
  c = lay(c, three, cover(d - 3. * wide, px)); c = lay(c, two, cover(d - 2. * wide, px)); c = lay(c, one, cover(d - wide, px));
  c = lay(c, lip, cover(d - 16., px));
  return vec4(lay(c, pic(src, p).rgb, cover(d, px)), 1.);
}
