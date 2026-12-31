// A drawing's own box laid over a rectangle: c middle and h half size on screen; returns the distance in design pixels of the drawing.
float laid(sampler2D t, vec4 box, vec2 uv) { return sd(t, mix(box.xy, box.zw, uv)); }
// both edges in one: paper, letters, sharp at any size
vec3 two(vec3 paper, vec3 ink, float d) { float w = max(fwidth(d), .001); return mix(paper, ink, clamp(.5 - d / w, 0., 1.)); }
