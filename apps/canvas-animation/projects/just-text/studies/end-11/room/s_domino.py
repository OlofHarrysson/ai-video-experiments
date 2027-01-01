"""NOT ONE OF THEM IS THE: a slab as high as the picture. The red ball knocks it over, it falls away from us onto the next one, and behind it the row comes into view: LAST, LAST, LAST, up to the horizon. On the next drum we are close beside the row: the wave comes past us and runs to the horizon, we and the ball after it."""
import math, bpy, bmesh, numpy as np
from mathutils import Vector
from pathlib import Path
HERE=Path(__file__).resolve().parent; BLUR=.5
FPS,START,BEAT=24,.413,60/135; AT=152.5; F0=round((START+AT*BEAT)*FPS)
beat=lambda f:((F0+f+.5)/FPS-START)/BEAT-AT
SUN=Vector((.90,-.02,.43)).normalized(); SUN2=Vector((.50,-.78,.44)).normalized()      # towards the sun: on the right, low; close to the row it comes from behind us
BIG=(2.5,3.6,.62); ONE=(1.5,2.1,.48); GAP=1.95                       # width, height, thickness; from one to the next
HINGE=np.array([1.55,3.75]); YAW=math.radians(42)                     # the far bottom edge of the big slab, and where it falls to
REACH=3.45                                                          # from that edge to the far bottom edge of the next slab
MM,H,PITCH=24,3.0,math.radians(17.5)                                 # the camera after the blow
def node(t,kind,**kw):
    o=t.nodes.new("ShaderNode"+kind)
    for k,v in kw.items(): setattr(o,k,v)
    return o
def math_(t,op,*a,clamp=False):
    o=node(t,"Math",operation=op); o.use_clamp=clamp
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: t.links.new(v,o.inputs[i])
    return o.outputs[0]
# ---- the row: away from us to the left, a bend, and then straight to the horizon
WAY=[(0,42),(2.5,57),(7,57),(20,-31),(900,-31)]                       # after so many metres it points that many degrees to the left
def row():
    s=np.arange(0,560,.05); x=np.array([q[0] for q in WAY],float); y=np.radians([q[1] for q in WAY]); i=np.clip(np.searchsorted(x,s,side="right")-1,0,len(x)-2); u=(s-x[i])/(x[i+1]-x[i]); u=u*u*(3-2*u); h=y[i]+(y[i+1]-y[i])*u
    C=HINGE+np.array([-math.sin(YAW),math.cos(YAW)])*REACH+np.concatenate([[[0,0]],np.cumsum(np.stack([-np.sin(h),np.cos(h)],1)*.05,0)[:-1]]); at=np.arange(0,s[-1],GAP); return np.stack([np.interp(at,s,C[:,j]) for j in (0,1)],1),np.interp(at,s,h)
PLACE,HEAD=row(); N=len(PLACE)
def along(s):
    """The row at any place s (counted in slabs): x, y, and the direction to its right"""
    s=min(max(s,0),N-1.001); i=int(s); a=s-i; p=PLACE[i]*(1-a)+PLACE[i+1]*a; h=HEAD[i]*(1-a)+HEAD[i+1]*a; return p,np.array([math.cos(h),math.sin(h)])
# ---- how they fall: each one leans on the next
def lean(th,d,h,t): return th+math.asin(min(max((d*math.cos(th)-t)/h,0),1))
FIRST=lean(0,GAP,*ONE[1:]); HITS=lean(0,REACH,BIG[1],ONE[2])
SPEED=2.75; CUT=1.5; CUTS=(round((START+(AT+CUT)*BEAT)*FPS)-F0,); HERE0=46          # the second camera, and the slab that it stands beside
def front(b): return math.exp(SPEED*(b-.5))-1 if b<CUT else HERE0-1.7+(math.exp(2.85*(b-CUT))-1)*.95      # how many have been hit
def angles(b):
    """Angle of every slab of the row and of the big one"""
    th=np.zeros(N)
    if b<.5: t=b/.5; return th,HITS*(.075+.925*(.25*t+.75*t**2.6))
    s=front(b); i=int(s); a=s-i; x=FIRST*a**1.7
    if i<N: th[i]=x
    for j in range(i-1,-1,-1):
        x=lean(x,GAP,ONE[1],ONE[2])
        if j<N: th[j]=x
    return th,lean(th[0],REACH,BIG[1],ONE[2])
def slab(R,name,size,mat):
    w,h,t=size; me=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for v in b.verts: v.co=(v.co.x*w,(v.co.y-.5)*t,(v.co.z+.5)*h)
    bmesh.ops.bevel(b,geom=b.edges[:],offset=.085 if size is BIG else .07,segments=6,profile=.5,affect="EDGES"); b.to_mesh(me); b.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return me
