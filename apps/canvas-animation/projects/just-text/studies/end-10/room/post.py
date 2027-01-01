"""EXR to PNG: bloom, soft shoulder, grain. post.py IN.exr OUT.png"""
import sys
import cv2, numpy as np, OpenEXR
LOOK={"halt":dict(bloom=.035),"domino":dict(bloom=.03),"test_domino":dict(bloom=.03),
      "drive":dict(bloom=.05),"crowd":dict(bloom=.10),"lock":dict(bloom=.08),"sign":dict(bloom=.05),"server":dict(bloom=.08),"seesaw":dict(bloom=.05),"clash":dict(bloom=.08)}                                         # scenes in daylight need less glow
def read(p):
    with OpenEXR.File(p) as f:
        c=f.channels(); k="RGBA" if "RGBA" in c else "RGB"; return np.array(c[k].pixels)[...,:3].astype(np.float32)
def develop(x, bloom=.16, seed=0, grain=.006, expo=1.):
    x=np.nan_to_num(x)*expo; h,w=x.shape[:2]
    b=np.zeros_like(x); c=np.minimum(x,12.)
    for k,(s,g) in enumerate([(h/180,.30),(h/60,.28),(h/22,.24),(h/8,.18)]):
        q=max(1,int(s/3)); y=cv2.resize(c,(w//q,h//q),interpolation=cv2.INTER_AREA); y=cv2.GaussianBlur(y,(0,0),s/q); b+=g*cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC)
    r,o=x[...,0],np.maximum(x[...,1],x[...,2]); dot=np.clip(1-o/(.16*r+1e-6),0,1)*np.clip((r-.5)/.5,0,1)      # the red full stop keeps its colour in any light
    x=x*(1-bloom)+b*bloom; x=x+(np.array([1.02,.0232,.0137],np.float32)-x)*(dot*.9)[...,None]
    # shoulder that keeps the hue: bright lamps go towards their own light tint, not grey
    m=x.max(2,keepdims=True); t=np.where(m<.7,m,.7+.3*(1-np.exp(-(m-.7)/.3*1.))); x=x*t/np.maximum(m,1e-6)
    over=np.clip((m-1.)/10.,0,1)*.35; x=x+(t-x)*over
    x=np.clip(x,0,1); x=np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)
    r=np.random.default_rng(seed); g=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),.7*h/1080+.01); x=x+(g*grain*1.6)[...,None]*(1-.6*x)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    x=read(sys.argv[1]); print(x.shape,x.max()); cv2.imwrite(sys.argv[2],develop(x)[...,::-1])
