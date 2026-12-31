// One picture inside a box of another. box: left, top, right, bottom.
uniform sampler2D src, inside; uniform vec4 box;
vec4 picture(vec2 p) { vec2 e = max(box.xy - p, p - box.zw); return mix(pic(src, p), pic(inside, p), cover(max(e.x, e.y), px)); }
