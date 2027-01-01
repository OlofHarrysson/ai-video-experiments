"""I'M IN CONTROL. A tunnel, seen from the driver's seat. The last O is the steering wheel. Nobody is driving: the car shoots forward and stops dead on every drum. With the blow the wheel has wrenched itself round, the tunnel bends the other way and has another colour, a wave of light runs off into it, and the letters jump on the dashboard.
On the fifth drum the wheel comes off, flies to the middle of the picture and hangs there, the red dot in its centre; and everything else, the car, the letters and the tunnel, turns round it, a quarter with every drum. f = frame since beat 104."""
import bpy, math
import numpy as np
from mathutils import Euler, Matrix, Vector
BLUR=.5; CUTS=(); beat=lambda f: (f+.255)/10.6667                          # what has happened by the time a picture is seen
LONG=22.                                                                  # metres to a beat
# ---- the way: how far it turns within each beat, in degrees, and how steep it is
TURN=[34,-40,42,-46,44,-40,30,-26,20,-10,10,-10,10,-10,10,-10]; TURN=[0]*4+TURN; S0=-4*LONG; DS=.25
def way():
    s=np.arange(S0,S0+len(TURN)*LONG,DS); k=np.repeat(np.radians(TURN)/LONG,int(LONG/DS))[:len(s)]; n=int(3.2/DS); g=np.exp(-.5*(np.arange(-3*n,3*n+1)/n)**2); g/=g.sum(); k=np.convolve(np.pad(k,3*n,"edge"),g,"valid")
    th=np.cumsum(k)*DS; th-=np.interp(0,s,th); z=.9*np.sin(s/17.)*np.clip((s+10)/30,0,1); return s,np.cumsum(np.sin(th))*DS,np.cumsum(np.cos(th))*DS,z,th,k
S,X,Y,Z,TH,KA=way()
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def far(b):
    """How far the car has come: it creeps, then it shoots forward and stands still with the drum."""
    k=math.floor(b); e=b-k; return LONG*(k+.30*e+.70*max(0,(e-.58)/.42)**2.3)
at=lambda s: (float(np.interp(s,S,X)),float(np.interp(s,S,Y)),float(np.interp(s,S,Z)),float(np.interp(s,S,TH)))
# ---- the tube: half the width, the height of the walls, the height of the crown
HALF,WALL,TOP=3.7,1.9,4.7
def section(n=22):
    p=[(HALF,0.),(HALF,WALL)]; p+=[(HALF*math.cos(a),WALL+(TOP-WALL)*math.sin(a)) for a in np.linspace(0,math.pi,n)[1:-1]]; return p+[(-HALF,WALL),(-HALF,0.)]
def sweep(name, pts, a, b, mat, step=.5, inset=0., closed=False):
    """A strip with the cross-section pts (x, z) along the way from a to b."""
    me=bpy.data.meshes.new(name); v=[]; f=[]; n=len(pts); c=np.float64(pts); mid=np.float64([0,WALL]); d=mid-c; d/=np.linalg.norm(d,axis=1)[:,None]; c=c+d*inset; rows=max(2,int(round((b-a)/step))+1)
    for s in np.linspace(a,b,rows):
        x,y,z,t=at(s)
        for u,w in c: v.append((x+u*math.cos(t),y-u*math.sin(t),z+w))
    for i in range(rows-1):
        for j in range(n-1): f.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
    me.from_pydata(v,[],f); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return bpy.data.objects.new(name,me)
def emission(name, rgb, seen, mirrored=None, gives=None):
    """A lamp: how bright it is to the camera, in a mirror, and how much light it throws on things."""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); L=m.node_tree.links.new; e=n.new("ShaderNodeEmission"); e.name="E"; o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(*rgb,1)
    lp=n.new("ShaderNodeLightPath"); a,b=(n.new("ShaderNodeMix") for _ in "ab"); a.name,b.name="A","B"; mirrored=mirrored or seen*2.2; gives=gives or seen*13
    a.inputs[2].default_value=gives; a.inputs[3].default_value=mirrored; L(lp.outputs["Is Glossy Ray"],a.inputs[0]); L(a.outputs[0],b.inputs[2]); b.inputs[3].default_value=seen; L(lp.outputs["Is Camera Ray"],b.inputs[0]); L(b.outputs[0],e.inputs[1]); return m
