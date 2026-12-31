// A solid word on a floor with fire growing out of it. The fire is a real volume; its heat is shown in four hard inks.
uniform vec3 one, two, three, four, five; uniform float floor_, thick, run, rage, tall, hot, rack; uniform float copies, blazing;
float tongue(vec3 q) {   // heat at a point: how much burning letter there is below it
  float n = noiseXYZ(vec3(q.x * .0052, q.y * .0034 + run * .62, q.z * .005 + run * .1)), m = noiseXYZ(vec3(q.x * .017, q.y * .010 + run * 1.25, q.z * .014));
  float up = tall * pow(n, 2.2) * 1.9; vec2 u = q.xy + vec2((m - .5) * 130. + (n - .5) * 90., up * (.5 + m));
  float h = sd(word, u); float z = abs(q.z - thick * .5) - thick * .62 - 40. * m;
  return smoothstep(26., -40., h) * smoothstep(30., -40., z) * (.55 + .9 * m); }
vec4 picture(vec2 p) {
  vec3 o, d, n; ray(p, o, d); vec3 c; float t = prism(word, o, d, 0., thick, 80, n), step_ = 0.; for (float i = 1.; i <= copies; i++) { vec3 m; vec3 s = vec3((mod(i, 2.) * 2. - 1.) * 420. * i, 0, i * 1500.); float u = prism(word, o - s, d, 0., thick, 60, m); if (u < t) { t = u; n = m; step_ = i; } }
  float g = (floor_ - o.y) / d.y; bool ground = g > 0. && g < t; vec3 q;
  float far = min(t, ground ? g : 9000.); 
  if (t < 1e8 && !ground) {
    q = o + d * t; if (step_ > 0.) q -= vec3((mod(step_, 2.) * 2. - 1.) * 420. * step_, 0, step_ * 1500.); vec2 u = n.z != 0. ? q.xy : vec2(q.z + 300., q.y); float h = sd(word, q.xy);
    float low = clamp((floor_ - q.y) / 1300., 0., 1.);
    float glow = fbm(q.xy * .006 + vec2(q.z * .006, run * .22)) + hot - .35 * low * (1. - hot);
    c = n.z != 0. ? four : four * .4 + two * .20;
    if (rack > 0.) {                          // rack units: slots, handles, rows of small type and lamps
      vec2 T = vec2(256., 48.), i = floor(u / T), v = u - i * T; float r = hash(i), blink = step(.45, hash(i + floor(run * .7)));
      bool slot = v.y < 5.; bool lamp = v.x > 206. && length(vec2(mod(v.x, 16.) - 8., v.y - 26.)) < 6.; float row = sd(word, vec2(v.x - 104., v.y - 27.) * vec2(12.5, 40.));
      c = slot ? vec3(0) : lamp ? (hash(vec2(floor(v.x / 16.), i.y + floor(run))) > .4 ? five * 1.4 : one) : (v.x < 200. && row < 0.) ? mix(two, three, r) * blink * 1.2 : four * (n.z != 0. ? 1. : .3);
      if (n.z == 0. && abs(n.y) > .7) c = one * .9;
    }
    if (n.z != 0. && h > -9.) c = three * 1.2; else if (n.z == 0. && rack == 0.) c = mix(one * .5, two, smoothstep(.3, .7, glow));
    if (glow > .62) c = glow > .82 ? vec3(1.3, 1.2, .9) : glow > .72 ? three : glow > .66 ? two : one;
  } else if (ground) {
    q = o + d * g; float w = noise(q.xz * vec2(.004, .02)) - .5; vec3 r = normalize(vec3(d.x + w * .14, -d.y, d.z)); vec3 m; q.y -= 1.;
    float s = prism(word, q, r, 0., thick, 60, m); c = s < 1e8 ? (m.z != 0. ? four * 1.5 : one * .5) : one * .06;
    float heat = 0.; for (int i = 0; i < 14; i++) heat += tongue(q + r * (200. + 130. * float(i))); c = heat > 1.6 ? two : heat > .8 ? one : c;
  } else { // the whole horizon burns
    vec2 v = vec2(atan(d.x, d.z) * 3.2, d.y * 3.); float e = -d.y * 2.6 / max(blazing, .05), w = fbm(vec2(v.x * 1.7, v.y * 1.1 + run * .30)) + .35 * noise(vec2(v.x * 9., v.y * 5. + run * .7)); float k = w * 1.35 - e;
    c = k > .62 ? three : k > .42 ? two : k > .16 ? one : k > -.10 ? one * .28 : four; }
  // the volume
  float a = (-thick * .4 - o.z) / d.z, b = (thick * 1.5 - o.z) / d.z, e0 = max(min(a, b), 0.), e1 = min(max(a, b), far), sum = 0.;
  if (e1 > e0) { const int N = 30; float j = hash(gl_FragCoord.xy + frame) * .5 + .25, k = (e1 - e0) / float(N); for (int i = 0; i < N; i++) sum += tongue(o + d * (e0 + k * (float(i) + j))) * k; sum *= rage / 100.; }
  vec3 f = sum > 2.6 ? vec3(1.5, 1.4, 1.05) : sum > 1.7 ? three * 1.15 : sum > .85 ? two : one; if (sum > .30) c = f;
  return vec4(c, 1);
}
