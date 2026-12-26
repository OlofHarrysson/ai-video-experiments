#version 410
// One layer of a frame: place a design, warp it, then draw it with one look.
// All positions are in design pixels (2560x1440), origin at the frame centre, y down.
out vec4 frag;

uniform vec2 res;
uniform sampler2D T_sil, T_ink0, T_ink1, T_mask;
uniform usampler2D T_cell;
uniform int look, inks, fine, ncol, byCell, shift, cellBits, tileColour, sliceColour;
uniform vec2 pos, pivot, stretch, scroll;
uniform float scale, rot, skew, alpha;
uniform vec4 slices;   // band size, travel, seed, angle
uniform vec4 wave;     // travel, length, phase, angle
uniform vec4 bulge;    // x, y, radius, power
uniform vec4 twirl;    // x, y, radius, angle
uniform vec4 tile;     // width, height, shift per row, 1 = mirror odd rows
uniform vec4 polar;    // words per turn, tile width, rows per turn (spiral), zoom phase in rows
uniform vec4 crop;     // x0, y0, x1, y1 in design space
uniform vec4 clipBox;  // x, y, half width, half height on screen
uniform float clipRot;
uniform int maskMode;  // 0 none, 1 inside, 2 outside
uniform vec4 maskPlace; // x, y, scale, rotation
uniform float maskGrow;
uniform vec4 col[8];
uniform float grow[6], stroke[6];
uniform vec4 A, B;

const vec2 D = vec2(2560., 1440.);
const float TAU = 6.28318530718;

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
mat2 turn(float a) { float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }

float cover(float d, float f) { return clamp(0.5 - d / f, 0., 1.); }

float silAt(vec2 q) {
  vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.);
  return texture(T_sil, c / D + .5).r + length(q - c);
}
float inkAt(vec2 q, int k) {
  vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.);
  float d = k < 4 ? texture(T_ink0, c / D + .5)[k] : texture(T_ink1, c / D + .5)[k - 4];
  return fine == 1 ? (q == c ? d : 0.) : d + length(q - c);
}
int cellAt(vec2 q) { return int(texture(T_cell, clamp(q / D + .5, .0005, .9995)).r); }

vec2 warp(vec2 p) {
  if (wave.x != 0.) {
    vec2 n = vec2(cos(wave.w), sin(wave.w));
    p += vec2(-n.y, n.x) * wave.x * sin(dot(p, n) * TAU / wave.y + wave.z);
  }
  if (bulge.z > 0.) {
    vec2 v = p - bulge.xy; float r = length(v) / bulge.z;
    if (r < 1.) p = bulge.xy + v * mix(pow(max(r, 1e-4), bulge.w - 1.), 1., r * r);
  }
  if (twirl.z > 0.) {
    vec2 v = p - twirl.xy; float r = length(v) / twirl.z;
    if (r < 1.) p = twirl.xy + turn(twirl.w * (1. - r) * (1. - r)) * v;
  }
  return p;
}

int hitTile, hitSlice;

// screen position -> design position; the second value is how much the warps shrink the design
vec2 place(vec2 p, out float shrink) {
  vec2 w = warp(p);
  shrink = max(length(warp(p + vec2(1., 0.)) - w), length(warp(p + vec2(0., 1.)) - w));
  p = w;
  hitTile = 0; hitSlice = 0;
  p -= scroll;
  if (polar.x > 0.) {
    float k = polar.x * polar.y / TAU, r = max(length(p), .5), a = atan(p.y, p.x);
    p = vec2(k * a, -k * log(r / 700.) + tile.y * (polar.z * a / TAU + polar.w));
    shrink *= k / r;
  }
  if (tile.x > 0.) {
    float row = floor(p.y / tile.y + .5);
    p.x += row * tile.z;
    vec2 id = vec2(floor(p.x / tile.x + .5), row);
    p -= id * tile.xy;
    if (tile.w > 0. && mod(row, 2.) == 1.) p.x = -p.x;
    hitTile = int(id.x + id.y * 3. + 3000.);
  }
  if (slices.x > 0.) {
    vec2 n = vec2(cos(slices.w), sin(slices.w));
    float b = floor(dot(p, n) / slices.x + .5);
    p += vec2(-n.y, n.x) * (hash(vec2(b + 77., slices.z + .37)) * 2. - 1.) * slices.y;
    hitSlice = int(b + 3000.);
  }
  p = turn(-rot) * (p - pos);
  p.x += skew * p.y;
  shrink /= scale * min(stretch.x, stretch.y);
  return p / (scale * stretch) + pivot;
}

