// A moth from above. fold: how far the left and the right wings are lifted towards us (radians); the body lies over them. hinge: where they join.
uniform sampler2D src; uniform vec2 fold; uniform float hinge, zoom, rot, seed; uniform vec2 pivot;
float body(vec2 q) {                                       // 1 where the animal itself is
  float y = q.y, x = abs(q.x - hinge); float w = y < -300. ? mix(150., 262., smoothstep(-560., -400., y)) : y < 60. ? mix(262., 120., smoothstep(-300., 60., y)) : mix(118., 40., smoothstep(200., 690., y));
  return smoothstep(w + 14., w - 14., x);
}
float feelers(vec2 q) { return smoothstep(-524., -540., q.y) * smoothstep(560., 540., abs(q.x - hinge)); }
vec4 picture(vec2 p) {
  vec2 q = pivot + turn(-rot) * (p - pivot) / zoom; float side = q.x < hinge ? 0. : 1., a = side < .5 ? fold.x : fold.y;
  float c = cos(a), s = sin(a), x = abs(q.x - hinge), eye = 5200.;            // the wing is a flat plate that turns round the hinge; we look straight down on it
  float u = x * eye / (c * eye + s * x), near_ = eye / (eye - s * u); vec2 w = vec2(hinge + (side < .5 ? -u : u), (q.y + 200.) / near_ - 200.);
  vec3 wing = drawing(src, boil(w, seed)) * (1. - max(body(w), feelers(w))) * (.35 + .65 * c + .9 * s * smoothstep(300., 1250., u));   // darker as it turns away, its tip catches the lamp
  vec3 trunk = drawing(src, boil(q, seed)); float b = body(q);
  wing *= mix(1., .35 + .65 * smoothstep(0., 330., x), clamp(s * 1.4, 0., 1.));                                         // the shadow of the wings on themselves
  return vec4(max(mix(wing, trunk, b), trunk * feelers(q)), 1.);
}
