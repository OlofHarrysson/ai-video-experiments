vec3 lay(vec3 under, vec3 over_, float a) { return mix(under, over_, clamp(a, 0., 1.)); }
// one of two inks in stripes: t counts pairs, w is the pixel footprint in pairs, duty the share of the second ink
float stripe(float t, float duty, float w) { float x = fract(t); w = max(w, 1e-4); if (w > .6) return duty; float e = min(x, duty - x); float g = min(1. - x, 1.);
  return clamp(max(clamp(e / w + .5, 0., 1.) * step(-w, e), clamp(.5 - g / w, 0., 1.)), 0., 1.); }
float foot(float t) { return min(fwidth(t), 1.); }
// distances to the inks; an ink the drawing does not have is far away
vec4 pair(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 1., .5 * D - 1.); vec4 k = texture(t, c / D + .5); if (k.g == 0.) k.g = 1e4; return k + length(q - c); }
// a word with up to two inks laid over c; f is the pixel footprint in the design
vec3 inked(vec3 c, sampler2D t, vec2 q, float f, vec3 a, vec3 b) { vec4 k = pair(t, q); return lay(lay(c, a, cover(k.r, f)), b, cover(k.g, f)); }
