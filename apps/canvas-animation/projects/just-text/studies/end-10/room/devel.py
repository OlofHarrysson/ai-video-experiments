"""devel.py OUT.jpg COLS WIDTH IN.exr ..: develops frames and lays them side by side"""
import sys; from concurrent.futures import ThreadPoolExecutor
from PIL import Image; from pathlib import Path; from post import read, develop, LOOK
out,c,w,*f=sys.argv[1:]; c=int(c); w=int(w); h=w*9//16
with ThreadPoolExecutor(6) as p: ims=list(p.map(lambda q:Image.fromarray(develop(read(q),**LOOK.get(Path(q).resolve().parent.name,{}))).resize((w,h),Image.LANCZOS),f))
S=Image.new("RGB",(c*(w+4),-(-len(f)//c)*(h+4)),(70,70,70))
for i,m in enumerate(ims): S.paste(m,(i%c*(w+4),i//c*(h+4)))
S.save(out,quality=91)