# ---- the letters: tall, narrow, with cut corners; height 1
def octo(x0,y0,x1,y1,c): return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
W_,T_,C_=.58,.2,.115
GLYPH={"C":(W_,[[(C_,0),(W_-C_,0),(W_,C_),(W_,.36),(W_-T_,.36),(W_-T_,T_),(T_,T_),(T_,1-T_),(W_-T_,1-T_),(W_-T_,.64),(W_,.64),(W_,1-C_),(W_-C_,1),(C_,1),(0,1-C_),(0,C_)]]),
 "O":(W_,[octo(0,0,W_,1,C_),octo(T_,T_,W_-T_,1-T_,.0)]),
 "N":(.64,[[(0,0),(T_,0),(T_,.52),(.64-T_,0),(.64,0),(.64,1),(.64-T_,1),(.64-T_,.48),(T_,1),(0,1)]]),
 "T":(.58,[[(.19,0),(.39,0),(.39,1-T_),(.58,1-T_),(.58,1),(0,1),(0,1-T_),(.19,1-T_)]]),
 "R":(.60,[[(0,0),(T_,0),(T_,.36),(.25,.36),(.38,0),(.60,0),(.46,.39),(.58,.50),(.58,1-C_),(.58-C_,1),(0,1)],[(T_,.55),(.38,.55),(.38,1-T_),(T_,1-T_)]]),
 "L":(.50,[[(0,0),(.50,0),(.50,T_),(T_,T_),(T_,1),(0,1)]]),
 "I":(T_,[[(0,0),(T_,0),(T_,1),(0,1)]]),
 "M":(.80,[[(0,0),(T_,0),(T_,.55),(.33,.18),(.47,.18),(.80-T_,.55),(.80-T_,0),(.80,0),(.80,1),(.61,1),(.40,.52),(.19,1),(0,1)]]),
 "'":(.17,[[(.03,.62),(.17,.80),(.17,1),(0,1),(0,.80),(.06,.80)]])}
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=7; sc.cycles.glossy_bounces=5; sc.cycles.sample_clamp_indirect=8
    cam=R.camera((0,0,0),(0,1,0),mm=23); cam.data.clip_start=.01; cam.rotation_euler=(math.pi/2,0,0)
    R.neck=R.add(bpy.data.objects.new("neck",None)); R.head=R.add(bpy.data.objects.new("head",None)); R.head.parent=R.neck; cam.parent=R.head   # the neck looks up and down, the head turns over
    # the world outside hangs on a chain of empty things, which are moved instead of the car; each turns round one axis only, so that the blur never takes the long way round
    R.chain=[]
    for n_ in ("roll","pitch","yaw","outside"):
        o=R.add(bpy.data.objects.new(n_,None)); o.parent=R.chain[-1] if R.chain else None; R.chain.append(o)
    R.world_=R.chain[-1]; put=lambda o: (R.add(o),setattr(o,"parent",R.world_),o)[2]
    wall=R.principled("tube","#020203",rough=.075,spec=.45); road=R.principled("road","#040405",rough=.13,spec=.8,bump=.03,scale=.6)
    a,b=S0+1,S0+len(TURN)*LONG-2; put(sweep("floor_wall",section(),a,b,wall)); put(sweep("floor_road",[(-HALF,0.),(-1.2,0.),(1.2,0.),(HALF,0.)],a,b,road))
    white=emission("dash",(1,1,1),3.); R.arch=[]; R.lines=[]
    for i,s in enumerate(np.arange(a+2,b-4,LONG/2)): put(sweep(f"dash{i}",[(-.09,.012),(.09,.012)],s,s+3.4,white))
    R.lamps=[]; n=0                                                       # every lamp of the tunnel: what it is, where, which material
    def lamp(kind,s,*a,**k): nonlocal n; n+=1; m=emission(f"{kind}{n}",(1,1,1),1.); R.lamps.append((kind,s,m)); put(sweep(f"{kind}{n}",*a,m,**k))
    for s in np.arange(-3*LONG,b-4,LONG/4):
        lamp("arch",s,section(),s,s+.46,step=.46,inset=.03); lamp("arch_core",s,section(),s+.19,s+.27,step=.08,inset=.05)
    for side in (-1,1):
        for s in np.arange(-3*LONG,b-LONG/2,LONG/2): lamp("line",s,[(side*(HALF-.03),1.00),(side*(HALF-.03),1.22)],s,s+LONG/2); lamp("line_core",s,[(side*(HALF-.05),1.09),(side*(HALF-.05),1.13)],s,s+LONG/2)
    car(R)
