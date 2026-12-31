# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Does the picture hit the drums? Change between frames on the drums against the average, for the clips of studies/end-5/contest and two earlier films.

    cd studies/end-5/contest && uv run --script ../../../tools/onbeat.py
"""
import json,numpy as np,cv2
H=json.load(open("../song.json"))["hits"]
def run(path,off):
    c=cv2.VideoCapture(path);fr=[]
    while True:
        ok,x=c.read()
        if not ok:break
        fr.append(cv2.resize(x,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32))
    fr=np.array(fr)[off:off+192];d=np.abs(np.diff(fr,axis=0)).mean((1,2,3))/255
    b=((np.arange(1376,1376+len(d))+1)/24-.413)*2.25
    k=np.array([h[0] for h in H["snare"] if 128.5<h[0]<146]); near=lambda ks:np.array([next(d[i] for i in range(len(b)) if b[i]>=x-.02) for x in ks if x<145.9])
    # peak in the two frames around each drum versus everywhere else
    first=lambda ks:np.array([d[max(0,j-0):j+1].max() for x in ks if x<145.9 for j in [int(np.argmax(b>=x-.02))]])
    s=np.array([h[0] for h in H["synth"] if h[1]>.45 and 128.3<h[0]<146])
    print(path.split("/")[-3][:8],"mean change %.3f | on drums %.3f | halves %.3f | synth %.3f"%(d.mean(),first(k).mean(),first(k-.5).mean(),first(s).mean()), "weak drums:",[round(float(x)) for x,v in zip(k,first(k)) if v<d.mean()])
for n in ("print","object","liquid"): run(f"{n}/output-film/clip.mp4",0)
run("../../end-4/output-film/rough-11.mp4",1375); run("../../end-1/output-film/rough-1-small.mp4",1375)
