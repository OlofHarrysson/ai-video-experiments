"""WHY ISN'T THAT ENOUGH? A beam on a wedge, the question cut into its steel, and on its long arm stands ENOUGH? in letters as tall as houses. It comes down heavily on the drum. Then the full stop lands on the other end, and is heavier than all of it.
f = frame since beat 142, 10.667 to the beat."""
import bpy, json, math
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; T=json.loads((HERE/"made/type.json").read_text()); BLUR=.5; FIRST=round((.413+142*60/135)*24); SHARP={"ball":.5}
beat=lambda f: ((FIRST+f+.5)/24-.413)*135/60-142
LONG,SHORT,THICK,DEEP,HIGH=7.,3.,.98,1.5,.95; A1,A2=math.asin(HIGH/LONG),math.asin(HIGH/SHORT)   # the word down, the dot down
SX,SZ=1.43,2.05; RED=.24; LAND,BANG=.84,1.0
MM=23; AT=Vector((-7.9,-6.3,.95)); TO=Vector((-2.1,0,2.05))
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def light(name,rgb,cam,gives):
    m,n,L=nodes(name); e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(*rgb,1); lp=n.new("ShaderNodeLightPath"); mx=n.new("ShaderNodeMath"); mx.operation="MAXIMUM"; L(lp.outputs["Is Camera Ray"],mx.inputs[0]); L(lp.outputs["Is Glossy Ray"],mx.inputs[1]); k=n.new("ShaderNodeMapRange"); k.name="power"; L(mx.outputs[0],k.inputs["Value"]); k.inputs["To Min"].default_value=gives; k.inputs["To Max"].default_value=cam; L(k.outputs[0],e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); return m
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=6; R.camera(AT,TO,mm=MM); R.cam.data.clip_end=4000
    steel=R.principled("steel","#2c6a78",rough=.30,metal=.85,coat=.3,bump=.10,scale=4.,rough_noise=.12); enamel=R.principled("enamel","#FF9412",rough=.20,spec=.6,coat=.8); wallm=R.principled("wall","#0AA0A6",rough=.75,spec=.2,bump=.15,scale=.9); floor=R.principled("floor","#05343A",rough=.10,spec=.9,coat=.6,bump=.05,scale=.8,rough_noise=.07)
    R.plane("floor",(3000,300),floor,(0,0,0)); R.plane("floor_wall",(3000,400),wallm,(0,5.2,200),(math.pi/2,0,0))
    # the wedge and the beam, turning on its edge
    R.outline("wedge",[[(-1.0,0),(1.0,0),(.03,HIGH-.02),(-.03,HIGH-.02)]],steel,depth=DEEP*1.12,bevel=.03)
    R.pivot=R.add(bpy.data.objects.new("pivot",None)); R.pivot.location=(0,0,HIGH); s,x0,cut=.64,-LONG+.50,.30; box=lambda a,b: [(a,0),(b,0),(b,THICK),(a,THICK)]
    plate=R.outline("plate",[box(-LONG,SHORT)]+[[(x0+x*s,(THICK-s)/2+.01+y*s) for x,y in r] for l in T["WHY ISN'T THAT"] for p in l for r in p],steel,depth=cut,bevel=.014); plate.location.y=-DEEP/2+cut/2; plate.parent=R.pivot        # the question is open in the front plate, and close behind its edge is light, so that it can also be read from the side
    back=R.outline("back",[box(-LONG+.002,SHORT-.002)],steel,depth=DEEP-cut-.06,bevel=.03); back.location.y=(cut+.06)/2; back.parent=R.pivot
    R.inside=light("inside",lin("#FFE0B0"),4.5,9.); pl=R.plane("glow",(9.88*s+.2,s+.16),R.inside,(x0+9.88*s/2,-DEEP/2+.07,THICK/2+.01),(math.pi/2,0,0)); pl.parent=R.pivot
    R.letters=[]
    for i,l in enumerate(T["ENOUGH?"]):
        xs=[x for p in l for x,_ in p[0]]; mid=(min(xs)+max(xs))/2; o=R.outline(f"e{i}",[[((x-mid)*SX,y*SZ) for x,y in r] for p in l for r in p],enamel,depth=1.16,bevel=.035); e=R.add(bpy.data.objects.new(f"stand{i}",None)); e.parent=R.pivot; o.parent=e; e["x"]=-LONG+.14+mid*SX; R.letters.append(e)
    R.red=light("red",(1.,.0232,.0137),1.05,9.); R.dot=R.ball("ball",1.,(0,0,0),R.red)
    # one hard lamp from the front left, low, so that the word throws its shadow on the wall; a soft one that keeps the dark sides orange
    l=bpy.data.lights.new("spot","SPOT"); l.energy=15000; l.color=lin("#FFF0DC"); l.spot_size=math.radians(88); l.spot_blend=.6; l.shadow_soft_size=.14; R.spot=R.add(bpy.data.objects.new("spot",l)); a=Vector((-12.5,-7.2,1.5)); R.spot.location=a; R.spot.rotation_euler=(Vector((-1.,2.,2.9))-a).to_track_quat("-Z","Y").to_euler()
    R.area("sky",(14,5),420,"#18C8D8",(-2,-3,9.5),(-2,1,0)); R.area("rim",(6,2.5),420,"#36F0E0",(6.5,4.0,5.5),(-3,0,2.)); far=R.area("far",(20,8),7600,"#4A1CFF",(18,-4.,3.),(13,5.,4.)); R.only(far,lit=[bpy.data.objects["floor_wall"]])
    sky=bpy.data.objects["sky"]; R.only(sky,lit=[o for o in R.scene.objects if o.type in ("MESH","CURVE") and o.name not in ("floor","ball")])
    for o in ("rim","far"): bpy.data.objects[o].visible_glossy=False
    b=wallm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*lin("#2A0CA8"),1); b.inputs["Emission Strength"].default_value=.10
