"""NOT ME: small white ME. in pink light; its shadow on the wall says something else."""
import json, math, bpy
from pathlib import Path
HERE=Path(__file__).parent
WX=15.6/2490; WZ=2.12/560
def build(R):
    R.scene.cycles.diffuse_bounces=1
    parts=json.load(open(HERE/"not_me.json"))
    wall=R.principled("wall","#B9B4C8",rough=.75,spec=.2,bump=.12,scale=5); W=R.plane("wall",(90,24),wall,(20,0,12),(math.pi/2,0,0))
    floor=R.principled("floor","#A69CAE",rough=.5,spec=.35,bump=.1,scale=6,rough_noise=.06); F=R.plane("floor",(90,60),floor,(20,-30,0))
    # the shadow's letters stand close to the wall and are seen by nobody
    no=R.principled("no","#000000",rough=1,spec=0); R.sh=[]
    for i,p in enumerate(parts):
        x0=p["box"][0]; ob=R.shadow_only(R.outline(f"s{i}",p["rings"],no,lambda x,y:((x-x0)*WX,(1008-y)*WZ),depth=.01,bevel=0)); ob.location=((x0-36)*WX,-.32,0); R.sh.append(ob)
    white=R.principled("white","#FFFFFF",rough=.42,spec=.4); R.me=bpy.data.objects.new("me",None); R.add(R.me); k=.52/560
    M=[]
    for i,p in enumerate(parts[3:]):
        ob=R.outline(f"m{i}",p["rings"],white,lambda x,y:((x-1536)*k,(1009-y)*k),depth=.34,bevel=.006); ob.parent=R.me; M.append(ob)
    R.me.location=(1.43,-2.37,0); R.me.rotation_euler=(0,0,math.radians(-47.2+9)); R.me.scale=(1.08,)*3
    R.red=R.lamp_material("red","#FF1A10",1.9,4,side=1); R.dot=R.ball("dot",.085,(2.24,-3.06,.085),R.red)
    R.blue=R.bulb("blue",.16,5200,"#0A1CFF",(5.5,-9.5,3.2))
    R.pink=R.area("pink",(.9,1.2),130,"#FF10B8",(5.4,-5.2,1.1),(1.9,-1.9,.1),spread=120); R.only(R.pink,[F,R.dot,*M],[*M,R.dot,F])
    R.key=R.area("key",(.35,.35),21,"#FFD2F4",(3.3,-4.9,1.5),(1.9,-2.6,.3),spread=50); R.only(R.key,M,M)
    R.far=R.area("far",(4,2.),150,"#FF10C0",(17.5,-2.4,.9),(14.5,0,.7),spread=120); R.only(R.far,[W],[F])
    R.camera((-.974,-3.748,1.),(0,0,0),mm=28)
YAW=math.radians(42.8)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def up(u):                                                             # jumps up from the floor, a little too far, and settles
    return 0 if u<0 else 1+.34*math.exp(-u/2.6)*math.sin(u*1.05) if u>=2 else .55+.3*u
CUTS=(10.17,)
def act(R,f):
    t=f/24; at=[10.67,16,21.33,0,0]; gone=ease((f-32)/9.6)
    for ob,a in zip(R.sh,at):
        ob.hide_render=f<a-.5; k=up(f-a) if a and f>=a-.5 else 1; ob.scale=(1+.5*gone,max(k,.001)*(1+2.4*gone),1)
    R.blue.data.energy=5200*(1-.55*gone**2); R.pink.data.energy=130*(1-gone); R.key.data.energy=21*(1-gone); R.far.data.energy=150*(1-gone)
    roll=ease((f-22)/8); R.dot.location=(2.24+.3*roll,-3.06-.1*roll,.085); R.dot.rotation_euler=(0,3*roll,0)
    if f<10.17:                                                        # alone, close up
        p=(.62+.02*f,-3.92+.012*f,.36); R.aim(p,(1.86,-2.72,.31),roll=math.radians(-5))
    else:
        v=f-10.67; b=1+.1*math.exp(-max(v,0)/1.8); at=(-.974+.006*v-.12*(b-1)*10,-3.748-.35*(b-1)*10,1.); R.aim(at,(at[0]+math.cos(YAW),at[1]+math.sin(YAW),at[2]-.06))