#      near arches           far arches            the line along the walls: colour and how bright; one row for each drum
HUES=[((.0,.42,1.,2.0),(.28,.0,1.,2.2),(1.,.0,.42,1.6)),((1.,.0,.36,1.7),(.50,.0,1.,2.0),(.0,.72,1.,1.5)),((.0,1.,.22,1.5),(.0,.40,1.,2.0),(.62,.0,1.,1.8)),((.90,.94,1.,1.4),(.55,.0,1.,2.0),(1.,.0,.42,1.7)),
      ((1.,.0,.40,1.9),(.0,.34,1.,2.2),(.90,.94,1.,1.5)),((.0,.85,1.,1.5),(.0,.30,1.,2.0),(1.,.0,.42,1.7)),((.58,.0,1.,2.1),(1.,.0,.36,1.8),(.0,.85,1.,1.5)),((.0,1.,.22,1.5),(.0,.72,1.,1.5),(.90,.94,1.,1.5))]      # only colours that stay clean when they are dim or blurred over the black: no orange and no gold, which turn brown
def lights(R,b):
    """Every drum gives the tunnel another colour and sends a wave of light into it."""
    k=int(min(7,b)); e=b-k; here=far(b); near,deep,line=HUES[k]; base=.66+(1.5 if k==0 else .75)*math.exp(-e/.17)+.55*max(0,(e-.58)/.42)**1.5
    for kind,s,m in R.lamps:
        d=s-here; c=np.float64(line) if kind.startswith("line") else np.float64(near)+(np.float64(deep)-np.float64(near))*ease(d/48); q=c[3]*(base+1.5*math.exp(-((d-95*e-4)/11)**2)*math.exp(-e/.5)); rgb=c[:3]
        if kind.endswith("core"): rgb=.22+.78*rgb; q*=2.6
        n=m.node_tree.nodes; n["E"].inputs[0].default_value=(*rgb,1); n["A"].inputs[2].default_value=q*13; n["A"].inputs[3].default_value=q*2.2; n["B"].inputs[3].default_value=q
