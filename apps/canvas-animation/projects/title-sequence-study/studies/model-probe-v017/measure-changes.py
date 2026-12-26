import sys,subprocess,numpy as np
from scipy.ndimage import gaussian_filter
def frames(f,ss,t,w=320,h=180):
    b=subprocess.run(['ffmpeg','-v','quiet','-ss',str(ss),'-t',str(t),'-i',f,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(float)
def shape(x):
    m=gaussian_filter(x.max(2),1.5)   # brightest channel: colour/dimming changes largely cancel after normalising
    return None if x.max()<25 else (m-m.mean())/(m.std()+1e-6)
for name,f,ss,t in [l.split('|') for l in sys.argv[1:]]:
    F=frames(f,float(ss),float(t)); last=None;n=0;held=[];run=0;black=0
    prev=None
    for x in F:
        s=shape(x)
        if s is None: black+=1; run+=1; continue
        if last is None or (s*last).mean()<0.6:
            n+=1; held.append(run); run=0; last=s
        else: last=s
        run+=1
    held.append(run)
    print(f"{name:12s} {len(F)} frames {float(t):.0f}s  new layouts {n}  per sec {n/float(t):.1f}  black {black/len(F):.0%} longest hold {max(held)/24:.2f}s median hold {np.median(held[1:])/24:.2f}s")
