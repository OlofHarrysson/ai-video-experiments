// Shared by every shader of the liquid clip.
// smooth (cubic) reading of a small simulation, so its contours are round and crisp at any size
vec4 cubic(sampler2D t, vec2 p) {
  vec2 n = vec2(textureSize(t, 0)), u = (p / D + .5) * n - .5, f = fract(u); u -= f;
  vec2 w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f * f + 3. * f * f * f) / 6., w3 = f * f * f / 6., w2 = 1. - w0 - w1 - w3;
  vec2 g0 = w0 + w1, g1 = w2 + w3, a = u - .5 + w1 / g0 , b = u + 1.5 + w3 / g1;
  a = (a + .0) / n; b = b / n;
  return mix(mix(texture(t, vec2(b.x, b.y)), texture(t, vec2(a.x, b.y)), g0.x), mix(texture(t, vec2(b.x, a.y)), texture(t, a), g0.x), g0.y);
}
// 1 where a level is below 0, one pixel soft however the space under it is bent
float edge(float d) { return clamp(.5 - d / max(fwidth(d), 1e-5), 0., 1.); }
// stripes along a level: 1 on the inked part; fades to its average where stripes get finer than pixels
float stripes(float t, float duty) { float w = max(fwidth(t), 1e-5), x = fract(t), a = clamp(min(x, duty - x) / w + .5, 0., 1.), b = clamp((x - 1.) / w + .5, 0., 1.);
  return mix(max(a, b), duty, smoothstep(.35, .8, w)); }
vec3 lay(vec3 under, vec3 ink, float a) { return mix(under, ink, clamp(a, 0., 1.)); }
float ease(float x) { x = clamp(x, 0., 1.); return x * x * (3. - 2. * x); }
float out3(float x) { x = 1. - clamp(x, 0., 1.); return 1. - x * x * x; }
const vec3 BLACK = vec3(0.);
#define PINK hex(0xFF1E8C)
#define ACID hex(0xB4FF00)
#define ORANGE hex(0xFF6A00)
#define ULTRA hex(0x1B18F0)
#define TURQ hex(0x00E5C8)
#define RED hex(0xFF2414)
#define CREAM hex(0xFFF4DC)
#define YELLOW hex(0xFFE100)
#define VIOLET hex(0x7A1CFF)
#define NIGHT hex(0x12002A)
#define CYAN hex(0x00D5FF)
float logr(vec2 p) { return log(max(length(p), 1e-3)); }
// a pick of three inks along a level that flows
vec3 three_inks(float t, vec3 a, vec3 b, vec3 c) { t = fract(t) * 3.; float w = clamp(fwidth(t), 1e-5, 1.); w = min(w, .5);
  vec3 k = mix(a, b, smoothstep(1. - w, 1. + w, t)); k = mix(k, c, smoothstep(2. - w, 2. + w, t)); return mix(k, a, smoothstep(3. - w, 3. , t)); }
// n whole words round a centre, each opened like a fan from the middle: distance to the nearest
float petals(sampler2D t, vec2 p, float n, float spin, float big) {
  float r = length(p) / big, w = TAU / n, a = mod(atan(p.x, -p.y) + spin + w * .5, w) - w * .5; a *= 3.05 / w;
  vec2 q = vec2(0., 760.) + (r + 130.) * vec2(sin(a), -cos(a)); return sd(t, q) * big * .7; }
