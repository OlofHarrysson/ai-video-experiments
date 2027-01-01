"""I'M LOCKED IN. A combination lock as a lantern: three steel drums with words cut out of them and light inside, which sweeps about while they spin.
The first drum clicks with the first drum beat. The second one turns word by word, a click on every quarter of the beat, until the ball stops it at LOCKED. The third one clicks on to OUT, the ball drops into it, its weight turns it on to IN, and there it stays, however it rattles.
f = frame since beat 114, 10.667 to the beat. Shapes come from lock_shapes.py."""
import bpy, bmesh, json, math, random
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; D=json.loads((HERE/"made/lock.json").read_text()); BLUR=.5; CUTS=()
beat=lambda f: ((1226+f+.5)/24-.413)*135/60-114                            # beat 114 is frame 1226
R0=2.35; N=5; THICK=.13; TALL,WIDE=2.05,(1.09,1.09,1.75); GAP=.13; BALL=.215; STEP=math.tau/N
DRUM=[1.85,3.95,3.45]; TEXT=[["I’M"]*5,["LOCKED","TUCKED","WALLED","LOGGED","FENCED"],["IN","OUT","IN","OUT","OUT"]]; X=[-(sum(DRUM)/2+GAP)+DRUM[0]/2]; X+=[X[0]+DRUM[0]/2+GAP+DRUM[1]/2]; X+=[X[1]+DRUM[1]/2+GAP+DRUM[2]/2]
HOLE=(.80,.25)                                                            # the full stop behind IN: along the drum, and above the foot of the letters
def over(t,s=1.9): t=min(1,max(0,t))-1; return 1+(s+1)*t**3+s*t*t
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
_y=np.linspace(0,1,401); _g=np.where((_y<.18)|(_y>.82)|(abs(_y-.5)<.09),1.,1.9); _g=np.convolve(np.pad(_g,30,"edge"),np.hanning(61)/np.hanning(61).sum(),"valid"); _h=np.r_[0,np.cumsum((_g[1:]+_g[:-1])/2)]; _h/=_h[-1]
tall=lambda y: float(np.interp(y,_y,_h))*TALL if 0<=y<=1 else (y*TALL if y<0 else TALL+(y-1)*TALL)                                    # the letters grow in their stems, the cross strokes stay slim
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def mat(n,L,op,*a,clamp=False):
    o=n.new("ShaderNodeMath"); o.operation=op; o.use_clamp=clamp
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: L(v,o.inputs[i])
    return o.outputs[0]
