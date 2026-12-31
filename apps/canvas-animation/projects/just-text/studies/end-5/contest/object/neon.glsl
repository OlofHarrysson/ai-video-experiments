// CUT THE POWER in glass tube on a wall of small raised words. on: how brightly each letter burns; cut: how far the frame has slid apart along a slash.
uniform float on[32]; uniform vec3 one, two, three, four, bolt; uniform float thick, cut, slant, blade, run; uniform sampler2D brick;
float burning(vec2 q) { return on[letter(word_cell, q)]; }
float map(vec3 q) { return length(vec2(sd(word, q.xy) + thick, q.z + 95.)) - thick; }
vec4 picture(vec2 p) {
  vec2 a = vec2(cos(slant), sin(slant)), nn = vec2(-a.y, a.x); float across = dot(p, nn);
  if (blade > 0. && abs(across) < blade) return vec4(bolt * (abs(across) < blade * .6 ? 3. : 1.), 1);
  p -= a * cut * sign(across);
  vec3 o, d; ray(p, o, d); float w = -o.z / d.z; if (w < 0.) w = FAR;
  float t = march(o, d, max((-95. - 2. * thick - o.z) / d.z, 0.), min(w, 9000.), 120, .8);
  vec3 c;
  float closest = 1e4; { float zt = (-95. - o.z) / d.z; vec2 q = (o + d * zt).xy; closest = zt > 0. ? sd(word, q) : 1e4; c = vec3(0); 
    float b = burning(q); c += one * b * (.42 * exp(-max(closest, 0.) / 14.) + .05 * exp(-max(closest, 0.) / 130.)); }
  if (t > min(w, 9000.)) {
    vec3 q = o + d * w; const vec2 T = vec2(512, 288); vec2 row = floor(q.xy / T); vec2 u = q.xy; u.x += mod(row.y, 2.) * 256.; vec2 i = floor(u / T), v = (u - (i + .5) * T) * 5.; float h = sd(brick, v) / 5.;
    float light = burning(q.xy) * (exp(-max(sd(word, q.xy) + 40., 0.) / 190.));
    vec2 g = vec2(sd(word, q.xy + vec2(20, 0)) - sd(word, q.xy - vec2(20, 0)), sd(word, q.xy + vec2(0, 20)) - sd(word, q.xy - vec2(0, 20))) / 40.;   // where the light comes from
    vec3 k = h < 0. ? two : three; 
    if (h < 7. && h > -7.) { vec2 m = side(brick, v); light *= dot(m, g) > 0. ? 2.6 : .1; k = two; }
    c += k * (light * 1.5) + four * (h < 0. ? 1. : .5);
    return vec4(c, 1);
  }
  vec3 q = o + d * t, n = normal(q, 5.); float b = burning(q.xy), f = max(dot(n, -d), 0.);
  vec3 lit = mix(one, vec3(1.15), smoothstep(.62, .85, f)), dead = mix(two * .8, four, smoothstep(.2, .6, f)) + vec3(1) * step(.95, dot(reflect(d, n), normalize(vec3(-.4, -.8, -.6))));
  return vec4(mix(dead, lit, clamp(b, 0., 1.)) + c * .05, 1);
}
