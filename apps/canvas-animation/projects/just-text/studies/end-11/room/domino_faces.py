"""The lettering of the two kinds of dominoes, laid flat out of the drawing: uv run --no-project --with numpy --with opencv-python-headless python domino_faces.py"""
from pathlib import Path
import cv2, numpy as np
HERE=Path(__file__).parent; a=cv2.imread(str(HERE/"../../end-10/output-takes/last_domino-2.png")); k=a.shape[1]/1920
def face(quad,rect,w,h,name,soft,lo=.30,only=(0,0,1,1)):
    """quad: corners in the drawing, rect: where they lie on the face (shares of its width and height), only: nothing outside of this is lettering"""
    W,H=w*2,h*2; x0,y0,x1,y1=rect; m=cv2.getPerspectiveTransform(np.float32(quad)*k,np.float32([[x0*W,y0*H],[x1*W,y0*H],[x1*W,y1*H],[x0*W,y1*H]])); t=cv2.warpPerspective(a,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    l=cv2.GaussianBlur(cv2.cvtColor(t,cv2.COLOR_BGR2GRAY).astype(np.float32)/255,(0,0),soft*2); ink=np.clip((lo-l)/.06+.5,0,1)
    n,lab,st,c=cv2.connectedComponentsWithStats((ink>.5).astype(np.uint8)); keep=np.zeros(n,bool)
    for i in range(1,n): keep[i]=st[i,4]>900 and x0*W-W*.03<c[i][0]<x1*W+W*.03 and y0*H-H*.02<c[i][1]<y1*H+H*.02
    ink=ink*cv2.dilate(keep[lab].astype(np.uint8),np.ones((9,9),np.uint8)); a0,b0,a1,b1=(int(v*q) for v,q in zip(only,(W,H,W,H))); z=np.zeros_like(ink); z[b0:b1,a0:a1]=1; ink*=z; cv2.imwrite(str(HERE/name),(cv2.resize(ink,(w,h),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8))
face([(901,318),(1318,251),(1948,801),(1376,1048)],(0,0,1,1),1500,2040,"domino-first.png",2.2); face([(677,470),(893,392),(848,592),(613,692)],(.09,.27,.91,.88),1100,1550,"domino-last.png",3.2,.27,(0,.262,.935,1))
for name,wall in (("domino-first",11),("domino-last",17)):              # how deep the letters are cut: the walls slope down over `wall` pixels
    a=cv2.imread(str(HERE/f"{name}.png"),0); d=cv2.distanceTransform((a>127).astype(np.uint8),cv2.DIST_L2,5); t=np.clip(d/wall,0,1); cv2.imwrite(str(HERE/f"{name}-cut.png"),(cv2.GaussianBlur(t*t*(3-2*t),(0,0),1.6)*255+.5).astype(np.uint8))
