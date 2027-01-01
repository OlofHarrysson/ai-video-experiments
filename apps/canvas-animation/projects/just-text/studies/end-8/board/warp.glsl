// A picture pulled out of shape: turned round a point, blown up there, sucked into it, trembling in heat.
uniform sampler2D a; uniform vec2 centre; uniform float reach, lens, swirl, drain; uniform vec4 heat;   // heat: how far, size of the waves, time, drift upwards
uniform float edge, fray; uniform vec3 beyond;                                                           // edge 1: mirrored beyond the frame, 0: the colour `beyond`, its border torn into strands up to `fray` long
vec4 picture(vec2 p) {
  vec2 v = p - centre; float r = max(length(v), 1.), e = exp(-r * r / (reach * reach));
  v = turn(-swirl * exp(-r / reach) - drain * 3.e5 / (r * r + 4.e4)) * v; v *= 1. - lens * e; v *= sqrt(r * r + drain * 1.e6) / r;
  if (heat.x != 0.) { vec2 h = p / heat.y + vec2(0., heat.z * heat.w); v += heat.x * (vec2(noiseXYZ(vec3(h, heat.z)), noiseXYZ(vec3(h + 31., heat.z))) - .5) * 2.; }
  vec2 q = centre + v; vec3 c = picm(a, q).rgb;
  if (edge < .5) { vec2 in_ = vec2(1280., 720.) - abs(q), torn = fray * vec2(pow(noise(vec2(q.y / 11., 3.)), 2.) * 1.6, pow(noise(vec2(q.x / 11., 8.)), 2.) * .5); if (in_.x < torn.x || in_.y < torn.y) c = beyond; }
  return vec4(c, 1.); }
