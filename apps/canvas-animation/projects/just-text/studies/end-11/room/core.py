"""How far inside a stroke a point lies, as a picture for lamps that are brighter in the middle: python core.py SHAPES.json OUT.png [half stroke in pixels]"""
import json, sys
import cv2, numpy as np
shapes, out, half = sys.argv[1], sys.argv[2], float((sys.argv[3:] or [34])[0])
m = np.zeros((1440, 2560), np.uint8)
cv2.fillPoly(m, [np.int32(np.float32(r) * 16) for q in json.load(open(shapes)) if q["box"][2] > 200 for r in q["rings"]], 255, cv2.LINE_AA, 4)
d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5); v = np.clip(d / half, 0, 1); v = cv2.GaussianBlur(v * v * (3 - 2 * v), (0, 0), 3)
cv2.imwrite(out, (v * 65535 + .5).astype(np.uint16))
