// ---- shared by the shaders of ruin
float tri(float x) { return abs(fract(x) - .5) * 4. - 1.; }                                  // zigzag, -1 to 1
float jag(float x, float seed) { return (noise(vec2(x / 210., seed)) - .5) * 190. + (noise(vec2(x / 46., seed + 7.)) - .5) * 60. + (noise(vec2(x / 13., seed + 3.)) - .5) * 20.; }
float stripes(float x, float f) { return clamp((.25 - abs(fract(x) - .5)) / f + .5, 0., 1.); } // half on, half off; f is the pixel size in periods
