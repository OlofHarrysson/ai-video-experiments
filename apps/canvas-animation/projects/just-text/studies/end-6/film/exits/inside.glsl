// Only what is inside a box: x, y, half width, half height.
uniform sampler2D src; uniform vec4 box;
vec4 picture(vec2 p) { return pic(src, p) * cover(boxd(p - box.xy, box.zw), px); }