def scr(M,x,y,far,mm=MM): k=mm/36*1920; return M@Vector(((x-960)/k*far,(540-y)/k*far,-far))
def tilt(b):
    """+ the word is down, - the dot is down; radians"""
    if b<LAND: return A1-.035*math.exp(-b*7)*abs(math.sin(b*13))
    if b<BANG: return A1-(A1+A2)*((b-LAND)/(BANG-LAND))**1.7
    if b<1.74: return -A2+.045*math.exp(-(b-BANG)*7)*abs(math.sin((b-BANG)*12))
    return -A2+(A1+A2)*((b-1.74)/.30)**2
def hop(b,t0,high,long): t=(b-t0)/long; return 4*high*t*(1-t) if 0<t<1 else 0.
def act(R,f):
    b=max(0.,beat(f)); a=tilt(b); R.pivot.rotation_euler=(0,-a,0); q=.11*math.exp(-b*9)+(.16*math.exp(-(b-BANG)*8) if b>=BANG else 0); w=f*2.3; up=smooth((b-.90)/.30)*(1-smooth((b-1.78)/.3))
    at=AT+Vector((.35*up+q*math.sin(w*1.7)*.5,0,q*math.sin(w))); to=TO+Vector((-.45*up,0,1.85*up)); M=Matrix.Translation(at)@(to-at).to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(math.radians(-2.5+5*q*math.sin(w+1)),4,"Z"); R.cam.location=M.translation; R.cam.rotation_euler=M.to_euler(); mm=MM-2.2*up; R.cam.data.lens=mm
    for i,e in enumerate(R.letters):
        far=-e["x"]/LONG; h=hop(b,-.06+.012*i,.16*far,.34)+hop(b,BANG-.03+.012*i,1.10*far**1.3,.62); r=math.radians(7)*far*math.sin(math.pi*min(1,max(0,(b-BANG)/.62)))*(1 if i%2 else -1)
        e.location=(e["x"],0,THICK+h); e.rotation_euler=(0,r,0)
    # the full stop: in from the left over the word, down on the short arm, and at last towards us
    tip=lambda b: R.pivot.location+Matrix.Rotation(-tilt(b),3,"Y")@Vector((SHORT-.30,-.56,THICK+RED)); k=mm/36*1920; p0=scr(M,-108,591.9,2.4,mm); r0=59.7*2.4/k
    if b<LAND: u=b/LAND; c=p0.lerp(tip(LAND),u)+Vector((0,0,2.5*4*u*(1-u))); r=r0+(RED-r0)*min(1,u*2.2)
    elif b<1.60: c=tip(b); r=RED
    else: u=min(1,(b-1.60)/.36); z=tip(1.60); e=scr(M,948.7,579.2,2.2,mm); c=z.lerp(e,u**1.15)+Vector((0,0,1.1*4*u*(1-u))); r=RED+(250.8*2.2/k-RED)*u**2.
    R.dot.location=c; R.dot.scale=(r,r,r)