int wrap(int i, int n) { return ((i % n) + n) % n; }
vec4 pick(int i) { return col[wrap(i + shift + tileColour * hitTile + sliceColour * hitSlice, ncol)]; }

vec4 bandColour(float t, float duty, float w) {  // t counts bands, w = pixel footprint in bands
  float i = floor(t), x = t - i;
  if (duty >= 1.) {
    vec4 a = pick(int(i)), b = pick(int(i) - 1);
    return mix(b, a, clamp(x / w + .5, 0., 1.)) * 1.;
  }
  float e = min(x, duty - x);
  vec4 c = pick(int(i));
  c.a *= clamp(e / w + .5, 0., 1.) * step(-w, e);
  return c;
}

void main() {
  float px = D.x / res.x;
  vec2 s = gl_FragCoord.xy * px - .5 * D;
  float keep = alpha;

  vec2 cb = abs(turn(-clipRot) * (s - clipBox.xy)) - clipBox.zw;
  keep *= cover(max(cb.x, cb.y), px);
  if (maskMode > 0) {
    vec2 m = turn(-maskPlace.w) * (s - maskPlace.xy) / maskPlace.z;
    vec2 c = clamp(m, -.5 * D + 1., .5 * D - 1.);
    float d = (texture(T_mask, c / D + .5).r + length(m - c) - maskGrow) * maskPlace.z;
    keep *= maskMode == 1 ? cover(d, px) : 1. - cover(d, px);
  }
  if (keep <= 0.) { frag = vec4(0.); return; }

  float shrink; vec2 q = place(s, shrink);
  float f = px * shrink;
  vec2 e = max(crop.xy - q, q - crop.zw);
  keep *= cover(max(e.x, e.y), f);
  int cell = cellAt(q);
  if (cellBits >= 0 && ((cellBits >> min(cell, 30)) & 1) == 0) keep = 0.;
  if (keep <= 0.) { frag = vec4(0.); return; }

  vec3 rgb = vec3(0.); float a = 0.;
  int tag = byCell * cell;

  if (look == 0) {                       // the design's own ink layers
    bool plain = true;
    for (int k = 0; k < inks; k++) plain = plain && grow[k] == 0. && stroke[k] == 0.;
    for (int k = 0; k < inks; k++) {
      float v = inkAt(q, k);
      float c = fine == 1 ? smoothstep(.12, .8, v) : stroke[k] > 0. ? cover(abs(v - grow[k]) - .5 * stroke[k], f) : cover(v - grow[k], f);
      vec4 t = col[k]; c *= t.a;
      if (plain) { rgb += c * t.rgb; a += c; } else { rgb = mix(rgb, t.rgb, c); a = a + c - a * c; }
    }
    if (a > 1.) { rgb /= a; a = 1.; }
  } else if (look == 1) {                // solid: grow
    vec4 c = pick(tag);
    a = c.a * cover(silAt(q) - A.x, f); rgb = c.rgb * a;
  } else if (look == 2) {                // outlines: first offset, width, count, spacing
    float d = silAt(q);
    for (int i = 0; i < int(A.z); i++) {
      vec4 c = pick(tag + i); float v = c.a * cover(abs(d - A.x - float(i) * A.w) - .5 * A.y, f);
      rgb = mix(rgb, c.rgb, v); a = a + v - a * v;
    }
  } else if (look == 3) {                // contour rings: gap, duty, phase, exponent; range min, max, wobble, wobble size
    float d = silAt(q);
    if (B.z > 0.) d += B.z * (sin(q.x / B.w) * cos(q.y / B.w * 1.3) + .5 * sin(q.y / B.w * 2.1 + q.x / B.w * .7));
    float u = A.w == 1. ? d : sign(d) * pow(abs(d), A.w) * pow(200., 1. - A.w);
    vec4 c = bandColour(u / A.x - A.z, A.y, f / A.x + 1e-4);
    a = c.a * cover(B.x - d, f) * cover(d - B.y, f); rgb = c.rgb * a;
  } else if (look == 4) {                // stack of copies: step x, y, zoom per step, count; centre x, y, copies per colour, outline width
    for (int i = 0; i < int(A.w); i++) {
      float fi = float(i), z = pow(A.z, fi), sh;
      vec2 g = B.xy + (s - fi * A.xy - B.xy) / z;
      vec2 qi = place(g, sh);
      float d = silAt(qi), fi2 = px * sh / z;
      if (B.w > 0.) d = abs(d) - .5 * B.w;
      vec4 c = pick(byCell * cellAt(qi) + int(fi / max(B.z, 1.)));
      float v = c.a * cover(d, fi2) * (1. - a);
      rgb += c.rgb * v; a += v;
      if (a > .996) break;
    }
  } else if (look == 5) {                // line engraving: gap, duty, angle, phase; relief height, relief softness, region, second angle
    float d = silAt(q);
    if (B.z == 1.) keep *= cover(d, f);
    if (B.z == 2.) keep *= 1. - cover(d, f);
    float ang = B.z == 3. && d < 0. ? B.w : A.z;
    float h = B.x * (1. - exp(min(d, 0.) / max(B.y, 1.)));
    float t = (dot(q, vec2(cos(ang), sin(ang))) + h) / A.x + A.w;
    vec4 c = bandColour(t, A.y, 1.3 * f / A.x);
    a = c.a; rgb = c.rgb * a;
  } else if (look == 6) {                // dots: cell, radius, angle, mode (0 board, 1 grows inside, 2 ramp); ramp angle, ramp length, ramp phase
    mat2 r = turn(A.z); vec2 g = transpose(r) * q, id = floor(g / A.x), c0 = (id + .5) * A.x;
    float d = silAt(r * c0), size = A.y;
    int which = d < 0. ? 0 : 1;
    if (A.w == 1.) size *= smoothstep(A.x * .7, -A.x * 1.2, d);
    if (A.w == 2.) size *= .25 + .75 * (.5 + .5 * sin(dot(r * c0, vec2(cos(B.x), sin(B.x))) * TAU / B.y + B.z));
    vec4 c = which == 1 ? col[ncol - 1] : ncol > 2 ? col[wrap(byCell * cellAt(r * c0) + shift, ncol - 1)] : col[0];
    a = c.a * cover(length(g - c0) - size * A.x, f); rgb = c.rgb * a;
  } else if (look == 7) {                // mosaic of the ink layers: cell, gap
    vec2 id = floor(q / A.x), c0 = (id + .5) * A.x, g = abs(q - c0);
    for (int k = 0; k < inks; k++) if (inkAt(c0, k) < 0.) { rgb = col[k].rgb; a = col[k].a; }
    a *= cover(max(g.x, g.y) - .5 * A.x + .5 * A.y, f); rgb *= a;
  } else if (look == 8) {                // checkerboard pushed up by the letters: cell, phase x, phase y; relief, softness
    float d = silAt(q), h = 1. - exp(min(d, 0.) / max(B.y, 1.));
    vec2 g = vec2(dFdx(d), dFdy(d));
    vec2 u = (q * (1. - B.x * h)) / A.x + A.yz;
    vec2 w = clamp((abs(fract(u) - .5) * 2. - 0.) , 0., 1.);
    float m = mod(floor(u.x) + floor(u.y), 2.);
    vec4 c = pick(int(m)); a = c.a; rgb = c.rgb * a;
  } else if (look == 9) {                // rays from a point: count, duty, phase, twist; centre x, y, region (1 inside, 2 outside)
    float d = silAt(q);
    if (B.z == 1.) keep *= cover(d, f);
    if (B.z == 2.) keep *= 1. - cover(d, f);
    vec2 v = s - B.xy; float r = max(length(v), 1.);
    float t = (atan(v.y, v.x) / TAU + .5) * A.x + A.z + A.w * log(r);
    vec4 c = bandColour(t, A.y, px * A.x / (TAU * r) * (1. + abs(A.w)));
    a = c.a; rgb = c.rgb * a;
  } else {                               // flat colour
    a = col[0].a; rgb = col[0].rgb * a;
  }
  frag = vec4(rgb, a) * keep;
}
