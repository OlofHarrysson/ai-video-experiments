// A hole that burns itself into a picture from one place; `inside` is what lies behind it. far: how far it has come.
uniform sampler2D src, inside; uniform vec2 at; uniform float far; uniform vec3 rim, coal;
vec4 picture(vec2 p) {
  vec2 v = p - at; float a = atan(v.y, v.x), d = length(v) - far * (.78 + .5 * noise(vec2(a * 2.2 + 9., 3.)) + .16 * noise(vec2(a * 9., far * .004)));
  vec3 c = mix(pic(src, p).rgb, coal, cover(d - 74., px)); c = mix(c, rim, cover(d - 34., px)); return vec4(mix(c, pic(inside, p).rgb, cover(d, px)), 1.);
}