def num(n,name,v): o=n.new("ShaderNodeValue"); o.name=name; o.outputs[0].default_value=v; return o.outputs[0]
def shell(R,name,wide,words,metal,most,hole=None):
    """A sheet of steel with words cut out, bent into a tube round the x axis. Word i is in front (towards -y) when the drum is turned by i quarters."""
    way=2*math.pi*R0; c=bpy.data.curves.new(name,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=THICK/2; c.bevel_depth=.014; c.bevel_resolution=2; c.offset=0
    def ring(pts):
        sp=c.splines.new("POLY"); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for q,(x,y) in zip(sp.points,pts): q.co=(x,y,0,1)
    ring([(-wide/2,0),(wide/2,0),(wide/2,way),(-wide/2,way)])
    for i,w in enumerate(words):
        d=next(v for ws in D for v in ws if v["text"]==w); k=min(most,(wide-.34)/d["wide"]); dx=(-.25 if hole and w=="IN" else 0); s0=(i+.5)*way/N-TALL/2
        for r in d["rings"]:
            q=[]
            for (x0,y0),(x1,y1) in zip(r,r[1:]+r[:1]): m_=max(1,int(abs(y1-y0)/.04)); q+=[(x0+(x1-x0)*j/m_,y0+(y1-y0)*j/m_) for j in range(m_)]
            ring([(x*k+dx,s0+tall(y)) for x,y in q])
        if hole and w=="IN": ring([(hole[0]+(BALL+.005)*math.cos(a),s0+hole[1]+(BALL+.005)*math.sin(a)) for a in np.linspace(0,math.tau,40,endpoint=False)])
    o=R.add(bpy.data.objects.new(name,c)); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bm=bmesh.new(); bm.from_mesh(me)
    for k in range(1,180): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,way*k/180,0),plane_no=(0,1,0),dist=1e-5)
    for v in bm.verts: x,s,z=v.co; a=s/R0-math.pi/N; r=R0+z; v.co=(x,-r*math.cos(a),r*math.sin(a))
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); 
    for q in bm.faces: c_=q.calc_center_median(); rad=Vector((0,c_.y,c_.z)).normalized(); q.material_index=1 if abs(q.normal.dot(rad))<.55 and abs(c_.x)<wide/2-.03 else 0
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(metal); me.materials.append(R.cutmat); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28)); return R.add(bpy.data.objects.new(name,me))
def steel(R,name,colour,rough,lines=1.):
    """Turned on a lathe: fine rings round the axle."""
    m=R.principled(name,colour,rough=rough,metal=1.); t=m.node_tree; n=t.nodes; L=t.links.new; b=n["Principled BSDF"]; tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(46,.7,.7); L(tc.outputs["Object"],mp.inputs[0]); no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1.; no.inputs["Detail"].default_value=5.; L(mp.outputs[0],no.inputs["Vector"])
    bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.16*lines; bu.inputs["Distance"].default_value=.02; L(no.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"]); mr=n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=rough*.72; mr.inputs["To Max"].default_value=rough*1.3; L(no.outputs[0],mr.inputs["Value"]); L(mr.outputs[0],b.inputs["Roughness"]); return m
def milk(name):
    """The glass tube inside a drum: white where the lamp stands, yellow above and below it."""
    m,n,L=nodes(name); geo=n.new("ShaderNodeNewGeometry"); sp=n.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"],sp.inputs[0]); q=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",sp.outputs[2],num(n,"height",.0)),.62); g=mat(n,L,"EXPONENT",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",q,q),-1.))
    eye=n.new("ShaderNodeLightPath"); see=mat(n,L,"MAXIMUM",eye.outputs["Is Camera Ray"],eye.outputs["Is Glossy Ray"]); hot=n.new("ShaderNodeMix"); hot.data_type="RGBA"; on=num(n,"on",1); L(mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",g,mat(n,L,"MINIMUM",mat(n,L,"MULTIPLY",on,.72),.95)),eye.outputs["Is Camera Ray"]),hot.inputs[0]); hot.inputs[6].default_value=(1.,.70,.0,1); hot.inputs[7].default_value=(1.,.98,.70,1); hot.name="core"
    p=n.new("ShaderNodeMapRange"); L(see,p.inputs["Value"]); p.inputs["To Min"].default_value=15.; p.inputs["To Max"].default_value=1.35; st=mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY_ADD",g,1.5,.75),p.outputs[0]),on); e=n.new("ShaderNodeEmission"); L(hot.outputs[2],e.inputs[0]); L(st,e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); return m
def knurl(R,name,x,wide,metal):
    """A toothed ring to turn the drum by."""
    teeth=72; v=[]; f=[]; prof=[(-wide/2,-.06),(-wide/2+.02,.0),(wide/2-.02,.0),(wide/2,-.06)]; K=teeth*4
    for px,pr in prof:
        for k in range(K): a=math.tau*k/K; r=R0+THICK/2+.045+pr+(.0 if k%4 in (0,1) else -.030); v.append((px,-r*math.cos(a),r*math.sin(a)))
    for i in range(len(prof)-1):
        for k in range(K): f.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(metal); o=R.add(bpy.data.objects.new(name,me)); o.location=(x,0,0); return o
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=6; sc.cycles.glossy_bounces=4; sc.cycles.diffuse_bounces=3; R.camera((0,-5,0),(0,0,0),mm=24)
    metal=steel(R,"drum","#2a2a33",.34); dark=steel(R,"knurl","#1b1b22",.30,.3); R.cutmat=R.principled("cut","#f4f0e0",rough=.45); R.drums=[]; R.lamps=[]
    for i in range(3):
        o=shell(R,f"drum{i}",DRUM[i],TEXT[i],metal,WIDE[i],HOLE if i==2 else None); o.location=(X[i],0,0); k=[knurl(R,f"teeth{i}{s}",s*(DRUM[i]/2-.07),.15,dark) for s in (-1,1)]
        for q in k: q.parent=o
        m=milk(f"milk{i}"); g=R.lathe(f"floor_glass{i}",[(-DRUM[i]/2+.02,R0-.19),(DRUM[i]/2-.02,R0-.19)],m); g.location=(X[i],0,0); R.drums.append(o); R.lamps.append(m)
        for s in (-1,1): R.lathe(f"floor_end{i}{s}",[(0,0),(0,R0-.11)],dark).location=(X[i]+s*(DRUM[i]/2-.02),0,0)
    body=R.principled("body","#101016",rough=.28,metal=1.); edge=sum(DRUM)/2+GAP                # the housing on both sides
    for s in (-1,1):
        h=R.lathe(f"floor_side{s}",[(0,0),(0,R0+.22),(.08,R0+.34),(1.4,R0+.34),(1.4,0)],body,round_=1); h.scale=(s,1,1); h.location=(s*(edge+.04),0,0)
    R.lathe("floor_axle",[(-edge,R0-.36),(edge,R0-.36)],R.principled("axle","#020203",rough=.5))
    violet="#5A14FF"; R.area("above",(11,1.1),1500,violet,(0,.6,5.2),(0,-1.2,2.)); R.area("below",(11,.8),800,"#3A0CFF",(0,.2,-5.2),(0,-1.1,-2.)); R.area("front",(5,.6),150,"#8A3CFF",(-8.5,-5.5,4.5),(-2,0,.8)); R.click=R.area("flash",(7,.6),0,"#FFC800",(0,-6.4,-4.6),(0,0,-.5))
    red=(1.,.0232,.0137); m,n,L=nodes("red"); e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(*red,1); lp=n.new("ShaderNodeLightPath"); p=n.new("ShaderNodeMapRange"); L(mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]),p.inputs["Value"]); p.inputs["To Min"].default_value=9.; p.inputs["To Max"].default_value=1.05; L(p.outputs[0],e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); R.dot=R.ball("ball",BALL,(0,0,0),m); R.pin=R.ball("pin",BALL,(0,0,0),m); R.pin.parent=R.drums[2]; R.pin.location=spot(0,2,0,HOLE[1])-Vector((X[0],0,0))+Vector((HOLE[0],0,0))
