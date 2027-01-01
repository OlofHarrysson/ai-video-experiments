"""PULL THE PLUG in a beat and a half, one picture of the joke on every half beat: the words burn and the plug is in the wall; it is torn out, the room is black, only its red lamp goes on burning; and there are the words again, with the plug lying on the floor."""
import importlib.util, math, bpy
from pathlib import Path
from mathutils import Vector, Euler
sp=importlib.util.spec_from_file_location("plug",Path(__file__).resolve().parents[2]/"end-10/room/s_plug.py"); P=importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
BLUR=.5; OUT,BACK=5,11; CUTS=(OUT,BACK)                                 # the first picture without current, the first with it again
WALL,HIGH,DEEP=4.22,1.9,-4.3; IN=WALL-.02-.86; REST=(1.62,DEEP,.98)
def build(R):
    P.build(R); wall=bpy.data.materials["wall"]; R.plane("wall2",(40,28),wall,(WALL,-10,14),(math.pi/2,0,math.pi/2))
    black=R.principled("socket","#0A0A0C",rough=.22,coat=.6); metal=R.principled("contact","#D8D2C4",rough=.2,metal=1.)
    o=R.lathe("wall_socket",[(.0,0),(.0,.93),(-.02,.97),(-.17,1.0),(-.2,1.06),(-.2,1.28),(-.14,1.36),(.05,1.38)],black,round_=2); o.location=(WALL-.01,DEEP,HIGH)
    for z in (-.4,.4):
        for n,prof,m in (("wall_ring",[(-.01,.13),(-.035,.14),(-.035,.19),(-.01,.2)],metal),("wall_hole",[(-.012,0),(-.012,.13)],black)): q=R.lathe(n,prof,m,round_=1 if m==metal else 0); q.location=(WALL-.012,DEEP,HIGH+z)
    r=bpy.data.objects["rim"]; r.location=(3.9,-1.2,6.6); r.rotation_euler=(Vector((2.6,-4.5,1.1))-Vector(r.location)).to_track_quat("-Z","Y").to_euler(); R.rim=r; R.front_=bpy.data.objects["front"]
    R.spark=R.bulb("spark",.06,0,"#BFD9FF",(WALL-.25,DEEP-.35,HIGH+.1)); R.starm=R.lamp_material("star","#DCEBFF",8,20,side=1); R.star=R.ball("star",.10,(WALL-.12,DEEP-.1,HIGH+.1),R.starm); R.star.scale=(1,1,1)
def pose(f):
    if f<OUT: return (IN,DEEP,HIGH),(0,0,0)
    u=f-OUT+.35; t=min(u/4.6,1); x=IN+(REST[0]-IN)*(1-(1-t)**1.9); z=HIGH+1.55*t-(HIGH+1.55-REST[2])*t*t; hop=.16*max(0,1-((u-5.6)/.9)**2) if u>4.6 else 0; w=(1-t)
    return (x,DEEP-.12*t,z+hop),(P.TURN[0]*t+140*t*w,P.TURN[1]*t-95*t*w*(1+.4*t),P.TURN[2]*t+70*t*w)
def act(R,f):
    dark=OUT<=f<BACK; u=f-BACK; on=0. if dark else 1+1.2*math.exp(-u/1.6) if f>=BACK else 1+.8*math.exp(-f/1.6)
    for m in R.m: R.glow(m,on)
    R.glow(R.red,0. if f<1.5 else 1.); R.front_.data.energy=18 if dark else 70; R.rim.data.energy=330 if dark else 420
    fl={OUT:1.,OUT+1:.22}.get(int(f) if dark else -1,0.); R.spark.data.energy=900*fl; R.glow(R.starm,fl); R.star.hide_render=fl==0
    at,turn=pose(f); R.e.location=at; R.e.rotation_euler=[math.radians(a) for a in turn]; M=Euler(R.e.rotation_euler).to_matrix()
    tail=Vector(at)+M@Vector((-1.24*1.3,0,0)); back=M@Vector((-1,0,0)); a=Vector((.42,.05,.3)); b=Vector((.5,-.7,.11)); c=tail+back*.8
    if f<OUT: c=tail+Vector((-.75,-.03,-.42)); m2=Vector((tail.x-1.35,DEEP+.1,.14)); m1=b.lerp(m2,.45)+Vector((-.3,-.35,0)); m1.z=.11
    else: c.z=max(c.z,.11); m1=b.lerp(c,.33)+Vector((-.25,-.5,0)); m2=b.lerp(c,.7)+Vector((-.1,-.45,0)); m1.z=m2.z=.11
    for bp,p in zip(R.cable.data.splines[0].bezier_points,[a,b,m1,m2,c,tail+back*.35,tail]): bp.co=p; bp.handle_left_type=bp.handle_right_type="AUTO"
    if dark:
        v=f-OUT; j=.10*math.exp(-v/1.3); R.aim((.75+j*math.sin(f*2.3),-12.4+.5*math.exp(-v/1.2),1.75+j*math.cos(f*2.9)),(2.55,DEEP,1.5),roll=math.radians(-3))
    else:
        v=f if f<BACK else u; s=math.exp(-max(v,0)/1.6); j=.06*s; R.aim((.1+j*math.sin(f*2.3),-17.9+.8*s,1.9+j*math.cos(f*2.9)),(-.1,0,2.5))
