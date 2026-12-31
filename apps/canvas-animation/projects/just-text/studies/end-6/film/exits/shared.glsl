// Three inks and lettering fitted into rectangles, for every shader of this section.
const vec3 W = vec3(1.), K = vec3(0.), R = vec3(1., .0232, .0137);
vec3 three(int i) { i = ((i % 3) + 3) % 3; return i == 0 ? W : i == 1 ? K : R; }
// place on screen -> place in the word, when the word's box is stretched over at +- h
vec2 into(vec4 box, vec2 p, vec2 at, vec2 h) { return (p - at) / (h / (.5 * (box.zw - box.xy))) + .5 * (box.xy + box.zw); }
float fitd(sampler2D t, vec4 box, vec2 p, vec2 at, vec2 h) { vec2 k = h / (.5 * (box.zw - box.xy)); return sd(t, into(box, p, at, h)) * min(k.x, k.y); }
vec4 fiti(sampler2D t, vec4 box, vec2 p, vec2 at, vec2 h) { vec2 k = h / (.5 * (box.zw - box.xy)); return inks(t, into(box, p, at, h)) * min(k.x, k.y); }
float boxd(vec2 p, vec2 h) { vec2 e = abs(p) - h; return max(e.x, e.y); }
float roundd(vec2 p, vec2 h, float r) { vec2 e = abs(p) - h + r; return length(max(e, 0.)) + min(max(e.x, e.y), 0.) - r; }
float oct(vec2 p) { p = abs(p); return max(max(p.x, p.y), (p.x + p.y) * .70710678); }
float stripe(float t, float w) { return clamp((.25 - abs(fract(t) - .5)) / w + .5, 0., 1.); }
vec3 lay(vec3 under, vec3 over_, float a) { return mix(under, over_, clamp(a, 0., 1.)); }
