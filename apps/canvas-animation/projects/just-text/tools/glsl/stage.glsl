#version 410
// Put before every shader. Positions are design pixels: the frame is 2560x1440, the origin is its middle, y points down.
// Write  vec4 picture(vec2 p)  : p is the position on screen; return linear colour, premultiplied by alpha.
// A shape NAME given to the shader arrives as  uniform sampler2D NAME (signed distance), NAME_ink (up to 4 inks), usampler2D NAME_cell (letter
// number) and vec4 NAME_box (left, top, right, bottom). A picture arrives as  uniform sampler2D NAME.
out vec4 stage_out;
uniform vec2 res;
uniform float px;      // size of one pixel in design pixels, for soft edges
uniform float beat;    // beats from the first downbeat
uniform float time;    // seconds
uniform float frame;
const vec2 D = vec2(2560., 1440.);
const float PI = 3.14159265359, TAU = 6.28318530718;

// ---- numbers
float hash1(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 hash2(vec2 p) { return vec2(hash(p), hash(p + 17.17)); }
vec3 hash3(vec2 p) { return vec3(hash(p), hash(p + 17.17), hash(p + 41.7)); }
mat2 turn(float a) { float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
float noise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * f * (f * (f * 6. - 15.) + 10.);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); }
float noiseXYZ(vec3 p) { float z = floor(p.z), f = p.z - z; f = f * f * (3. - 2. * f); return mix(noise(p.xy + z * 37.3), noise(p.xy + (z + 1.) * 37.3), f); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * noise(p); p = turn(.6) * p * 2.03 + 11.3; a *= .5; } return s; }
vec2 curl(vec2 p) { float e = .01; float a = fbm(p + vec2(0, e)) - fbm(p - vec2(0, e)), b = fbm(p + vec2(e, 0)) - fbm(p - vec2(e, 0)); return vec2(a, -b) / (2. * e); }
float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }

// ---- colour (linear light)
vec3 rgb(float r, float g, float b) { return pow(vec3(r, g, b) / 255., vec3(2.2)); }
vec3 hex(int h) { return pow(vec3((h >> 16) & 255, (h >> 8) & 255, h & 255) / 255., vec3(2.2)); }
vec3 cosine(float t, vec3 a, vec3 b, vec3 c, vec3 d) { return a + b * cos(TAU * (c * t + d)); }
vec3 spectrum(float t) { return cosine(t, vec3(.5), vec3(.5), vec3(1.), vec3(0., .33, .67)); }

// ---- edges
float cover(float d, float f) { return clamp(.5 - d / f, 0., 1.); }   // 1 inside a distance; f is the pixel size there
float band(float t, float duty, float w) { float x = fract(t), e = min(x, duty - x); return clamp(e / w + .5, 0., 1.) * step(-w, e); }

// ---- shapes and pictures
float sd(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.); return texture(t, c / D + .5).r + length(q - c); }
vec4 inks(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.); return texture(t, c / D + .5) + length(q - c); }
int letter(usampler2D t, vec2 q) { return int(texture(t, clamp(q / D + .5, .0005, .9995)).r); }
vec2 slope(sampler2D t, vec2 q) { float e = 2.; return vec2(sd(t, q + vec2(e, 0)) - sd(t, q - vec2(e, 0)), sd(t, q + vec2(0, e)) - sd(t, q - vec2(0, e))) / (2. * e); }
vec4 pic(sampler2D t, vec2 p) { return texture(t, p / D + .5); }                                    // stops at the edges
vec4 picm(sampler2D t, vec2 p) { vec2 u = p / D + .5; return texture(t, 1. - abs(1. - mod(u, 2.))); } // mirrored for ever

// ---- lettering in space: distance to the word pushed out to a depth, with a rounded edge
float extrude(sampler2D t, vec3 q, float depth, float round_) { vec2 w = vec2(sd(t, q.xy) + round_, abs(q.z) - depth + round_); return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - round_; }
// a studio with soft boxes, for metal and glass to mirror; d is a direction
vec3 studio(vec3 d, vec3 warm, vec3 cold) { float a = smoothstep(.55, .75, d.y * -1.) , b = smoothstep(.25, .3, abs(fract(atan(d.x, d.z) * 1.5) - .5)) * smoothstep(-.4, .1, -d.y);
  return warm * a * 2.5 + cold * b * .9 + mix(cold, warm, .5 - .5 * d.y) * .06; }
