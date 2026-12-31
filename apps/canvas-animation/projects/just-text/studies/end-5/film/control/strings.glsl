// The puppets of rig.py, the strings that move them and the word that holds the strings.
uniform sampler2D troupe; uniform sampler2D boss; uniform vec4 bossat; uniform float wide;   // x, y, size, turn; wide: how much broader than high it is pulled
uniform vec4 cord[24]; uniform int cords; uniform float thick, bow, ringgap, run, shadow, zoom; uniform vec2 at;
uniform vec3 ground, rays, body, string_, joint, bossink; uniform float fan, eyes; uniform vec3 ghost;   // ghost: size and place of the large shadow on the wall
vec4 picture(vec2 p) {
  p = (p - at) / zoom; float f = px / zoom; vec3 c = ground;
  vec2 bq = turn(-bossat.w) * (p - bossat.xy) / bossat.z / vec2(wide, 1.); float bd = sd(boss, bq) * bossat.z;
  vec3 far = texture(troupe, clamp((p - vec2(0, 0)) / D + .5, 0., 1.)).rgb;
  if (ringgap > 0.) c = mix(ground, rays, step(.5, fract(bd / ringgap - run)) * step(24., bd));
  if (fan > 0.) { vec2 v = p - vec2(bossat.x, -1700.); c = mix(c, rays, step(.5, fract(atan(v.x, v.y) * fan / TAU + run))); }
  if (ghost.x > 0.) { vec2 q = (p - ghost.yz) / ghost.x / D + .5; if (all(lessThan(abs(q - .5), vec2(.5)))) c = mix(c, rays, smoothstep(.3, .7, texture(troupe, q).r)); }
  if (shadow > 0.) { vec2 q = (p - vec2(shadow, shadow * .55)) / D + .5; if (all(lessThan(abs(q - .5), vec2(.5)))) c = mix(c, vec3(0), smoothstep(.3, .7, texture(troupe, q).r)); }
  for (int i = 0; i < cords; i++) {
    vec2 a = cord[i].xy, b = cord[i].zw, v = b - a; float t = clamp(dot(p - a, v) / dot(v, v), 0., 1.);
    float d = length(p - a - v * t - vec2(bow * sin(t * PI) * sin(run * 5. + float(i) * 2.1), 0));
    c = mix(c, string_, cover(d - thick, f));
    if (eyes > 0.) { float r = length(p - b); c = mix(c, string_, cover(r - 21. * eyes, f)); c = mix(c, vec3(0), cover(r - 8. * eyes, f)); }
  }
  vec2 q = p / D + .5; if (all(lessThan(abs(q - .5), vec2(.5)))) { vec2 m = texture(troupe, q).rg; float w = max(fwidth(m.x), .02); c = mix(c, body, smoothstep(.25, .75, m.x)); c = mix(c, joint, smoothstep(.25, .75, m.y)); }
  c = mix(c, bossink, cover(bd, f));
  return vec4(c, 1.);
}
