// Pulling back from one picture until it is one of many on a wall. cells: how many side by side and above each other on the sheet; mine: the place of `a` there;
// across: how many pictures fit into the width of the frame; the sheet repeats for ever
uniform sampler2D a, sheet; uniform vec2 cells, mine, centre; uniform float across, gapx;
vec4 picture(vec2 p) { vec2 u = (p - centre) / D * across + .5 + centre / D, i = floor(u), f = fract(u), e = min(f, 1. - f) * D / across;
  vec2 dx = dFdx((p - centre) / D * across), dy = dFdy((p - centre) / D * across); vec2 far = i + vec2(floor((i.y + mine.y) / cells.y) * 3., 0.); vec2 c = mod(mine + far, cells);
  vec3 x = i == vec2(0.) ? textureGrad(a, f, dx, dy).rgb : textureGrad(sheet, (c + clamp(f, .003, .997)) / cells, dx / cells, dy / cells).rgb;
  return vec4(x * step(gapx, min(e.x, e.y)), 1.); }
