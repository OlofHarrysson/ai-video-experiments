// Shared by every shader of the singing.
float edge(float d) { return clamp(.5 - d / max(fwidth(d), 1e-5), 0., 1.); }              // crisp however the space under it is bent
float hard(float d, float k) { return clamp(.5 - d * k / px, 0., 1.); }                   // the same when the local size k is known
float stripes(float t, float duty) { float w = max(fwidth(t), 1e-5), x = fract(t), a = clamp(min(x, duty - x) / w + .5, 0., 1.), b = clamp((x - 1.) / w + .5, 0., 1.);
  return mix(max(a, b), duty, smoothstep(.35, .8, w)); }
vec3 lay(vec3 under, vec3 ink, float a) { return mix(under, ink, clamp(a, 0., 1.)); }
float ease(float x) { x = clamp(x, 0., 1.); return x * x * (3. - 2. * x); }
float out3(float x) { x = 1. - clamp(x, 0., 1.); return 1. - x * x * x; }
vec3 four_inks(float t, vec3 a, vec3 b, vec3 c, vec3 d) { t = fract(t) * 4.; float w = clamp(fwidth(t), 1e-5, 1.); w = min(w, .5);
  vec3 k = mix(a, b, smoothstep(1. - w, 1., t)); k = mix(k, c, smoothstep(2. - w, 2., t)); k = mix(k, d, smoothstep(3. - w, 3., t)); return mix(k, a, smoothstep(4. - w, 4., t)); }
#define PINK hex(0xFF1E8C)
#define ROSE hex(0xFF8CC6)
#define ACID hex(0xB4FF00)
#define ORANGE hex(0xFF6A00)
#define ULTRA hex(0x1B18F0)
#define TURQ hex(0x00E5C8)
#define RED hex(0xFF2414)
#define CREAM hex(0xFFF4DC)
#define YELLOW hex(0xFFE100)
#define VIOLET hex(0x7A1CFF)
#define NIGHT hex(0x12002A)
#define WINE hex(0x6B0036)
#define CYAN hex(0x00D5FF)
// marbling: a drop of ink of radius r fell on c and pushed all other ink aside; gives the place where the ink at p was before
vec2 drop(vec2 p, vec2 c, float r) { vec2 v = p - c; return c + v * sqrt(max(0., 1. - r * r / max(dot(v, v), 1e-3))); }
