// Light runs along a picture: in rings round a point, or outwards from the letters.
uniform sampler2D a, field; uniform vec2 centre; uniform float gap, run, deep, by; uniform vec2 at, pivot, zoom; uniform float rot;   // by: 0 rings round the centre, 1 distance from the letters
vec4 picture(vec2 p) { float d = by > .5 ? abs(dist(field, unmove(p, at, pivot, zoom, rot))) : length(p - centre), w = fract(d / gap - run), s = pow(1. - w, 3.) + smoothstep(.94, 1., w); return vec4(pic(a, p).rgb * (1. - deep + deep * 2.6 * s), 1.); }