# ---- how the drums turn: quarters passed; a whole number shows a word. Seen from us the words come down from above
CLICK=.15                                                                 # how long a drum needs from one word to the next
def clicks(b,*steps):
    """Stands still, and goes on to the next word with a click: (beat on which it is there, the word)."""
    v,t0=steps[0][1],None
    for t,w in steps[1:]:
        if b<t-CLICK: break
        v=v+(w-v)*min(1,(b-t+CLICK)/CLICK)**1.7; t0=t
    return v,(b-t0 if t0 is not None else 9)
def rattle(b,*k): return sum(w*math.sin(min(1,(b-at)/.13)*math.pi) for at,w in k if 0<=b-at<.13)
def turn(i,b):
    if i==0: return -.055*math.exp(-b*5)*math.cos(b*23)+rattle(b,(2.5,-.05),(2.75,.06))
    if i==1: v,e=clicks(b,(-1,-4),(0.,-4),(.25,-3),(.5,-2),(.75,-1),(1.,0)); return v+(.075 if b>=1 else .05)*(math.exp(-e*9)*math.sin(e*30) if e>0 else 0)+rattle(b,(2.5,-.09),(2.75,.10))
    if b<1.76: v,e=clicks(b,(-1,-3),(0.,-3),(.25,-2),(.5,-1.),(1.,-1.),(1.25,0),(1.5,1)); return v+.05*(math.exp(-e*9)*math.sin(e*30) if e>0 else 0)
    if b<2.0: return 1+((b-1.76)/.24)**2.2
    return 2+.07*math.exp(-(b-2)*6)*math.sin((b-2)*26)+rattle(b,(2.5,-.24),(2.75,.20))