def stone(R,name,size,ink,both):
    """Polished cream stone with letters cut into it and filled with black"""
    w,h,_=size; m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes["Principled BSDF"]; co=node(t,"TexCoord"); sp=node(t,"SeparateXYZ"); L(co.outputs["Object"],sp.inputs[0]); nn=node(t,"SeparateXYZ"); L(co.outputs["Normal"],nn.inputs[0])
    sg=math_(t,"SIGN",nn.outputs[1]); u=math_(t,"MULTIPLY_ADD",math_(t,"MULTIPLY",sp.outputs[0],sg),-1/w,.5); v=math_(t,"DIVIDE",sp.outputs[2],h); uv=node(t,"CombineXYZ"); L(u,uv.inputs[0]); L(v,uv.inputs[1])
    flat=math_(t,"GREATER_THAN",math_(t,"ABSOLUTE",nn.outputs[1]) if both else math_(t,"MULTIPLY",nn.outputs[1],-1.),.8)
    def image(file):
        im=node(t,"TexImage"); im.image=bpy.data.images.load(str(HERE/file)); im.image.colorspace_settings.name="Non-Color"; im.extension="CLIP"; im.interpolation="Cubic"; L(uv.outputs[0],im.inputs[0]); return math_(t,"MULTIPLY",im.outputs[0],flat)
    a=image(ink+".png"); cut=image(ink+"-cut.png")
    no=node(t,"TexNoise"); no.inputs["Scale"].default_value=2.2; no.inputs["Detail"].default_value=5; L(co.outputs["Object"],no.inputs["Vector"]); cr=node(t,"ValToRGB"); e=cr.color_ramp; e.elements[0].position=.3; e.elements[0].color=(*R.lin("#EFDCC4"),1); e.elements[1].position=.75; e.elements[1].color=(*R.lin("#FFF8E8"),1); L(no.outputs[0],cr.inputs[0])
    mx=node(t,"Mix",data_type="RGBA"); L(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*R.lin("#0E0B0D"),1); L(a,mx.inputs[0]); L(mx.outputs[2],p.inputs["Base Color"])
    L(math_(t,"MULTIPLY_ADD",a,.4,.36),p.inputs["Roughness"]); L(math_(t,"MULTIPLY_ADD",a,-.45,.5),p.inputs["Specular IOR Level"]); L(math_(t,"MULTIPLY_ADD",a,-.22,.22),p.inputs["Coat Weight"]); p.inputs["Coat Roughness"].default_value=.16
    bu=node(t,"Bump"); bu.inputs["Strength"].default_value=1.; bu.inputs["Distance"].default_value=.05*w/2.5; bu.invert=True; L(cut,bu.inputs["Height"]); L(bu.outputs[0],p.inputs["Normal"]); return m
