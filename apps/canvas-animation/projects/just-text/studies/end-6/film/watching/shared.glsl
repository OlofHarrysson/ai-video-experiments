// Shared by the shaders of this section; stage.py puts it in front of each.
float edge(float d) { return clamp(.5 - d / max(fwidth(d), 1e-5), 0., 1.); }              // 1 where a level is below 0, one pixel soft however bent
float soft(float d, float w) { return clamp(.5 - d / max(w, 1e-5), 0., 1.); }
float stripes(float t, float duty) { float w = max(fwidth(t), 1e-5), x = fract(t), a = clamp(min(x, duty - x) / w + .5, 0., 1.), b = clamp((x - 1.) / w + .5, 0., 1.);
  return mix(max(a, b), duty, smoothstep(.35, .8, w)); }
vec3 lay(vec3 under, vec3 ink, float a) { return mix(under, ink, clamp(a, 0., 1.)); }
float ease(float x) { x = clamp(x, 0., 1.); return x * x * (3. - 2. * x); }
