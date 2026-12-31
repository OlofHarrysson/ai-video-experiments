// A drawing in five plates (see paint.glsl), printed in any inks while it is pushed, turned, bent, swirled, blown up or stretched. Edges stay sharp however large it gets.
uniform sampler2D src;
uniform vec3 k_, w_, r_, g_, b_, k2, w2, r2, g2, b2;   // the second five are used inside `zone`: middle x and y in the drawing, half its width and height (height below 0: a disc of radius z)
uniform vec4 zone;
uniform vec2 at, pivot, zoom; uniform float rot;       // rot > 0 turns clockwise
uniform vec4 swirl, swirl2;                            // x, y, reach, turns in the middle; a reach below 0 ends sooner and leaves the rest alone
uniform vec4 dial;                                     // x, y, radius, turns: a disc of the drawing turns like a knob
uniform vec4 bulge, bulge2;                            // x, y, reach, how much bigger the middle gets (below 0: smaller)
uniform vec4 wave; uniform vec2 from;                  // how far, length, phase, 0 rows slide sideways or 1 columns slide up and down; it begins at height from.x and is full at from.y
uniform vec4 crop;                                     // left, top, right and bottom of the part that is printed, when right is more than left; the rest is see-through
uniform float see[5];                                  // 1: this plate (black, white, red, green, blue) is not printed but see-through
uniform vec4 rest;                                     // the ink round the drawing when w is 1; else its edge goes on for ever
uniform vec4 pull;                                     // right of x everything is stretched so many times, and gets thinner round height z by w
vec2 blown(vec2 q, vec4 b) { vec2 v = q - b.xy; return b.w == 0. ? q : b.xy + v / (1. + b.w * exp(-dot(v, v) / (b.z * b.z))); }
vec2 swirled(vec2 q, vec4 s) { vec2 v = q - s.xy; return s.w == 0. ? q : s.xy + turn(-TAU * s.w * (s.z > 0. ? exp(-length(v) / s.z) : exp(-pow(length(v) / s.z, 4.)))) * v; }
vec4 picture(vec2 p) {
  vec2 q = pivot + turn(-rot) * (p - at - pivot) / zoom;
  if (pull.y > 0. && q.x > pull.x) { float far = q.x - pull.x; q.x = pull.x + far / pull.y; q.y = pull.z + (q.y - pull.z) * (1. + pull.w * smoothstep(0., 700., far)); }
  if (dial.w != 0. && length(q - dial.xy) < dial.z) q = dial.xy + turn(-TAU * dial.w) * (q - dial.xy);
  q = blown(blown(q, bulge), bulge2); q = swirled(swirled(q, swirl), swirl2);
  if (wave.x != 0.) { float full = from.x == from.y ? 1. : smoothstep(from.x, from.y, q.y); if (wave.w < .5) q.x += full * wave.x * sin(q.y / wave.y * TAU + wave.z); else q.y += full * wave.x * sin(q.x / wave.y * TAU + wave.z); }
  vec4 c = pic(src, q); float w = min(c.r, min(c.g, c.b)); vec3 s = c.rgb - w; float k = 1. - w - s.r - s.g - s.b;
  float size = max(length(dFdx(q)), length(dFdy(q))), sharp = clamp(1.2 / max(size, 1e-4), 1., 24.);
  float K = clamp((k - .5) * sharp + .5, 0., 1.), W = clamp((w - .5) * sharp + .5, 0., 1.); vec3 S = clamp((s - .5) * sharp + .5, 0., 1.);
  float all = max(K + W + S.r + S.g + S.b, 1e-3);
  vec2 z = abs(q - zone.xy) - zone.zw; bool in_ = zone.z > 0. && (zone.w < 0. ? length(q - zone.xy) < zone.z : max(z.x, z.y) < 0.);
  vec3 o = in_ ? k2 * K + w2 * W + r2 * S.r + g2 * S.g + b2 * S.b : k_ * K + w_ * W + r_ * S.r + g_ * S.g + b_ * S.b;
  o /= all;
  if (rest.w > 0.) { vec2 e = abs(q) - .5 * D; o = mix(o, rest.rgb, clamp(max(e.x, e.y) / max(size, 1e-4) + .5, 0., 1.)); }
  float a = 1. - (see[0] * K + see[1] * W + see[2] * S.r + see[3] * S.g + see[4] * S.b) / all;
  if (crop.z > crop.x) { vec2 e = max(crop.xy - q, q - crop.zw); a *= clamp(.5 - max(e.x, e.y) / max(size, 1e-4), 0., 1.); }
  if (a < 1.) { vec3 c = (in_ ? k2 : k_) * K * (1. - see[0]) + (in_ ? w2 : w_) * W * (1. - see[1]) + (in_ ? r2 : r_) * S.r * (1. - see[2]) + (in_ ? g2 : g_) * S.g * (1. - see[3]) + (in_ ? b2 : b_) * S.b * (1. - see[4]);
    float ink = K * (1. - see[0]) + W * (1. - see[1]) + S.r * (1. - see[2]) + S.g * (1. - see[3]) + S.b * (1. - see[4]); o = c / max(ink, 1e-3) * a; }
  return vec4(o, a);
}
