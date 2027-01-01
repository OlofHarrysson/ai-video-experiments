// A bar between two posts dragged down by its middle: what is above it stretches, what is below is pressed together, the posts stand.
uniform sampler2D a; uniform float bar, top, foot, half_, by;   // heights of the bar and of the places that do not move, half the way between the posts, how far its middle hangs
vec4 picture(vec2 p) { float x = min(abs(p.x) / half_, 1.), w = by * (1. - x * x) * (1. - x * x), y = p.y;
  if (y > top && y < foot) y = y > bar + w ? foot - (foot - y) * (foot - bar) / (foot - bar - w) : top + (y - top) * (bar - top) / (bar + w - top);
  return vec4(picm(a, vec2(p.x, y)).rgb, 1.); }
