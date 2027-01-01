// What the shaders of the board share: the place of a point in the drawing, and inks.
vec3 gamma(vec3 c) { return pow(max(c, 0.), vec3(1. / 2.2)); }
float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
vec2 unmove(vec2 p, vec2 at, vec2 pivot, vec2 zoom, float rot) { return turn(-rot) * (p - at - pivot) / zoom + pivot; }
float dist(sampler2D t, vec2 q) { vec2 c = clamp(q, -.5 * D + 2., .5 * D - 2.); return texture(t, c / D + .5).r + .0 * length(q - c); }
vec2 normal(sampler2D t, vec2 q) { float e = 6.; vec2 g = vec2(dist(t, q + vec2(e, 0)) - dist(t, q - vec2(e, 0)), dist(t, q + vec2(0, e)) - dist(t, q - vec2(0, e))); return g / max(length(g), 1e-3); }