def sky(R):
    """Turquoise for the eye; for the shadows a violet light from above"""
    w=R.scene.world; t=w.node_tree; L=t.links.new; bg=t.nodes["Background"]; tc=node(t,"TexCoord"); sp=node(t,"SeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0]); cr=node(t,"ValToRGB"); e=cr.color_ramp; e.interpolation="B_SPLINE"; st=[(0,"#C6EFDD"),(.03,"#A4E6D8"),(.10,"#62D2CB"),(.24,"#2FB4BE"),(1,"#1C8FB0")]
    while len(e.elements)<len(st): e.elements.new(.5)
    for el,(p,c) in zip(e.elements,st): el.position=p; el.color=(*R.lin(c),1)
    L(sp.outputs[2],cr.inputs[0]); lp=node(t,"LightPath"); see=math_(t,"MAXIMUM",lp.outputs["Is Camera Ray"],0.); mx=node(t,"Mix",data_type="RGBA"); mx.inputs[6].default_value=(.46,.44,.95,1); L(cr.outputs[0],mx.inputs[7]); L(see,mx.inputs[0]); L(mx.outputs[2],bg.inputs[0]); L(math_(t,"MULTIPLY_ADD",see,.45,.55),bg.inputs[1])
def build(R):
    R.scene.cycles.sample_clamp_indirect=3; sky(R)
    s=bpy.data.lights.new("sun","SUN"); s.energy=5.4; s.angle=math.radians(1.1); s.color=R.lin("#FFDDB4"); R.sun=R.add(bpy.data.objects.new("sun",s))
    g=R.principled("ground","#F0747C",rough=.75,spec=.25,bump=.35,scale=38); R.plane("floor",(6000,6000),g,(0,2000,0))
    t=g.node_tree; bu=[n for n in t.nodes if n.type=="BUMP"][0]; bu.inputs["Distance"].default_value=.012
    a=slab(R,"big",BIG,stone(R,"first",BIG,"domino-first",False)); b=slab(R,"one",ONE,stone(R,"last",ONE,"domino-last",True))
    R.big=R.add(bpy.data.objects.new("big",a)); R.big.location=(*HINGE,0); R.row=[]
    for i in range(N): o=R.add(bpy.data.objects.new(f"one{i}",b)); o.location=(*PLACE[i],0); R.row.append(o)
    R.red=R.lamp_material("red","#FF1A10",1.9,15,side=1); R.dot=R.ball("dot",1,(0,0,0),R.red); R.camera((0,0,H),(0,1,H),mm=MM); print("note",N,"slabs",round(math.degrees(FIRST)),round(math.degrees(HITS)),flush=True)
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
D=np.array([-math.sin(YAW),math.cos(YAW)]); SIDE=np.array([math.cos(YAW),math.sin(YAW)])
FIELD=[(3.7,7.0),(2.6,13.5),(8.,27.),(30.,66.),(150.,280.)]                 # where it lands, half a beat apart
def jump(b):
    """The ball: into the O of NOT, off to the right and round the slab, then from drum to drum over the open field to the horizon, where the row goes the long way. Farther away it is larger, so that it stays in sight."""
    size=lambda far:max(.33,far*.0105); land=lambda k:np.array([*FIELD[k],size(math.hypot(*FIELD[k]))])
    k=min(max(0,math.floor(b/.5+1e-6)),4); t=b/.5-k; z=land(k)
    if k==0: a=np.array([*(HINGE-D*(BIG[2]+.24)+SIDE*.09),3.0]); m=np.array([3.55,3.2,4.0]); t=t*t; return a*(1-t)**2+m*2*t*(1-t)+z*t*t,.26+.07*t
    a=land(k-1); q=z[1]/a[1]; w=(q**t-1)/(q-1); p=a*(1-w)+z*w; far=math.hypot(*p[:2]); return p+np.array([0,0,(.05*far+.9)*4*t*(1-t)]),size(far)
def near(along_,right,up):
    """A place beside the row, seen from the slab HERE0"""
    h=HEAD[HERE0]; return np.array([*(PLACE[HERE0]+np.array([-math.sin(h),math.cos(h)])*along_+np.array([math.cos(h),math.sin(h)])*right),up])
def chase(u):
    """Close to the row, u beats after the cut: camera, where it looks, ball and its size"""
    q=u**2.2; go=-4.6+15*u**2.4; at=near(go,3.6-1.2*q,2.4-.4*q); pan,pitch=math.radians(30-17*q),math.radians(12-5.5*q); d=near(1,0,0)-near(0,0,0); s=near(0,1,0)-near(0,0,0); to=at+(d*math.cos(pan)-s*math.sin(pan))*math.cos(pitch)-np.array([0,0,math.sin(pitch)])
    k=[(0,.33,2.78,2.35,.2),(.5,6.2,1.75,.3,.3),(1.,42,2.,.62,.62)]; i=0 if u<.5 else 1; t=(u-k[i][0])/.5; a,z=k[i],k[i+1]; w=t if i==0 else (4**t-1)/3; q=[a[j]*(1-w)+z[j]*w for j in range(1,5)]; q[2]+=(1.1*t*(1-t) if i==0 else 9*t*(1-t)); return at,to,near(*q[:3]),q[3]
def act(R,f):
    b=beat(f); th,big=angles(b); R.big.rotation_euler=(-big,0,YAW)
    for o,a,h in zip(R.row,th,HEAD): o.rotation_euler=(-a,0,h)
    R.sun.rotation_euler=(-(SUN if b<CUT else SUN2)).to_track_quat("-Z","Y").to_euler()
    if b>=CUT: at,to,p,r=chase(b-CUT); R.dot.location=p; R.dot.scale=(r,r,r); R.aim(tuple(at),tuple(to)); return
    p,r=jump(b); R.dot.location=p; R.dot.scale=(r,r,r)
    k=ease((b-.05)/.5); g=max(0,b-.5); blow=math.exp(-g/.16)*(b>=.5); up=.5*g; roll=.012*math.sin(g*41)*blow
    a=np.array([4.05,-1.95,1.75]); z=np.array([0.,-.35*g,H+up]); at=a*(1-k)+z*k+np.array([0,0,-.16*blow*math.cos(g*34)]); face=np.array([*(HINGE-D*BIG[2]),1.78]); pitch=PITCH+math.radians(.9)*up; v0=face-a; v0/=np.linalg.norm(v0); v1=np.array([-.07*math.cos(pitch),math.cos(pitch),-math.sin(pitch)]); v=v0*(1-k)+v1*k; R.aim(tuple(at),tuple(at+v),roll=roll)
