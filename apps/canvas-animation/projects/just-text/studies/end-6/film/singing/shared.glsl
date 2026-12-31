// Shared by every shader of the singing.
float edge(float d) { return clamp(.5 - d / max(fwidth(d), 1e-5), 0., 1.); }              // crisp however the space under it is bent
float hard(float d, float k) { return clamp(.5 - d * k / px, 0., 1.); }                   // the same when the local size k is known
float stripes(float t, float duty) { float w = max(fwidth(t), 1e-5), x = fract(t), a = clamp(min(x, duty - x) / w + .5, 0., 1.), b = clamp((x - 1.) / w + .5, 0., 1.);
  return mix(max(a, b), duty, smoothstep(.35, .8, w)); }
vec3 lay(vec3 under, vec3 ink, float a) { return mix(under, ink, clamp(a, 0., 1.)); }
// how much of each plate is at a place: black, white in x and y, then red, green, blue
vec2 kw(vec4 c) { float w = min(c.r, min(c.g, c.b)); return vec2(max(0., 1. - w - (c.r - w) - (c.g - w) - (c.b - w)), w); }
vec3 rgb5(vec4 c) { return c.rgb - min(c.r, min(c.g, c.b)); }
