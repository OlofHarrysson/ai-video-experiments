// The last line of a print comes off in its three transparent inks, each its own way, and the lines above it stay. `seam` runs between them, left to right.
uniform sampler2D a; uniform vec2 c_, m_, y_, seam[10];
float below(vec2 p) { float y = seam[9].y; for (int i = 8; i >= 0; i--) if (p.x < seam[i + 1].x) y = mix(seam[i].y, seam[i + 1].y, clamp((p.x - seam[i].x) / (seam[i + 1].x - seam[i].x), 0., 1.)); return smoothstep(-2., 2., p.y - y); }
vec3 ink(vec2 p, vec2 by) { vec2 q = p - by; return abs(q.x) > 1280. || abs(q.y) > 720. ? vec3(1.) : mix(vec3(1.), pic(a, q).rgb, below(q)); }
vec4 picture(vec2 p) { vec3 stay = mix(pic(a, p).rgb, vec3(1.), below(p)); return vec4(stay * vec3(ink(p, c_).r, ink(p, m_).g, ink(p, y_).b), 1.); }
