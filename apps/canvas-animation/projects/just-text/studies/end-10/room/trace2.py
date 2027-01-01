"""trace2.py DRAWING OUT.json MODE [y_max] : dark = black shapes on light; glow = bright saturated shapes on black. Outlines in 2560x1440 pixels."""
import json, sys
import cv2, numpy as np
from skimage import measure
src,out,mode=sys.argv[1:4]; ymax=int(sys.argv[4]) if len(sys.argv)>4 else 1440; level=float(sys.argv[5]) if len(sys.argv)>5 else .5
x=cv2.imread(src).astype(np.float32)/255; x=cv2.resize(x,(2560,1440),interpolation=cv2.INTER_CUBIC)
v=x.max(2)
g=1-cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) if mode=="dark" else v
g=cv2.GaussianBlur(g,(0,0),1.6); g[ymax:]=0
m=(g>level).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m); parts=[]
for i in range(1,n):
    if st[i][4]<1500: continue
    k=cv2.dilate((lab==i).astype(np.uint8),np.ones((5,5),np.uint8)); q=np.pad(np.where(k>0,g,0),2); rings=[]
    for r in measure.find_contours(q,level):
        r=r[:,::-1]-2; a=.5*np.sum(r[:-1,0]*r[1:,1]-r[1:,0]*r[:-1,1])
        if abs(a)<250: continue
        rings.append((abs(a),measure.approximate_polygon(r,.5)[:-1].round(2).tolist()))
    rings.sort(key=lambda t:-t[0]); parts.append({"box":[int(z) for z in st[i][:4]],"rings":[r for _,r in rings]})
parts.sort(key=lambda p:p["box"][0]); json.dump(parts,open(out,"w")); print(len(parts),[(p["box"],len(p["rings"]),sum(map(len,p["rings"]))) for p in parts])
