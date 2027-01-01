"""The words on the ribbon of studies/end-10/output-takes/ribbon-1.png laid flat and sharpened: python ribbon_text.py -> ribbon-text.png (three rows, one above the other), ribbon-text.json (where each row's letters begin and end)"""
import json
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).parent; im = cv2.imread(str(HERE.parent.parent / "end-10/output-takes/ribbon-1.png")).astype(np.float32) / 255
g = cv2.resize(im[..., 1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); K = g.shape[1] / 1920
# edges of the ribbon in the picture, upper and lower point of the same place (1920 x 1080); the letters stand between a and b of its width
ROWS = [[((462, 148), (445, 283)), ((560, 117), (553, 262)), ((660, 89), (660, 236)), ((760, 64), (765, 213)), ((860, 44), (868, 192)), ((960, 30), (970, 177)), ((1060, 23), (1074, 166)), ((1150, 23), (1170, 161)), ((1215, 32), (1240, 170))],
        [((292, 401), (238, 612)), ((340, 400), (296, 604)), ((420, 396), (385, 592)), ((520, 381), (500, 578)), ((620, 363), (608, 564)), ((720, 348), (715, 549)), ((820, 336), (820, 536)), ((920, 323), (925, 523)), ((1020, 311), (1030, 513)), ((1120, 299), (1135, 505)), ((1220, 292), (1240, 501)), ((1320, 290), (1345, 502)), ((1420, 292), (1448, 512)), ((1500, 300), (1530, 533)), ((1562, 326), (1592, 566)), ((1604, 352), (1624, 590))],
        [((60, 664), (-20, 1078)), ((200, 692), (140, 1078)), ((340, 699), (300, 1076)), ((480, 700), (455, 1074)), ((620, 697), (605, 1069)), ((760, 694), (750, 1063)), ((900, 690), (895, 1055)), ((1040, 694), (1040, 1045)), ((1160, 706), (1165, 1037)), ((1280, 724), (1290, 1029)), ((1400, 742), (1412, 1012)), ((1500, 768), (1520, 980)), ((1540, 782), (1562, 956))]]
TALL = 1000; out, told = [], []
for row in ROWS:
    a, b = np.float32([p for p, _ in row]), np.float32([q for _, q in row]); mid = (a + b) / 2; tall = np.hypot(*(a - b).T)
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(mid, axis=0).T) / ((tall[1:] + tall[:-1]) / 2))]; wide = int(way[-1] * TALL)   # length in ribbon widths
    u = np.linspace(0, way[-1], wide); cs = lambda v: np.interp(u, way, v)
    sm = lambda v: cv2.GaussianBlur(np.float32(v)[None], (0, 0), 90, borderType=cv2.BORDER_REPLICATE)[0]
    ax, ay, bx, by = (sm(cs(v)) for v in (a[:, 0], a[:, 1], b[:, 0], b[:, 1])); t = np.linspace(0, 1, TALL, dtype=np.float32)[:, None]
    mx, my = (ax * (1 - t) + bx * t) * K, (ay * (1 - t) + by * t) * K
    f = cv2.remap(g, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); f = cv2.GaussianBlur(f, (0, 0), 7)
    m = np.clip((f - .5) * 14 + .5, 0, 1); m[:int(.03 * TALL)] = 0; m[int(.985 * TALL):] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8)); keep = [i for i in range(1, n) if st[i, 4] > 12000]; m *= np.isin(lab, keep) | (cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((5, 5))) > 0)
    xs = np.where(m.max(0) > .5)[0]; ys = np.where(m.max(1) > .5)[0]; told.append([int(xs[0]), int(xs[-1]), int(ys[0]), int(ys[-1]), wide]); out.append(m)
W = max(m.shape[1] for m in out); sheet = np.zeros((TALL * 3, W), np.float32)
for i, m in enumerate(out): sheet[i * TALL:(i + 1) * TALL, :m.shape[1]] = m
cv2.imwrite(str(HERE / "ribbon-text.png"), (sheet * 255).astype(np.uint8)); (HERE / "ribbon-text.json").write_text(json.dumps({"tall": TALL, "wide": W, "rows": told})); print(W, told)