EYES=[(-.05,Vector((-2.05,-6.55,-.15)),Vector((-2.45,0,.10)),-3.),(1.,Vector((.20,-8.1,.0)),Vector((.25,0,.0)),-4.),(2.,Vector((-.05,-9.45,.0)),Vector((-.05,0,.0)),-3.),(3.1,Vector((-.05,-9.15,.0)),Vector((-.05,0,.0)),-2.5)]
def eye(b):
    for (a,p,t,r),(a2,p2,t2,r2),(lo,hi) in zip(EYES,EYES[1:],((.78,1.0),(1.27,1.5),(2.,3.1))):
        if b<hi or a2>3: k=smooth((b-lo)/(hi-lo)) if a2<3 else (b-2)/1.1; return p.lerp(p2,k),t.lerp(t2,k),r+(r2-r)*k
def spot(i,quarter,x,up=0.):
    """A place on the skin of drum i, up metres above the foot of the letters of the word that is so many steps from the front."""
    a=quarter*STEP+(up-TALL/2)/R0; r=R0; return Vector((X[i]+x,-r*math.cos(a),r*math.sin(a)))
def ball(R,b):
    """It comes from far behind, hits the second drum in front, flies off towards us and falls into its hole in the third. Made on the screen, so that it never leaves the picture."""
    at=Vector((X[1]+1.15,-math.sqrt((R0+THICK/2+BALL)**2-.49),.7)); z=spot(2,1,HOLE[0],HOLE[1]); M=R.cam.matrix_basis.copy(); inv=M.inverted(); k=1280.
    def see(p): q=inv@p; return 960+q.x/-q.z*k,540-q.y/-q.z*k,BALL*k/-q.z
    (x0,y0,r0),(x1,y1,r1)=((1325.7,81.8,23.5),see(at)) if b<1 else (see(at),see(z)); u=b if b<1 else (b-1)/.76
    if b<1: x=x0+(x1-x0)*u; y=y0+(y1-y0)*u**1.5; r=r0*(r1/r0)**u
    else: x=x0+(x1-x0)*u; y=y0+(y1-y0)*u-4*85*u*(1-u); r=(r0+(r1-r0)*u)*(1+.55*4*u*(1-u))
    far=min(BALL*k/r,3.3) if b<1 else BALL*k/r; return M@Vector(((x-960)/k*far,(540-y)/k*far,-far)),r/(BALL*k/far)   # always in front of the drums
def act(R,f):
    b=max(0.,beat(f)); p,t,r=eye(b)
    shake=sum(math.exp(-(b-a)*7)*k for a,k in ((0,.9),(.25,.3),(.5,.4),(.75,.3),(1,1.4),(1.25,.3),(1.5,.9),(2,1.6),(2.5,1.1),(2.75,1.2)) if b>=a); R.aim(p+Vector((.03*shake*math.sin(f*2.2),0,.035*shake*math.cos(f*2.9))),t+Vector((0,0,.05*shake*math.sin(f*2.6))),math.radians(r+.7*shake*math.sin(f*1.7)))
    for i,o in enumerate(R.drums): o.rotation_euler=(turn(i,b)*STEP,0,0)
    on=[1+1.3*math.exp(-b*4),.55+.5*math.exp(-(b%.25)*14) if b<1 else 1+1.6*math.exp(-(b-1)*4),.38+.3*math.exp(-(b%.25)*14) if b<1.5 else .62+.9*math.exp(-(b-1.5)*6) if b<1.9 else 1+1.5*math.exp(-max(0,b-2)*4)]
    for at in (2.5,2.75): on=[v*(1+.5*math.exp(-(b-at)*9)) if b>=at else v for v in on]
    for m,v in zip(R.lamps,on): m.node_tree.nodes["on"].outputs[0].default_value=v
    R.click.data.energy=420*sum(math.exp(-(b-a)*6) for a in (0,1,1.5,2) if b>=a); bpy.context.view_layer.update(); R.dot.hide_render=b>=1.76; R.pin.hide_render=not R.dot.hide_render
    if b<1.76: R.dot.location,k=ball(R,b); R.dot.scale=(k,k,k)
