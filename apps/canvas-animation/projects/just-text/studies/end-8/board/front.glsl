// The picture grows out of its letters: shown up to `reach` pixels from them; the front glows. Or (by = 1) up to `reach` from a point, or (by = 2) from left to right.
uniform sampler2D a, field; uniform vec2 at, pivot, zoom, centre; uniform float rot, reach, soft, by, glow; uniform vec3 under;
vec4 picture(vec2 p) { float d = by < .5 ? dist(field, unmove(p, at, pivot, zoom, rot)) : by < 1.5 ? length(p - centre) : p.x + 1280. + .25 * p.y; d += soft * (noise(p / 90.) - .5);
  float k = smoothstep(reach, reach - soft, d); vec3 c = pic(a, p).rgb; return vec4(mix(under, c * (1. + glow * exp(-abs(d - reach + soft) / (soft * 2.))), k), 1.); }