TALL=.425; FROM,TO=Vector((-1.29,1.84,-.62)),Vector((.90,1.06,-.62)); LEAN=.34  # where the row of letters begins and the way it goes; how far they lean back
def car(R):
    row=(TO-FROM).normalized(); turn=math.atan2(row.y,row.x); R.row,R.turn=row,turn
    chrome=R.chrome=R.principled("chrome","#E9ECF0",rough=.055,metal=1.); n=chrome.node_tree.nodes; L=chrome.node_tree.links.new      # the faces of the letters can light up, their sides stay metal
    tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); up_=n.new("ShaderNodeMapRange"); up_.inputs["From Min"].default_value=.90; on_=n.new("ShaderNodeMath"); on_.operation="MULTIPLY"; on_.name="flare"; on_.inputs[1].default_value=0
    L(tc.outputs["Normal"],sp.inputs[0]); L(sp.outputs[2],up_.inputs["Value"]); L(up_.outputs[0],on_.inputs[0]); L(on_.outputs[0],n["Principled BSDF"].inputs["Emission Strength"])
    edge=R.principled("chrome_edge","#FFFFFF",rough=.16,metal=1.)
    black=R.principled("lacquer","#030304",rough=.10,coat=1.,spec=.6); ivory=R.principled("ivory","#E9DFC4",rough=.22,coat=1.); q=ivory.node_tree.nodes["Principled BSDF"].inputs; q["Emission Color"].default_value=(1.,.93,.80,1); q["Emission Strength"].default_value=.80; q["Base Color"].default_value=(.16,.15,.12,1);   # it has a light of its own, so that it stays the same O in every colour of the tunnel
    metal=R.principled("steel","#DADDE2",rough=.16,metal=1.)
    R.red=R.lamp_material("stop","#FF2A1F",1.15,5,side=1.)
    lit=R.lamp_material("lit","#FFF4E0",2.6,6,side=.05); R.lit=lit
    R.letters=[]
    def letter(ch,p,h,deep,mat=None):
        w,rings=GLYPH[ch]; o=R.outline("letter_"+ch,[[(x*h,y*h) for x,y in r] for r in rings],mat or chrome,place=lambda x,y:(x,y),depth=deep,bevel=.055*h*.4); o.data.bevel_resolution=4; o.location=p; o.rotation_euler=(math.pi/2-LEAN,0,turn); R.letters.append((o,Vector(p),w*h)); return w*h
    gap=.10*TALL; x=0.; up=Vector((-math.sin(turn)*math.sin(LEAN),math.cos(turn)*math.sin(LEAN),math.cos(LEAN))); R.up=up
    def place(x,z=0.): return FROM+row*x+up*z
    for ch in "CONTR": x+=letter(ch,place(x),TALL,.085)+gap
    R.wheel_r=TALL*.60; R.hub=place(x+R.wheel_r+.01,TALL*.53)+Vector((math.sin(turn),-math.cos(turn),0))*.05; x+=2*R.wheel_r+gap+.02
    letter("L",place(x),TALL,.085); x+=GLYPH["L"][0]*TALL; R.end=x
    y=0.; h=.20
    for ch in "I'M IN":
        if ch==" ": y+=.34*h; continue
        y+=letter(ch,place(y+.01,TALL+.05),h,.03,lit)+.17*h
    # the dashboard: a long black lacquered board, round at the front, under the letters
    prof=[(.55,-1.4),(-.20,-1.4),(-.45,-.7),(-.52,-.44),(-.60,-.30),(-.59,-.12),(-.52,-.03),(-.38,.0),(.40,.0),(.62,.03),(.80,.02)]           # away from us, height
    for _ in range(3):
        q=[prof[0]]
        for a,b in zip(prof,prof[1:]): q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        prof=q+[prof[-1]]
    me=bpy.data.meshes.new("board"); v=[]; f=[]; n=len(prof); away=Vector((-math.sin(turn),math.cos(turn),0)); ends=np.linspace(-1.2,3.2,60)
    for e in ends:
        for d,z in prof: v.append(FROM+row*e+away*d+Vector((0,0,z-.001)))
    for i in range(len(ends)-1):
        for j in range(n-1): f.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
    dull=R.principled("dull","#010102",rough=.9,spec=.05); me.from_pydata(v,[],f); me.materials.append(black); me.materials.append(dull)
    for p in me.polygons: p.use_smooth=True; p.material_index=int(p.center.z<FROM.z-.10)                                   # the side towards our knees is only seen when everything is upside down, and shines nowhere
    R.add(bpy.data.objects.new("board",me))
    box_=bpy.data.materials.new("softbox"); box_.use_nodes=True; n=box_.node_tree.nodes; n.clear(); L=box_.node_tree.links.new; o=n.new("ShaderNodeOutputMaterial"); ad=n.new("ShaderNodeAddShader"); tr=n.new("ShaderNodeBsdfTransparent"); em=n.new("ShaderNodeEmission"); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); mr=n.new("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"
    L(tc.outputs["Object"],sp.inputs[0]); L(sp.outputs[2],mr.inputs["Value"]); mr.inputs["From Min"].default_value=-.55; mr.inputs["From Max"].default_value=.9; mr.inputs["To Min"].default_value=0; mr.inputs["To Max"].default_value=1.25; L(mr.outputs[0],em.inputs[1]); em.inputs[0].default_value=(.82,.88,1.,1); L(tr.outputs[0],ad.inputs[0]); L(em.outputs[0],ad.inputs[1]); L(ad.outputs[0],o.inputs[0])
    ang=np.radians(np.linspace(150,395,40)); me=bpy.data.meshes.new("softbox"); me.from_pydata([(3.0*math.cos(q),3.0*math.sin(q)+.3,z) for q in ang for z in (-.9,.9)],[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(39)]); me.materials.append(box_); sb=R.add(bpy.data.objects.new("softbox",me)); sb.location=(0,0,1.2); sb.visible_camera=False; sb.visible_diffuse=False; sb.visible_shadow=False
    # the frame of the windscreen
    for n_,pts in (("post_l",[(-2.05,2.2,-.9),(-1.86,2.2,-.25),(-1.60,2.15,.30),(-1.34,2.1,.50),(-.9,2.05,.575)]),("post_r",[(1.62,1.45,-.8),(1.52,1.60,-.2),(1.36,1.75,.28),(1.12,1.85,.47),(.7,1.95,.56)]),("roof",[(-1.1,2.07,.560),(-.5,2.03,.592),(.2,2.,.596),(.9,1.92,.535)])): R.tube(n_,pts,.06,black)
    # the wheel, made round the x axis, which is its axle; turned towards us it is a full circle
    R.wheel=R.add(bpy.data.objects.new("wheel",None)); R.wheel.parent=R.head; R.spin=R.add(bpy.data.objects.new("spin",None)); R.spin.parent=R.wheel; r=R.wheel_r; t=.040
    def on(o): o.parent=R.spin; return o
    import bmesh
    me=bpy.data.meshes.new("rim"); bm=bmesh.new(); N,M=160,28; vs=[[None]*M for _ in range(N)]
    for i in range(N):
        a=2*math.pi*i/N; grip=1-.05*max(0,math.cos(a*18))**8
        for j in range(M):
            q=2*math.pi*j/M; rr=r-t+t*grip*math.cos(q); vs[i][j]=bm.verts.new((t*.86*grip*math.sin(q),rr*math.cos(a),rr*math.sin(a)))
    for i in range(N):
        for j in range(M): bm.faces.new((vs[i][j],vs[(i+1)%N][j],vs[(i+1)%N][(j+1)%M],vs[i][(j+1)%M]))
    bm.to_mesh(me); bm.free(); me.materials.append(ivory)
    for p in me.polygons: p.use_smooth=True
    on(R.add(bpy.data.objects.new("rim",me)))
    for k in range(3):                                                    # three flat spokes, narrower towards the rim
        a=math.radians(90+120*k); c=bpy.data.curves.new(f"spoke{k}","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=.006; c.bevel_depth=.004; c.bevel_resolution=3
        w0,w1=.046,.026
        for ring in ([(.03,-w0),(r-t*1.2,-w1),(r-t*1.2,w1),(.03,w0)],[(r*.40,-.011),(r*.40,.011),(r*.70,.008),(r*.70,-.008)]):
            sp=c.splines.new("POLY"); sp.points.add(len(ring)-1); sp.use_cyclic_u=True
            for q,(u,w) in zip(sp.points,ring): q.co=(u,w,0,1)
        c.materials.append(metal); o=on(R.add(bpy.data.objects.new(f"spoke{k}",c))); o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix.Rotation(a,4,"X")@Matrix(((0,0,1,-.004),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    hub=on(R.lathe("hub",[(.035,0),(.035,.060),(.01,.078),(-.012,.080),(-.026,.074),(-.030,.064),(-.026,.060)],metal,round_=2)); cap=R.cap=on(R.ball("cap",.056,(-.016,0,0),R.red)); cap.scale=(.42,1,1); R.dot=R.ball("dot",.056,(0,0,0),R.red)
    R.stub=R.lathe("stub",[(.40,.050),(.06,.050),(.05,.046),(.045,.020),(-.02,.020),(-.03,.016),(-.03,0)],black,round_=1); R.nut=R.lathe("nut",[(.045,.0),(.045,.030),(.0,.030),(-.004,.026),(-.004,0)],metal,seg=6,smooth=False)
def over(t,s=1.9):
    t=min(1,max(0,t))-1; return 1+(s+1)*t**3+s*t*t
WHEEL=[0,80,-100,110,0]                                                   # where it has wrenched itself to, drum by drum
NEAR=[.90,.84,.78,.72,.66]                                                # how far from us it hangs after that; every drum brings it a little closer
DOWN,WIDE=(math.atan(.17),math.atan(.085)),(23,18)                        # how far we look down and how wide the lens is, before and after
def snap(b, lead=.17, long=.24):
    """Which drum has done its work, and how far: everything that is thrown round arrives with the blow, a little too far."""
    k=math.floor(b+lead); return k,over((b+lead-k)/long)
def act(R,f):
    b=beat(f); s=far(b); x,y,z,t=at(s); ks=float(np.interp(s+3,S,KA)); k=int(min(b,7)); e=b-k; blow=math.exp(-e/.11); sway=(1,-1)[k%2]
    lights(R,min(b,7.999))
    n=R.chrome.node_tree.nodes; u=.25+.75*(1-math.exp(-e/.13)); n["Principled BSDF"].inputs["Emission Color"].default_value=(*[1-u+u*c for c in HUES[k][0][:3]],1); n["flare"].inputs[1].default_value=.34+1.5*math.exp(-e/.17) if k>3 else 0     # when everything turns, the letters flare up with the blow
    loose=1-(1-min(1,max(0,(b-4)/.34)))**3; go=max(0,(e-.58)/.42)**2.2 if k>3 else 0
    turned=math.pi/2*(max(0,k-4)+go-(.035*math.exp(-e/.09)*math.cos(e*24) if k>4 else 0))                                  # a quarter until every drum, and there it stands still
    roll=math.radians(13)*ks/(math.radians(40)/LONG)+math.radians(3.2)*blow*sway*math.cos(e*26); pitch=math.atan2(float(np.interp(s+4,S,Z))-z,4.)
    c0,c1,c2,c3=R.chain; c0.rotation_euler=(0,-roll,0); c1.rotation_euler=(-pitch*.8-math.radians(2.6)*blow*math.cos(e*22),0,0); c2.rotation_euler=(0,0,t); c3.location=(-x,-y,-(z+1.28+.05*blow*math.cos(e*30)))
    jolt=Vector((.010*blow*math.sin(e*31),.055*blow*math.cos(e*9),.016*blow*math.cos(e*27)))*(1-.7*loose); down=DOWN[0]+(DOWN[1]-DOWN[0])*loose
    R.neck.location=jolt; R.neck.rotation_euler=(-down,0,0); R.head.rotation_euler=(0,turned,0); R.cam.data.lens=WIDE[0]+(WIDE[1]-WIDE[0])*loose+.7*blow
    head=Matrix.Translation(jolt)@Matrix.Rotation(-down,4,"X")@Matrix.Rotation(turned,4,"Y")
    for i,(o,p,w) in enumerate(R.letters):                               # the letters jump, each one a little different, and higher with every drum
        h=.016+.005*min(k,4); long=.34+.05*math.sin(i*2.4+k); u=min(1,max(0,(e-.012*(i%3))/long)); j=4*u*(1-u) if b<8 else 0
        o.location=p+R.up*h*(1+.35*math.sin(i*1.9+k*2.3))*j; o.rotation_euler=(math.pi/2-LEAN+math.radians(4)*j*math.sin(i*3.1+k),math.radians(7)*j*math.sin(i*2.2+k*1.7),R.turn)
    base=Matrix.Rotation(R.turn+math.pi/2,4,"Z")@Matrix.Rotation(-LEAN,4,"Y")
    n,g=snap(b); n=min(n,4); was=WHEEL[n-1] if n else 0; a=was+(WHEEL[n]-was)*(g if n<4 else 1-(1-min(1,max(0,(b-4)/.34)))**3)
    M=head.inverted()@Matrix.Translation(R.hub+R.up*.012*blow*(b<4))@base                                                  # as we see it: on its axle
    p,q=M.to_translation(),M.to_quaternion()
    if b>=4:                                                              # it comes off with the fifth drum and has come to the middle of the picture at once
        M=Matrix.Translation(jolt)@Matrix.Rotation(-down,4,"X"); M=M.inverted()@Matrix.Translation(R.hub)@base; p,q=M.to_translation(),M.to_quaternion()
        m=k-4; near=NEAR[m]+(NEAR[m+1]-NEAR[m])*go-.018*math.exp(-e/.10)*(m>0); p=p.lerp(Vector((0,near,0)),loose)+Vector((0,-.10,0))*math.sin(math.pi*loose)*(b<4.4); q=q.slerp(Matrix.Rotation(math.pi/2,4,"Z").to_quaternion(),loose)
    R.wheel.location=p; R.wheel.rotation_euler=q.to_euler("XYZ",Euler((0,0,math.pi/2))); R.spin.rotation_euler=(math.radians(a),0,0)
    for o in (R.stub,R.nut): o.matrix_world=Matrix.Translation(R.hub)@base
    # the full stop comes in from the left, where the typed line lost it, and is the button of the horn from then on
    R.cap.hide_render=f<3.5; R.dot.hide_render=not f<3.5; u=1-(1-min(1,max(0,f/3.6)))**1.8; a,b_=seen(-40,503,.9),R.hub+(base@Vector((-.05,0,0))); R.dot.location=a.lerp(b_,u)+Vector((0,0,.10*4*u*(1-u))); k=(.0179*.9/.056)*(1-u)+u; R.dot.scale=(k,k,k)
def seen(x,y,far):
    """The place that is seen at x, y in a picture of 1920 x 1080, so far in front of the camera."""
    p=math.atan(.17); w=18/23.; return far*(Vector((0,math.cos(p),-math.sin(p)))+Vector((1,0,0))*(x-960)/960*w+Vector((0,math.sin(p),math.cos(p)))*(540-y)/960*w)
