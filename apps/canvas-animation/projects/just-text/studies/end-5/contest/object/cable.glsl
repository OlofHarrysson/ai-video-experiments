// PULL THE PLUG as one real cable lying in loops on a wall, with the plug at its end. Tube: a round section grown from the middle line of the drawing.
uniform sampler2D word_ink; uniform vec3 one, two, three, four, five; uniform float thick, lie, stripes, run, bite, yank; uniform vec3 sun; uniform sampler2D wall;
vec2 un(vec2 q) { if (yank != 0.) { float u = smoothstep(-1280., 1280., q.x); q.x -= yank * u * u; q.y += yank * .12 * sin(q.x * .004 + run) * u; } return q; }
float height(vec2 q) { return -thick - lie * (.5 + .5 * sin(q.x * .0045 + run) * cos(q.y * .006 - run * .7)); }
vec2 both(vec3 q) {
  vec2 u = un(q.xy), k = inks(word_ink, u).xy; float z = height(u);
  float a = length(vec2(max(k.x + thick, 0.), q.z - z)) - thick, b; vec2 w = vec2(k.y + 26., abs(q.z - z + 20.) - 100. + 26.); b = min(max(w.x, w.y), 0.) + length(max(w, 0.)) - 26.;
  return vec2(a, b); }
float map(vec3 q) { vec2 v = both(q); return min(v.x, v.y); }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); vec3 l = normalize(sun);
  float wallt = -o.z / d.z; if (wallt < 0.) wallt = FAR;
  float t0 = max((-2. * thick - lie - 160. - o.z) / d.z, 0.), t = march(o, d, t0, min(wallt, 12000.), 150, .72);
  if (t > min(wallt, 12000.)) {
    vec3 q = o + d * wallt; float s = march(q, l, 6., 1600., 80, .8), lit = step(1e8, s);
    float h = sd(wall, mod(q.xy + vec2(1280. + run * 60., 720.), vec2(2560, 1440)) - .5 * D); // the word again, cut into the wall
    vec3 c = mix(three, four, step(h, 0.) * .999); c = mix(c * vec3(.12, .1, .35), c, lit);
    return vec4(mix(c, three * .25, smoothstep(3500., 11000., wallt)), 1); }
  vec3 q = o + d * t; vec2 v = both(q); vec3 n = normal(q, 5.), r = reflect(d, n);
  float s = march(q + n * 6., l, 6., 1400., 70, .8), k = dot(n, l) * step(1e8, s);
  vec2 u = un(q.xy); bool plug = v.y < v.x;
  float a = atan(q.z - height(u), sd(word, u) + thick);
  vec3 base = plug ? two : (stripes > 0. && fract((u.x + u.y * .7) / 170. + a * .16 - run * .35) < .5 ? five : one);
  vec3 c = mix(base * vec3(.55, .16, .3), base, smoothstep(.10, .16, k)); 
  c = mix(c, vec3(1.), smoothstep(.90, .93, dot(r, l)) * step(1e8, s)); 
  c = mix(c, four * 1.3, smoothstep(.55, .75, pow(1. - max(dot(n, -d), 0.), 2.)) * .8);
  return vec4(c, 1);
}
