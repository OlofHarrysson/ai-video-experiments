// Only as much of a picture as has come out so far. way: how far along each place is, 0 to 1; done: how far it has come.
uniform sampler2D src, way; uniform float done;
vec4 picture(vec2 p) { return pic(src, p) * edge(pic(way, p).r - done); }
