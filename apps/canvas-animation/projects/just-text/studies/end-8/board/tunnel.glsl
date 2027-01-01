// The picture inside itself without end, falling towards `centre`. deep: how far we have fallen; ratio: size of each copy against the one before it
uniform sampler2D a, b; uniform vec2 centre; uniform float deep, ratio, dim, lean;
vec4 picture(vec2 p) { vec3 c = vec3(0.); float s = pow(ratio, 1. - fract(deep)); int k0 = int(floor(deep));
  for (int k = 0; k < 9; k++) { float z = s * pow(ratio, float(k) - 1.); vec2 q = turn(-lean * (float(k) - fract(deep))) * (p - centre) / z + centre; 
    if (max(abs(q.x) / 1280., abs(q.y) / 720.) > 1.) break; vec2 g = q / D + .5; vec3 x = ((k + k0) % 2 == 0 ? textureLod(a, g, 0.).rgb : textureLod(b, g, 0.).rgb); c = x * pow(dim, float(k)); }
  return vec4(c, 1.); }
