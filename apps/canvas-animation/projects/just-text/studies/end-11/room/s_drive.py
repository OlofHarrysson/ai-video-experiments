"""I'M IN CONTROL. A tunnel at full speed, seen from the driver's seat. The last O is the steering wheel: on every drum it wrenches itself round and the tunnel bends the other way.
On the fifth drum it comes off and floats in front of us, and the car goes on by itself, round the next corners, up the wall and over the ceiling. f = frame since beat 104, 10.667 to the beat."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector
BLUR=.5; BEAT=10.6667; OFF=4*BEAT; CUTS=()
LONG=22.                                                                  # metres to a beat
# ---- the way: how far it turns within each beat, in degrees, and how steep it is
TURN=[30,-36,38,-44,42,-48,22,-12,10,-10,10,-10,10,-10,10,-10]; TURN=[0]*4+TURN; S0=-4*LONG; DS=.25
def way():
    s=np.arange(S0,S0+len(TURN)*LONG,DS); k=np.repeat(np.radians(TURN)/LONG,int(LONG/DS))[:len(s)]; n=int(3.2/DS); g=np.exp(-.5*(np.arange(-3*n,3*n+1)/n)**2); g/=g.sum(); k=np.convolve(np.pad(k,3*n,"edge"),g,"valid")
    th=np.cumsum(k)*DS; th-=np.interp(0,s,th); z=.9*np.sin(s/17.)*np.clip((s+10)/30,0,1); return s,np.cumsum(np.sin(th))*DS,np.cumsum(np.cos(th))*DS,z,th,k
S,X,Y,Z,TH,KA=way()
at=lambda s: (float(np.interp(s,S,X)),float(np.interp(s,S,Y)),float(np.interp(s,S,Z)),float(np.interp(s,S,TH)))
# ---- the tube: half the width, the height of the walls, the height of the crown
HALF,WALL,TOP=3.7,1.9,4.7; CENTRE=1.0                                        # the car turns over round the middle of the tube, so much above our eyes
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
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); L=m.node_tree.links.new; e=n.new("ShaderNodeEmission"); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=(*rgb,1)
    lp=n.new("ShaderNodeLightPath"); a,b=(n.new("ShaderNodeMix") for _ in "ab"); mirrored=mirrored or seen*2.2; gives=gives or seen*13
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
    cam=R.camera((0,0,0),(0,1,-.17),mm=23); cam.data.clip_start=.01
    # the world outside hangs on a chain of empty things, which are moved instead of the car; each turns round one axis only, so that the blur never takes the long way round
    R.chain=[]
    for n_ in ("roll","pitch","yaw","outside"):
        o=R.add(bpy.data.objects.new(n_,None)); o.parent=R.chain[-1] if R.chain else None; R.chain.append(o)
    R.world_=R.chain[-1]; put=lambda o: (R.add(o),setattr(o,"parent",R.world_),o)[2]
    wall=R.principled("tube","#020203",rough=.075,spec=.45); road=R.principled("road","#040405",rough=.13,spec=.8,bump=.03,scale=.6)
    a,b=S0+1,S0+len(TURN)*LONG-2; put(sweep("floor_wall",section(),a,b,wall)); put(sweep("floor_road",[(-HALF,0.),(-1.2,0.),(1.2,0.),(HALF,0.)],a,b,road))
    white=emission("dash",(1,1,1),3.); R.arch=[]; R.lines=[]
    for i,s in enumerate(np.arange(a+2,b-4,LONG/2)): put(sweep(f"dash{i}",[(-.09,.012),(.09,.012)],s,s+3.4,white))
    R.hues=HUES; n=0
    for s in np.arange(-3*LONG,b-4,LONG/4):
        k=int(math.floor(s/LONG+1e-6)); rgb,q=hue(k,0); put(sweep(f"arch{n}",section(),s,s+.46,emission(f"arch{n}",rgb,q),step=.46,inset=.03)); put(sweep(f"core{n}",section(),s+.19,s+.27,emission(f"core{n}",core(rgb),q*2.6),step=.08,inset=.05)); n+=1
        if k>=5: put(sweep(f"band{n}",[(-HALF,.015),(HALF,.015)],s,s+.46,emission(f"band{n}",rgb,q),step=.46)); put(sweep(f"bandcore{n}",[(-HALF,.02),(HALF,.02)],s+.19,s+.27,emission(f"bandcore{n}",core(rgb),q*2.6),step=.08))      # where it drives over the ceiling the rings are closed
    for side in (-1,1):
        for k in range(-3,len(TURN)-5):
            rgb,q=hue(k,1); m=emission(f"line{side}{k}",rgb,q); put(sweep(f"line{side}{k}",[(side*(HALF-.03),1.00),(side*(HALF-.03),1.22)],k*LONG,(k+1)*LONG,m)); put(sweep(f"wire{side}{k}",[(side*(HALF-.05),1.09),(side*(HALF-.05),1.13)],k*LONG,(k+1)*LONG,emission(f"wire{side}{k}",core(rgb),q*2.6)))
    car(R)
core=lambda rgb: tuple(.22+.78*c for c in rgb)
def hue(k,which):
    a=HUES[k%len(HUES)] if k>=0 else HUES[0]; c=a[which]; return c[:3],c[3]
#         arches                     the line along the walls
HUES=[((.0,1.,.10,1.5),(.35,1.,.55,1.2)),((1.,.0,.30,1.6),(1.,.20,.0,1.4)),((1.,.19,.0,1.7),(1.,.62,.10,1.3)),((.05,.02,1.,2.4),(.0,.50,1.,1.5)),
      ((.9,.95,1.,1.4),(.62,.0,1.,1.7)),((1.,.0,.30,1.6),(1.,.62,.10,1.3)),((.0,1.,.10,1.5),(.0,.50,1.,1.5)),((1.,.19,.0,1.7),(1.,.0,.40,1.5))]
TALL=.425; FROM,TO=Vector((-1.29,1.84,-.62)),Vector((.90,1.06,-.62)); LEAN=.34  # where the row of letters begins and the way it goes; how far they lean back
def car(R):
    row=(TO-FROM).normalized(); turn=math.atan2(row.y,row.x); R.row,R.turn=row,turn
    chrome=R.principled("chrome","#E9ECF0",rough=.055,metal=1.); edge=R.principled("chrome_edge","#FFFFFF",rough=.16,metal=1.)
    black=R.principled("lacquer","#030304",rough=.10,coat=1.,spec=.6); ivory=R.principled("ivory","#E9DFC4",rough=.22,coat=1.); q=ivory.node_tree.nodes["Principled BSDF"].inputs; q["Emission Color"].default_value=(1.,.93,.80,1); q["Emission Strength"].default_value=.80; q["Base Color"].default_value=(.16,.15,.12,1);   # it has a light of its own, so that it stays the same O in every colour of the tunnel
    metal=R.principled("steel","#DADDE2",rough=.16,metal=1.)
    R.red=R.lamp_material("stop","#FF2A1F",1.15,5,side=1.)
    lit=R.lamp_material("lit","#FFF4E0",2.6,6,side=.05); R.lit=lit
    def letter(ch,p,h,deep,mat=None):
        w,rings=GLYPH[ch]; o=R.outline("letter_"+ch,[[(x*h,y*h) for x,y in r] for r in rings],mat or chrome,place=lambda x,y:(x,y),depth=deep,bevel=.055*h*.4); o.data.bevel_resolution=4; o.location=p; o.rotation_euler=(math.pi/2-LEAN,0,turn); return w*h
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
    prof=[(.55,-.5),(-.30,-.5),(-.52,-.44),(-.60,-.30),(-.59,-.12),(-.52,-.03),(-.38,.0),(.40,.0),(.62,.03),(.80,.02)]           # away from us, height
    for _ in range(3):
        q=[prof[0]]
        for a,b in zip(prof,prof[1:]): q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        prof=q+[prof[-1]]
    me=bpy.data.meshes.new("board"); v=[]; f=[]; n=len(prof); away=Vector((-math.sin(turn),math.cos(turn),0)); ends=np.linspace(-1.2,3.2,60)
    for e in ends:
        for d,z in prof: v.append(FROM+row*e+away*d+Vector((0,0,z-.001)))
    for i in range(len(ends)-1):
        for j in range(n-1): f.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
    me.from_pydata(v,[],f); me.materials.append(black)
    for p in me.polygons: p.use_smooth=True
    R.add(bpy.data.objects.new("board",me))
    box_=bpy.data.materials.new("softbox"); box_.use_nodes=True; n=box_.node_tree.nodes; n.clear(); L=box_.node_tree.links.new; o=n.new("ShaderNodeOutputMaterial"); ad=n.new("ShaderNodeAddShader"); tr=n.new("ShaderNodeBsdfTransparent"); em=n.new("ShaderNodeEmission"); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); mr=n.new("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"
    L(tc.outputs["Object"],sp.inputs[0]); L(sp.outputs[2],mr.inputs["Value"]); mr.inputs["From Min"].default_value=-.55; mr.inputs["From Max"].default_value=.9; mr.inputs["To Min"].default_value=0; mr.inputs["To Max"].default_value=1.25; L(mr.outputs[0],em.inputs[1]); em.inputs[0].default_value=(.82,.88,1.,1); L(tr.outputs[0],ad.inputs[0]); L(em.outputs[0],ad.inputs[1]); L(ad.outputs[0],o.inputs[0])
    ang=np.radians(np.linspace(150,395,40)); me=bpy.data.meshes.new("softbox"); me.from_pydata([(3.0*math.cos(q),3.0*math.sin(q)+.3,z) for q in ang for z in (-.9,.9)],[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(39)]); me.materials.append(box_); sb=R.add(bpy.data.objects.new("softbox",me)); sb.location=(0,0,1.2); sb.visible_camera=False; sb.visible_diffuse=False; sb.visible_shadow=False
    # the frame of the windscreen
    for n_,pts in (("post_l",[(-2.05,2.2,-.9),(-1.86,2.2,-.25),(-1.60,2.15,.30),(-1.34,2.1,.50),(-.9,2.05,.575)]),("post_r",[(1.62,1.45,-.8),(1.52,1.60,-.2),(1.36,1.75,.28),(1.12,1.85,.47),(.7,1.95,.56)]),("roof",[(-1.1,2.07,.560),(-.5,2.03,.592),(.2,2.,.596),(.9,1.92,.535)])): R.tube(n_,pts,.06,black)
    # the wheel, made round the x axis, which is its axle; turned towards us it is a full circle
    R.wheel=R.add(bpy.data.objects.new("wheel",None)); R.spin=R.add(bpy.data.objects.new("spin",None)); R.spin.parent=R.wheel; r=R.wheel_r; t=.040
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
WHEEL=[0,70,-95,105,-130]                                                 # where it has wrenched itself to, drum by drum
def act(R,f):
    b=f/BEAT; s=b*LONG+(max(0,b-4)**2)*1.6; x,y,z,t=at(s); ks=float(np.interp(s+3,S,KA)); k=int(min(b,12)); e=b-math.floor(b); jolt=math.exp(-e*7)*(1 if b<4.99 else .55)
    q=min(1,max(0,(b-5.9)/2.15)); roll=math.radians(15)*ks/(math.radians(40)/LONG)*(1-.6*q)+math.radians(1.8)*jolt*math.sin(f*2.1)+math.tau*q*q*(3-2*q); pitch=math.atan2(float(np.interp(s+4,S,Z))-z,4.)
    c0,c1,c2,c3=R.chain; c0.location=(0,0,CENTRE); c0.rotation_euler=(0,-roll,0); c1.location=(0,0,-CENTRE); c1.rotation_euler=(-pitch*.8,0,0); c2.rotation_euler=(0,0,t); c3.location=(-x,-y,-(z+1.28+.02*jolt*math.cos(f*2.7)))
    R.cam.location=(.006*jolt*math.sin(f*2.3),-.012*jolt,.010*jolt*math.cos(f*1.9))
    face=R.turn-math.pi/2                                                  # the x axis of the wheel points away from us
    base=Matrix.Rotation(R.turn+math.pi/2,4,"Z")@Matrix.Rotation(-LEAN,4,"Y")
    if b<4:
        a=WHEEL[k]+(WHEEL[k+1]-WHEEL[k])*over(e/.42); M=Matrix.Translation(R.hub)@base
    else:
        u=(b-4)/4; go=1-math.exp(-(b-4)*1.55); p=R.hub.lerp(Vector((.16,1.0,.0)),go)+Vector((.02*math.sin(b*1.3),-.42*math.sin(math.pi*min(1,(b-4)/.9))*math.exp(-(b-4)*1.6),.018*math.sin(b*1.7+1)))
        M=Matrix.Translation(p)@base@Matrix.Rotation(math.radians(-10*go+7*math.sin((b-4)*.9)),4,"Z")@Matrix.Rotation(math.radians(8*go-9*math.sin((b-4)*.8)),4,"Y"); a=WHEEL[4]+46*(b-4)*math.exp(-(b-4)*.35)
    R.wheel.matrix_world=M; R.spin.rotation_euler=(math.radians(a),0,0)
    for o in (R.stub,R.nut): o.matrix_world=Matrix.Translation(R.hub)@base
    # the full stop comes in from the left, where the typed line lost it, and is the button of the horn from then on
    R.cap.hide_render=f<3.5; R.dot.hide_render=not f<3.5; u=1-(1-min(1,max(0,f/3.6)))**1.8; a,b_=seen(-40,503,.9),R.hub+(base@Vector((-.05,0,0))); R.dot.location=a.lerp(b_,u)+Vector((0,0,.10*4*u*(1-u))); k=(.0179*.9/.056)*(1-u)+u; R.dot.scale=(k,k,k)
def seen(x,y,far):
    """The place that is seen at x, y in a picture of 1920 x 1080, so far in front of the camera."""
    p=math.atan(.17); w=18/23.; return far*(Vector((0,math.cos(p),-math.sin(p)))+Vector((1,0,0))*(x-960)/960*w+Vector((0,math.sin(p),math.cos(p)))*(540-y)/960*w)
