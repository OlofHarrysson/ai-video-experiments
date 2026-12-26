# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Check Astra's claims on frames and sound; build the half-second strip. usage: check-claims.py REF V016 V010 OUT.png"""
import sys, subprocess, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFont
ref, b, c, out = sys.argv[1:]
def fr(v, a, t, w=320, h=180):
    r = subprocess.run(["ffmpeg","-v","quiet","-ss",str(a),"-i",v,"-t",str(t),"-vf",f"scale={w}:{h}","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
def shape(x):
    s = gaussian_filter(x.max(2).astype(np.float32), 1.5); return (s-s.mean())/(s.std()+1e-6)
def stats(n, F):
    lum = F.mean((1,2,3)); sh = [shape(x) for x in F]
    same = np.array([(p*q).mean() > .75 for p, q in zip(sh, sh[1:])]); step = np.abs(np.diff(lum))/(np.maximum(lum[1:], lum[:-1])+1e-6)
    sign = np.sign(np.diff(lum)); flip = np.r_[False, sign[1:]*sign[:-1] < 0]
    print(f"{n:22s} frames {len(F):4d} | layout replaced {1-same.mean():4.0%} | same layout, brightness jumps >20% {(same&(step>.2)).mean():4.0%} | nearly still {(same&(step<.03)).mean():4.0%} | brightness reverses direction every frame {flip.mean():4.0%}")
stats("ETV 0:20-0:40", fr(ref,20,20)); stats("ETV 1:25-1:45", fr(ref,85,20)); stats("ETV 1:51-2:11", fr(ref,111,20.8)); stats("v016", fr(b,0,6)); stats("v010", fr(c,0,10))
y = np.frombuffer(subprocess.run(["ffmpeg","-v","quiet","-i",ref,"-vn","-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout, np.float32)
db = lambda s,e: 20*np.log10(np.sqrt((y[int(s*22050):int(e*22050)]**2).mean())+1e-9)
print("dB: 60-65 %.0f | 65.7-66.9 %.0f | 67-72 %.0f | 125-131 %.0f | 132-134.4 %.0f" % (db(60,65),db(65.7,66.9),db(67,72),db(125,131),db(132,134.4)))
low = lambda s,e: (lambda q: 10*np.log10((np.abs(np.fft.rfft(q))[:int(120*len(q)/22050)]**2).sum()/len(q)**2+1e-12))(y[int(s*22050):int(e*22050)])
print("bass <120 Hz dB:", [f"{s}s {low(s,s+5):.0f}" for s in range(65,130,5)])
W,H=400,170; im=Image.new("RGB",(6*W,4*H+2*54),(0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",28)
for k,(v,a,t,ww,hh) in enumerate([(ref,112.68,"Enter the Void: 12 consecutive frames (half a second), one name",W-8,int((W-8)*544/1280)),(b,1.0,"Our October cut: 12 consecutive frames (half a second), one word",int((H-8)*16/9),H-8)]):
    y0=k*(2*H+54); d.rectangle((0,y0,6*W,y0+46),fill=(45,45,45)); d.text((14,y0+8),t,font=f,fill="white")
    for i,x in enumerate(fr(v,a,.6,ww//2*2,hh//2*2)[:12]): im.paste(Image.fromarray(x),(i%6*W+(W-ww)//2,y0+54+i//6*H+(H-hh)//2))
im.save(out)
