// A wall and a table top.
uniform vec3 wall_, top_; uniform float y;
vec4 picture(vec2 p) { return vec4(mix(top_, wall_, cover(p.y - y, px)), 1.); }
