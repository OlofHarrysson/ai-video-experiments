// Columns of the picture slide down, each at its own speed; where a column has left, the one colour `behind` shows.
uniform sampler2D a; uniform float wide, far, seed; uniform vec3 behind;
vec4 picture(vec2 p) { float c = floor(p.x / wide), h = noise(vec2(c * .13, seed)) * .6 + hash(vec2(c, seed)) * .4, y = p.y - far * h * h; return vec4(y < -720. ? behind : pic(a, vec2(p.x, y)).rgb, 1.); }
