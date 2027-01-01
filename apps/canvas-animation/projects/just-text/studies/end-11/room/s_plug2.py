"""PULL THE PLUG in a beat and a half, one picture of the joke on every half beat: the words burn and the plug is in the wall; it is yanked straight out, the room is black, only its red lamp goes on burning; it turns over in the air and lands on its own two pins, and with that the words are there again, beside the empty socket."""
import importlib.util, math, bpy
from pathlib import Path
from mathutils import Vector, Euler
sp=importlib.util.spec_from_file_location("plug",Path(__file__).resolve().parents[2]/"end-10/room/s_plug.py"); P=importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
BLUR=.5; OUT,BACK=5,11; CUTS=(OUT,BACK)                                 # the first picture without current, the first with it again
WALL,HIGH,DEEP=4.22,1.9,-4.3; IN=WALL-.02-.86; REST=(1.62,DEEP,.98)
def build(R):
    P.build(R); wall=bpy.data.materials["wall"]; R.plane("wall2",(40,28),wall,(WALL,-10,14),(math.pi/2,0,math.pi/2))
    black=R.principled("socket","#0A0A0C",rough=.22,coat=.6); bpy.data.objects["ring"].data.materials[0]=R.principled("dark_ring","#050506",rough=.45); metal=R.principled("contact","#D8D2C4",rough=.2,metal=1.)
    o=R.lathe("wall_socket",[(.0,0),(.0,.93),(-.02,.97),(-.17,1.0),(-.2,1.06),(-.2,1.28),(-.14,1.36),(.05,1.38)],black,round_=2); o.location=(WALL-.01,DEEP,HIGH)
    for z in (-.4,.4):
        for n,prof,m in (("wall_ring",[(-.01,.13),(-.035,.14),(-.035,.19),(-.01,.2)],metal),("wall_hole",[(-.012,0),(-.012,.13)],black)): q=R.lathe(n,prof,m,round_=1 if m==metal else 0); q.location=(WALL-.012,DEEP,HIGH+z)
    r=bpy.data.objects["rim"]; r.location=(3.9,-1.2,6.6); r.rotation_euler=(Vector((2.6,-4.5,1.1))-Vector(r.location)).to_track_quat("-Z","Y").to_euler(); R.rim=r; R.front_=bpy.data.objects["front"]
    R.spark=R.bulb("spark",.06,0,"#BFD9FF",(WALL-.25,DEEP-.35,HIGH+.1)); R.starm=R.lamp_material("star","#DCEBFF",8,20,side=1); R.star=R.ball("star",.10,(WALL-.12,DEEP-.1,HIGH+.1),R.starm); R.star.scale=(1,1,1)
STAND=(2.12,DEEP,1.58*1.3)                                              # on its pins: as high above the floor as they are long
# where it is in every picture of the dark: how far from the socket, how high above it, how far turned over; the first two of them straight back along its pins
WAY=[(.72,.0,0),(1.62,.03,0),(1.98,.42,9),(2.02,1.02,34),(1.68,1.18,63),(1.34,.72,84),(1.22,STAND[2]-HIGH,90)]
def pose(f):
    if f<OUT: return (IN,DEEP,HIGH),(0,0,0)
    if f<BACK: k=min(f-OUT,len(WAY)-1.001); i=int(k); a=[p+(q-p)*(k-i) for p,q in zip(WAY[i],WAY[i+1])]; return (IN-a[0],DEEP,HIGH+a[1]),(0,a[2],-8*min(1,k/3))
    u=f-BACK; tip=5.5*math.exp(-u/1.5)*math.cos(u*1.9); look=min(1,max(0,u-1.2)/2.6); return (STAND[0]-2.05*math.sin(math.radians(tip)),DEEP,STAND[2]+.035*abs(tip)/5.5),(0,90+tip,-8-22*look*look*(3-2*look))
def act(R,f):
    dark=OUT<=f<BACK; u=f-BACK; on=0. if dark else 1+1.2*math.exp(-u/1.6) if f>=BACK else 1+.8*math.exp(-f/1.6)
    for m in R.m: R.glow(m,on)
    R.glow(R.red,0. if f<1.5 else 1.); R.front_.data.energy=(18 if f<OUT+2 else 46) if dark else 70 if f<OUT else 95; R.rim.data.energy=(330 if f<OUT+2 else 760) if dark else 420 if f<OUT else 820
    fl={OUT:1.,OUT+1:.22}.get(int(f) if dark else -1,0.); R.spark.data.energy=900*fl; R.glow(R.starm,fl); R.star.hide_render=fl==0
    at,turn=pose(f); R.e.location=at; R.e.rotation_euler=[math.radians(a) for a in turn]; M=Euler(R.e.rotation_euler).to_matrix()
    tail=Vector(at)+M@Vector((-1.24*1.3,0,0)); back=M@Vector((-1,0,0)); a=Vector((.42,.05,.3)); b=Vector((.5,-.7,.11)); c=tail+back*.8
    if f<OUT: m2=Vector((tail.x-1.35,DEEP+.1,.14)); pts=[a,b,b.lerp(m2,.45)+Vector((-.3,-.35,0)),m2,tail+Vector((-.75,-.03,-.42)),tail+back*.35,tail]; pts[2].z=.11
    elif dark: v=f-OUT; s=max(0,v-1.4)*.36; pts=[Vector((-7,DEEP-.4,2.5)),Vector((-4,DEEP-.3,2.4-.5*s)),Vector((-1.7,DEEP-.2,2.15-.9*s)),c+Vector((-1.15,0,-.10-.35*s)),c,tail+back*.35,tail]   # pulled tight, then slack
    else: pts=[a,b,Vector((1.5,-1.3,.11)),Vector((2.75,-2.1,.9)),Vector((2.95,-3.2,3.5)),tail+Vector((.12,.12,.62)),tail]                                                            # down behind it
    for bp,p in zip(R.cable.data.splines[0].bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type="AUTO"
    if dark:
        v=f-OUT; j=.10*math.exp(-v/1.3); R.aim((.75+j*math.sin(f*2.3),-13.3+.5*math.exp(-v/1.2),1.9+j*math.cos(f*2.9)),(2.35,DEEP,2.05),roll=math.radians(-3))
    else:
        v=f if f<BACK else u; s=math.exp(-max(v,0)/1.6); j=.06*s; R.aim((.1+j*math.sin(f*2.3),-17.9+.8*s,1.9+j*math.cos(f*2.9)),(-.1,0,2.5))
