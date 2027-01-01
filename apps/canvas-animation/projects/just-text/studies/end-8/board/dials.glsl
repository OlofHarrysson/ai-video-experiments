// Round parts of a picture turn. dials: centre, outer radius, angle; rims: inner radius, and height against width of that ring
uniform sampler2D a; uniform vec4 dials[8]; uniform vec2 rims[8]; uniform int n;
vec4 picture(vec2 p) { vec2 q = p; for (int i = 0; i < n; i++) { vec2 v = (p - dials[i].xy) / vec2(1., rims[i].y); float r = length(v); if (r < dials[i].z && r > rims[i].x) q = dials[i].xy + turn(-dials[i].w) * v * vec2(1., rims[i].y); } return vec4(picm(a, q).rgb, 1.); }
