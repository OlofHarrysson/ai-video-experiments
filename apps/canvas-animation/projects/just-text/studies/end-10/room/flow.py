"""flow.py SHAPES.json OUT.png START_X START_Y [gap]: how far the light has run along the strokes when it reaches each point, in pixels; brightness of a 16-bit picture, the longest way in OUT.json.
Shapes that do not touch are entered one after the other, from left to right, at their point nearest to what is already lit."""
import json, sys
import cv2, numpy as np
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
src,out,sx,sy=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); K=.5
W,H=1280,720; mask=np.zeros((H,W),np.uint8)
parts=[p for p in json.load(open(src)) if p["box"][2]>200 and p["box"][2]<2400 or p["box"][3]>100 and p["box"][2]<2400]
parts=[p for p in parts if p["box"][2]>130]
for p in parts: cv2.fillPoly(mask,[np.round(np.array(r)*K*16).astype(np.int32) for r in p["rings"]],1,shift=4)
n,lab=cv2.connectedComponents(mask); T=np.full((H,W),np.inf); order=sorted(range(1,n),key=lambda i:np.where(lab==i)[1].min()); print(n-1,"shapes")
base=0; lit=None
for i in order:
    ys,xs=np.where(lab==i)
    if len(xs)<200: continue
    if lit is None: k=np.argmin((xs-sx*K)**2+(ys-sy*K)**2); start=(ys[k],xs[k]); t0=0
    else:
        d,(iy,ix)=nd.distance_transform_edt(~lit,return_indices=True); k=np.argmin(d[ys,xs]); start=(ys[k],xs[k]); t0=T[iy[start],ix[start]]+d[start]
    c=np.where(lab==i,1.,-1); m=MCP_Geometric(c); t,_=m.find_costs([start]); T=np.where(lab==i,t+t0,T); lit=np.isfinite(T)
# beyond the edges: the value of the nearest lit point, so that nothing bleeds
_,(iy,ix)=nd.distance_transform_edt(~np.isfinite(T),return_indices=True); T=T[iy,ix]; T=cv2.GaussianBlur(T.astype(np.float32),(0,0),1.2)
top=float(T.max()); cv2.imwrite(out,(T/top*65535).astype(np.uint16)); px=top/K
# where the head of the light is at each moment
tab=[]
for a in np.linspace(0,1,61):
    s=(np.abs(T/top-a)<.012)&(mask>0); y,x=np.where(s); tab.append([round(a,4),round(float(x.mean())/K,1),round(float(y.mean())/K,1)] if len(x) else [round(a,4),None,None])
json.dump({"longest":px,"head":tab},open(out.replace(".png",".json"),"w")); print("longest way",px)
v=(T/top*mask*235+20*mask).astype(np.uint8); v=cv2.applyColorMap(v,cv2.COLORMAP_TURBO)*mask[...,None]; cv2.imwrite(out.replace(".png","-view.jpg"),v)
