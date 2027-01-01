import json, math, bpy
from pathlib import Path
from mathutils import Vector, Euler
HERE=Path(__file__).parent
def build(R):
    parts=[p for p in json.load(open(HERE/"plug.json")) if p["box"][1]<1100 and p["box"][0]<1400]
    px=lambda x,y:((x-1280)/200,(1098-y)/200)
    R.m=[R.lamp_material("pull","#FF0AA6",1.05,7),R.lamp_material("the","#00E6FF",1.05,7),R.lamp_material("plug","#FF0AA6",1.05,7)]
    for i,p in enumerate(parts):
        y=p["box"][1]; k=0 if y<380 else 1 if y<720 else 2
        R.outline(f"l{i}",p["rings"],R.m[k],px,depth=.3,bevel=.022)
    wall=R.principled("wall","#2A2730",rough=.5,spec=.35,bump=.3,scale=.7); R.plane("wall",(60,30),wall,(0,1.3,14),(math.pi/2,0,0))
    floor=R.principled("floor","#050507",rough=.13,spec=.6,bump=.22,scale=1.1,rough_noise=.07); R.plane("floor",(60,60),floor,(0,-10,0))
    black=R.principled("rubber","#0B0B0D",rough=.3,coat=.35,bump=.05,scale=90); metal=R.principled("pin","#E6E6EA",rough=.12,metal=1.)
    body=[(-1.25,.0),(-1.25,.15),(-1.2,.18),(-.97,.2),(-.95,.27),(-.85,.28),(-.83,.22),(-.75,.225),(-.73,.3),(-.63,.31),(-.61,.25),(-.52,.27),(-.3,.42),(-.1,.56),(.12,.645),(.4,.67),(.44,.72),(.6,.73),(.66,.69),(.665,0)]
    P=R.lathe("body",body,black,round_=3); pins=[R.lathe("pin",[(.6,0),(.6,.085),(1.5,.085),(1.56,.07),(1.58,.035),(1.58,0)],metal,round_=2) for _ in (0,1)]
    R.red=R.lamp_material("red","#FF1A10",1.9,30,side=1); d=R.lathe("pilot",[(.03,0),(.02,.07),(0,.13),(-.04,.15),(-.08,.15)],R.red,round_=2); ring=R.lathe("ring",[(-.06,.15),(.0,.155),(.015,.175),(-.01,.2),(-.08,.2)],metal,round_=2)
    e=R.e=bpy.data.objects.new("plug",None); R.add(e)
    for o in [P,*pins,d,ring]: o.parent=e
    for o,z in zip(pins,(-.31,.31)): o.location=(0,0,z)
    for o in (d,ring): o.rotation_euler=(0,0,-math.pi/2); o.location=(.2,-.66,0)
    e.scale=(1.3,)*3
    R.cable=R.tube("cable",[(0,0,0)]*7,.105,black)
    R.area("rim",(5,1.),420,"#DCEBFF",(5.5,-2.2,6.2),(2.4,-4.4,.8),spread=50); R.area("front",(3,3),70,"#FF5AC8",(-3.5,-9.5,2.5),(2.4,-4.2,.9),spread=60)
    R.camera((.3,-17.2,1.9),(-.4,0,2.55),mm=48)
CUTS=(10.17,20.83,31.5)
REST=(2.05,-4.3,.98); TURN=(4,-12,-15); LAND=5.2
def plug_pose(u):
    """u: frames since it was pulled; flies in from the right, hits the floor, bounces, slides to its place"""
    if u<0: return (14,-2.5,1.2),(0,0,0)
    k=min(u/8.5,1); k=1-(1-k)**2.4; x=13+(REST[0]-13)*k; y=-2.5+(REST[1]+2.5)*k
    z=REST[2]+(1.7*max(0,1-((u-2.4)/2.8)**2) if u<LAND else .6*max(0,1-((u-7.)/1.8)**2) if u<8.8 else .1*max(0,1-((u-9.7)/.9)**2))
    w=max(0,1-u/9.5)**1.5
    return (x,y,z),(TURN[0]+300*w,TURN[1]-60*w*math.cos(u*1.2),TURN[2]+130*w)
# one camera for each word, then the whole room: from, to, roll
SHOTS=[((-1.1,-8.5,3.3),(-3.1,0,4.42),-4),((-5.3,-8.3,2.3),(-3.1,0,2.72),4),((-1.7,-8.3,.5),(-2.75,0,1.12),-2.5)]
def act(R,f):
    u=f-32; on=[float(f>=a-.5) for a in (0,10.67,21.33)]; hit=[math.exp(-max(f-a,0)/2.5) for a in (0,10.67,21.33)]
    on=[a*(1+.9*h) for a,h in zip(on,hit)]
    if 0<=u<LAND: on=[0,0,0] if not 2<=u<3 else [0,.35,0]                                    # dark; one flicker; back on, for good
    if u>=LAND: on=[1+1.1*math.exp(-(u-LAND)/2.2)]*3
    for m,a in zip(R.m,on): R.glow(m,a)
    at,turn=plug_pose(u); R.e.location=at; R.e.rotation_euler=[math.radians(a) for a in turn]
    tail=Vector(at)+Euler(R.e.rotation_euler).to_matrix()@Vector((-1.24*1.3,0,0)); back=Euler(R.e.rotation_euler).to_matrix()@Vector((-1,0,0))
    a=Vector((.42,.05,.3)); b=Vector((.5,-.7,.11))
    if u<0: pts=[a,b,Vector((1.6,-1.7,.11)),Vector((4,-2.2,.11)),Vector((7,-2.3,.11)),Vector((10,-2.4,.3)),Vector((12.4,-2.5,1.2))]
    else:
        c=tail+back*.9; c.z=max(c.z,.11); m1=b.lerp(c,.33)+Vector((-.25,-.5,0)); m2=b.lerp(c,.7)+Vector((-.1,-.45,0)); m1.z=m2.z=.11; pts=[a,b,m1,m2,c,tail+back*.35,tail]
    for bp,p in zip(R.cable.data.splines[0].bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type="AUTO"
    if u<-.5:
        k=0 if f<10.17 else 1 if f<20.83 else 2; v=f-(0,10.67,21.33)[k]; p,q,roll=SHOTS[k]; p,q=Vector(p),Vector(q); d=(p-q)*(1+.16*math.exp(-max(v,0)/1.8)-.006*v); side=Vector((.035*v*(-1)**k,0,0)); R.aim(q+d+side,q+side*.4,roll=math.radians(roll))
    else:
        sh=.07*math.exp(-(u-LAND)/2.5) if u>=LAND else 0; R.aim((.3+sh*math.sin(f*2.3),-17.4+.07*u,1.9+sh*math.cos(f*2.9)),(-.05,0,2.55))
