"""SOMEONE / ANYONE / NO ONE. A concert under a wall of light: on every drum the crowd goes up, throws the ball and the whole hall changes colour.
With the last drum it is thrown highest; while it hangs there every lamp goes out. It comes down into the same hall without anybody in it, seen from the far end: on one piano note NO lights up, on the next ONE, and then even that goes.
f = frame since beat 76, 10.667 to the beat. Shapes come from crowd_shapes.py."""
import bpy, json, math, random
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; D=json.loads((HERE/"made/crowd.json").read_text()); BLUR=.5; SHARP={"ball":.45}
beat=lambda f: ((821+f+.5)/24-.413)*135/60-76; frame=lambda b: round((.413+(76+b)*60/135)*24)-821
U=2.865; FRONT=14.5; LOW=.20; GAPZ=.09*U                                     # how high a row of letters is; where the sign stands
SIZE=.3                                                                    # the ball
DARK=8.45                                                                  # the lamps go out
# ---- where we stand: place, what we look at, lens, how far the picture is turned, how far it is shifted up
CAMS=[dict(at=(-1.0,2.9,1.35),to=(-.05,FRONT,2.85),mm=24,roll=-4.),
      dict(at=(-7.3,5.3,1.15),to=(-.25,FRONT,3.2),mm=20,roll=7.),
      dict(at=(6.0,4.9,.9),to=(.75,FRONT,3.55),mm=19,roll=-9.),
      dict(at=(0,0,1.9),to=(0,FRONT,1.9),mm=24,roll=0.,shift=20/1920),
      dict(at=(0,-10.5,3.3),to=(0,FRONT,2.05),mm=24,roll=0.)]
SHOTS=[0,2,4,6]; CUTS=tuple(frame(b) for b in SHOTS[1:])
EMPTY=8.7                                                                  # from here on the hall is empty; the change is hidden in the dark
shot=lambda b: 4 if b>=EMPTY else max(i for i,s in enumerate(SHOTS) if b>=s-.005)
# ---- colours, drum by drum: the letters from left to right, the beams in turn, the wall behind
LOOKS=[(["#FF5A00","#FF8A00","#FFB400","#FF3CB4","#FF0A96"],["#6A14FF","#3A0CFF"],.90,["#4A0CFF","#7A14FF"]),
       (["#00A8FF","#00D8FF","#38F0FF","#00D8FF","#00A8FF"],["#FF0AA8","#8A10FF"],.95,["#C80096","#7A10FF"]),
       (["#FFB000","#FFC800","#FFE000","#FFC800","#FFB000"],["#0A28FF","#0068FF"],.85,["#0A1EFF","#0050FF"]),
       (["#FF0A96","#FF1EA8","#FF50C0","#FF1EA8","#FF0A96"],["#00FFB0","#00A8FF"],.80,["#00B48C","#0078FF"]),
       (["#00FF50","#30FF60","#A0FF50","#30FF60","#00FF50"],["#FF0AB4","#7A10FF"],.80,["#8A00C8","#4A10FF"]),
       (["#FF6400","#FF8200","#FFAA00","#FF8200","#FF6400"],["#00B4FF","#0A32FF"],.85,["#0078FF","#0A28FF"]),
       (["#6414FF","#8A28FF","#C83CFF","#FF28C8","#FF0A96"],["#B4FF00","#00FF78"],.80,["#00A050","#008CA0"]),
       (["#00FFB4","#00F0E0","#00C8FF","#0A78FF","#0A46FF"],["#FF0AA8","#FF6A00"],.85,["#DC0082","#8A10FF"]),
       (["#FF8200","#FFB400","#FFDC50","#FF50C8","#FF1EA8"],["#FFC000","#00C8FF","#FF0AA8","#7A1EFF"],1.,["#5014FF","#C80AC8"])]     # letters, beams, how white their middle is, smoke
WORDS=["SOME","SOME","ANY","ANY"]
# ---- the ball on the screen of the shot it is in: (beat, x, y, distance), and how high it goes on the way to the next one (pixels above the straight line)
Q=SIZE*1280
WAY=[[(0,163,814,Q/78),(1,1290,742,8.4),(2,560,800,7.2)],[(2,560,800,7.2),(3,1420,800,8.0),(4,900,780,7.0)],[(4,900,780,7.0),(5,1270,812,7.6),(6,690,742,7.6)],[(6,690,742,7.6),(7,1210,752,8.6),(8,960,760,7.2)]]
UP=[[470,430],[420,400],[470,440],[400,420]]
def scr(c,x,y,far):
    """The place seen at x, y of a 1920 x 1080 picture, so far in front of the camera c."""
    M=c["M"]; k=c["mm"]/36*1920; return M@Vector(((x-960)/k*far,(540+c.get("shift",0)*1920-y)/k*far,-far))
def pose(c):
    q=(Vector(c["to"])-Vector(c["at"])).to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(math.radians(c["roll"]),4,"Z"); return Matrix.Translation(Vector(c["at"]))@q
# ---- the last throw and the empty hall, on the screen of the last camera
G0=4551.; TP=8.521                                                          # how fast it falls, in pixels per beat squared; when it hangs at the top
LAND=9.08                                                                  # the ball is on the floor in the same picture in which the lamp comes on
HOPS=[(LAND,10.02,372.),(10.02,10.60,118.),(10.60,10.92,34.),(10.92,11.10,8.)]
FAR=11.5                                                                   # how far away it comes down in the empty hall
def last(b):
    x=960-36*min(1,max(0,b-8))-52*max(0,min(1,b-9))-44*max(0,min(1,b-10))-150*(1-math.exp(-max(0,b-11)*.9)); M=pose(CAMS[4]); k=CAMS[4]["mm"]/36*1920; foot=540-(SIZE-M[2][3]+FAR*M[2][2])/M[2][1]/FAR*k   # where on the screen it lies on the floor
    if b<LAND: u=min(1,max(0,(b-EMPTY)/(LAND-EMPTY))); return x,852.+(foot-852.)*u-.5*G0*((LAND-TP)**2-(b-TP)**2),7.2*(FAR/7.2)**u
    for a,e,h in HOPS:
        if b<e: t=(b-a)/(e-a); return x,foot-4*h*t*(1-t)*7.2/FAR,FAR
    return x,foot,FAR
def where(b):
    if b>=8: return (shot(b),)+last(b)
    i=shot(b); w=WAY[i]; j=0 if b<w[1][0] else 1; (b0,x0,y0,d0),(b1,x1,y1,d1)=w[j],w[j+1]; t=min(1,max(0,(b-b0)/(b1-b0))); return i,x0+(x1-x0)*t,y0+(y1-y0)*t-4*UP[i][j]*t*(1-t),d0+(d1-d0)*t
# ---- materials
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def num(n,name,v): o=n.new("ShaderNodeValue"); o.name=name; o.outputs[0].default_value=v; return o.outputs[0]
def mat(n,L,op,*a,clamp=False):
    o=n.new("ShaderNodeMath"); o.operation=op; o.use_clamp=clamp
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: L(v,o.inputs[i])
    return o.outputs[0]
def lamp_letters(R,word):
    """Milk glass with lamps behind it: brighter in the middle of the strokes, colours from left to right, and a band of light that runs from the rim inwards on a drum. The flanks are black and polished."""
    m,n,L=nodes("lamp_"+word); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); mp=n.new("ShaderNodeMapping"); W=D["wide"]+.2
    mp.inputs["Scale"].default_value=(1/U/W,1/U/1.2,0); mp.inputs["Location"].default_value=(.5,.1/1.2,0); L(tc.outputs["Object"],mp.inputs[0]); im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(HERE/f"made/deep_{word}.png")); im.image.colorspace_settings.name="Non-Color"; im.extension="EXTEND"; L(mp.outputs[0],im.inputs[0]); d=mat(n,L,"MULTIPLY",im.outputs[0],.5)  # depth in rows
    u=mat(n,L,"MULTIPLY_ADD",sp.outputs[0],1/(D["wide"]*U),.5); u=mat(n,L,"ADD",u,num(n,"slide",0)); u=mat(n,L,"PINGPONG",u,1.)
    cr=n.new("ShaderNodeValToRGB"); cr.name="colours"; e=cr.color_ramp; e.interpolation="EASE"
    while len(e.elements)<5: e.elements.new(.5)
    for i,el in enumerate(e.elements): el.position=(.0,.24,.5,.76,1.)[i]
    L(u,cr.inputs[0])
    soft=mat(n,L,"SMOOTH_MIN",mat(n,L,"DIVIDE",d,.15),1.,.4); face=mat(n,L,"MULTIPLY_ADD",soft,.55,.45)
    eye=n.new("ShaderNodeLightPath").outputs["Is Camera Ray"]; hot=n.new("ShaderNodeMix"); hot.data_type="RGBA"; L(mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY_ADD",eye,.75,.25),mat(n,L,"MULTIPLY",mat(n,L,"POWER",soft,2.2),num(n,"white",.8)),clamp=True),hot.inputs[0]); L(cr.outputs[0],hot.inputs[6]); hot.inputs[7].default_value=(1,1,1,1); hot.name="core"
    band=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",d,num(n,"band",-1)),.030); band=mat(n,L,"EXPONENT",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",band,band),-1.)); face=mat(n,L,"MULTIPLY_ADD",band,num(n,"ring",0),face)
    ab=mat(n,L,"ABSOLUTE",n.new("ShaderNodeSeparateXYZ").outputs[2]); s2=ab.node.inputs[0].links[0].from_node; L(tc.outputs["Normal"],s2.inputs[0]); front=mat(n,L,"SUBTRACT",mat(n,L,"MULTIPLY",ab,4.),3.,clamp=True)
    lp=n.new("ShaderNodeLightPath"); see=mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]); k=n.new("ShaderNodeMapRange"); k.name="power"; L(see,k.inputs["Value"]); k.inputs["To Min"].default_value=3.4; k.inputs["To Max"].default_value=1.5
    st=mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",face,front),k.outputs[0]),num(n,"on",1)); em=n.new("ShaderNodeEmission"); L(hot.outputs[2],em.inputs[0]); L(st,em.inputs[1])
    gl=n.new("ShaderNodeBsdfPrincipled"); gl.inputs["Base Color"].default_value=(.004,.004,.005,1); gl.inputs["Roughness"].default_value=.16; ad=n.new("ShaderNodeAddShader"); L(em.outputs[0],ad.inputs[0]); L(gl.outputs[0],ad.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(ad.outputs[0],o.inputs[0]); return m
def beam_material(i):
    """Light in smoke: brightest along its middle and near its lamp."""
    m,n,L=nodes(f"beam{i}"); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); x,y=sp.outputs[0],sp.outputs[1]
    w=mat(n,L,"MULTIPLY_ADD",y,num(n,"open",.11),.10); a=mat(n,L,"DIVIDE",x,w); g=mat(n,L,"EXPONENT",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",a,a),-2.2)); fall=mat(n,L,"EXPONENT",mat(n,L,"MULTIPLY",y,-.105)); start=mat(n,L,"MULTIPLY",y,1.2,clamp=True)
    no=n.new("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.inputs["Scale"].default_value=.42; no.inputs["Detail"].default_value=3.; no.name="smoke"; geo=n.new("ShaderNodeNewGeometry"); L(geo.outputs["Position"],no.inputs["Vector"]); sm=mat(n,L,"MULTIPLY_ADD",no.outputs[0],1.9,-.35); sm=mat(n,L,"MAXIMUM",sm,.12)
    st=mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",g,fall),mat(n,L,"MULTIPLY",start,sm)),num(n,"on",1)); em=n.new("ShaderNodeEmission"); em.name="lamp"; L(st,em.inputs[1]); tr=n.new("ShaderNodeBsdfTransparent"); ad=n.new("ShaderNodeAddShader"); L(em.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(ad.outputs[0],o.inputs[0]); return m
def lamp(name,rgb,seen,gives):
    m,n,L=nodes(name); e=n.new("ShaderNodeEmission"); e.name="lamp"; e.inputs[0].default_value=(*rgb,1); lp=n.new("ShaderNodeLightPath"); k=n.new("ShaderNodeMapRange"); k.name="power"; L(mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]),k.inputs["Value"]); k.inputs["To Min"].default_value=gives; k.inputs["To Max"].default_value=seen; L(mat(n,L,"MULTIPLY",k.outputs[0],num(n,"on",1)),e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); return m
# ---- shapes
def solid(R,name,rings,mat_,depth,bevel,scale=1.,res=2):
    """A cut-out as thick as depth, standing in the xz plane with a round edge, as a mesh that can be used many times."""
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=depth/2; c.bevel_depth=bevel; c.bevel_resolution=res; c.offset=-bevel
    for r in rings:
        sp=c.splines.new("POLY"); sp.points.add(len(r)-1); sp.use_cyclic_u=True
        for q,(x,y) in zip(sp.points,r): q.co=(x*scale,y*scale,0,1)
    o=bpy.data.objects.new(name,c); R.add(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mat_); return me
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=40; sc.cycles.sample_clamp_indirect=6; R.camera((0,0,1.9),(0,FRONT,1.9),mm=24,focus=8.,fstop=.8)
    for c in CAMS: c["M"]=pose(c)
    wall=R.principled("wall","#060608",rough=.42,spec=.5); R.plane("floor_wall",(60,24),wall,(0,FRONT+1.15,12-.02),(math.pi/2,0,0))
    floor=R.principled("floor","#0a0a0c",rough=.18,spec=.75,bump=.10,scale=.9,rough_noise=.13); R.plane("floor",(90,90),floor,(0,FRONT-40,0)); R.ground=floor
    # the hall itself, which is only seen when it is empty: ribs along the walls, girders under the roof with dead lamps on them, loudspeakers beside the letters
    grey=R.principled("hall","#3a3d44",rough=.45,spec=.5); R.hall=[]
    def block(name,size,at):
        x,y,z=(q/2 for q in size); me=bpy.data.meshes.new(name); me.from_pydata([(i*x,j*y,l*z) for i in (-1,1) for j in (-1,1) for l in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(grey); o=R.add(bpy.data.objects.new("floor_"+name,me)); o.location=at; R.hall.append(o); return o
    for s in (-1,1):
        R.hall.append(R.plane(f"floor_side{s}",(60,14),grey,(s*15.5,FRONT-28,7),(math.pi/2,0,s*-math.pi/2)))
        for j in range(8): block(f"rib{s}{j}",(.9,.5,14),(s*15.1,FRONT-1.5-4.2*j,7))
        for j in range(5): block(f"box{s}{j}",(2.1,1.5,1.16),(s*(10.3+.05*(j%2)),FRONT-.3,.75+1.22*j))
    for j in range(6):
        for h in (0,.55): block(f"girder{j}{h}",(31,.10,.10),(0,FRONT-2-4.2*j,9.0+h))
        for i in range(21): block(f"brace{j}{i}",(.05,.05,.78),(-15+1.5*i,FRONT-2-4.2*j,9.28)).rotation_euler=(0,math.radians(45 if i%2 else -45),0)
        for i in range(8): o=R.lathe(f"floor_lamp{j}{i}",[(0,0),(0,.20),(.5,.24),(.5,0)],grey,seg=20); o.location=(-12.6+3.6*i,FRONT-2-4.2*j,8.86); o.rotation_euler=(0,math.pi/2,0); R.hall.append(o)
    R.rows={}
    for w in D["rows"]:
        m=lamp_letters(R,w); o=R.add(bpy.data.objects.new("floor_"+w,solid(R,w,D["rows"][w],m,.55,.03,U,3))); o.rotation_euler=(math.pi/2,0,0); o.location=(0,FRONT+.28,LOW+(0 if w=="ONE" else U+GAPZ)); R.rows[w]=(o,m)
    # the beams: flat fans of light behind the letters
    R.beams=[]; rng=random.Random(4)
    for i in range(26):
        me=bpy.data.meshes.new(f"beam{i}"); me.from_pydata([(-7,0,0),(7,0,0),(7,46,0),(-7,46,0)],[],[(0,1,2,3)]); m=beam_material(i); me.materials.append(m); o=R.add(bpy.data.objects.new(f"beam{i}",me)); o.visible_diffuse=False; o.visible_shadow=False; side=i%2
        R.beams.append((o,m,dict(x=-7.6+15.2*i/17 if i<18 else (-1)**i*(9.0+1.5*((i-18)//2)),i=i,rate=rng.uniform(.6,1.2),ph=rng.uniform(0,6.28))))
    R.haze=[]
    for i in (0,1):
        m,n,L=nodes(f"haze{i}"); geo=n.new("ShaderNodeNewGeometry"); sp=n.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"],sp.inputs[0]); q=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",sp.outputs[0],(-5.,5.)[i]),9.5); r=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",sp.outputs[2],(5.2,2.6)[i]),5.); g=mat(n,L,"EXPONENT",mat(n,L,"MULTIPLY",mat(n,L,"ADD",mat(n,L,"MULTIPLY",q,q),mat(n,L,"MULTIPLY",r,r)),-1.))
        no=n.new("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.name="smoke"; no.inputs["Scale"].default_value=.30; no.inputs["Detail"].default_value=5.; no.inputs["Distortion"].default_value=1.2; L(geo.outputs["Position"],no.inputs["Vector"]); sm=mat(n,L,"MAXIMUM",mat(n,L,"MULTIPLY_ADD",no.outputs[0],2.4,-.62),.05); em=n.new("ShaderNodeEmission"); em.name="lamp"; L(mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",g,sm),num(n,"on",1)),em.inputs[1]); tr=n.new("ShaderNodeBsdfTransparent"); ad=n.new("ShaderNodeAddShader"); L(em.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(ad.outputs[0],o.inputs[0])
        h=R.plane(f"floor_haze{i}",(60,24),m,(0,FRONT+1.08-.02*i,12),(math.pi/2,0,0)); h.visible_shadow=False; h.visible_diffuse=False; R.haze.append((h,m))
    # the crowd, set up anew for every camera: where a head or a hand is seen, and how far away
    skin=R.principled("people","#020203",rough=.34,spec=.55); far_skin=skin; heads=[solid(R,f"head{i}",[p["ring"]],skin,.09,.022,1.75) for i,p in enumerate(D["people"])]; hands=[solid(R,f"arm{i}",[p["ring"]],skin,.05,.013,1.05) for i,p in enumerate(D["arms"])]; R.crowd=[[],[],[],[]]; R.reach=[]; R.mass=[]
    tops=[p["top"]*1.75 for p in D["people"]]; htops=[max(y for _,y in p["ring"])*1.05 for p in D["arms"]]
    LAYERS=[[(1.5,3,1010,1060),(2.3,6,930,985),(3.3,9,880,930),(4.6,13,845,885),(6.2,18,818,850),(8.0,24,800,825)],
            [(1.3,2,1030,1090),(2.1,5,960,1010),(3.0,8,900,950),(4.2,12,860,900),(5.6,16,830,865)],
            [(1.2,2,1040,1090),(1.9,5,975,1030),(2.8,8,915,960),(3.8,11,870,910),(5.0,15,840,875)],
            [(1.7,4,965,1040),(2.5,7,915,965),(3.5,10,872,915),(4.8,14,835,870),(6.4,20,806,835),(8.4,27,785,806),(10.8,34,768,785)]]
    for k,c in enumerate(CAMS[:4]):
        rng=random.Random(20+k); E=c["M"].translation; turned=lambda p: math.atan2(-(p-E).x,(p-E).y); F=c["mm"]/36*1920; tilt=math.radians(c["roll"])
        def stand(me,top,x,y,d,size,mirror,kind,amp):
            p=scr(c,x,y,d); yaw=turned(p); o=R.add(bpy.data.objects.new(f"p{k}_{len(R.crowd[k])}",me)); s=size*(-1 if mirror else 1); foot=p-Vector((0,0,top*size)); R.crowd[k].append((o,dict(foot=foot,s=(s,size,size),yaw=yaw,late=rng.uniform(0,.085)+.006*d,amp=amp,sway=rng.uniform(-1,1),lean=math.radians(rng.uniform(-7,7)),kind=kind,ph=rng.uniform(0,6.28))))
        for d,n,y0,y1 in LAYERS[k]:
            a,b_=(scr(c,x_,y1+.13*F/d,d+.28) for x_ in (-900,2820)); me=bpy.data.meshes.new("mass"); me.from_pydata([tuple(a),tuple(b_),tuple(b_-Vector((0,0,4))),tuple(a-Vector((0,0,4)))],[],[(0,1,2,3)]); me.materials.append(skin); o=R.add(bpy.data.objects.new(f"floor_mass{k}_{d}",me)); R.mass.append((o,k))
            wide=F*.46/d; step=(1920+2*wide)/n
            for j in range(n):
                x=-wide+step*(j+.5+rng.uniform(-.28,.28)); i=rng.randrange(len(heads)); edge=abs(x-960)/960; stand(heads[i],tops[i],x,rng.uniform(y0,y1)-22*edge,d+rng.uniform(-.2,.2),rng.uniform(.92,1.06),rng.random()<.5,0,rng.uniform(.05,.11))
                for _ in range(2 if rng.random()<.42 else 1):
                    if rng.random()<.16: continue
                    i=rng.randrange(len(hands)); up=rng.uniform(.34,.60)*F/d; up=min(up,rng.uniform(70,150)+ (230 if edge>.62 and d<4 else 0)); stand(hands[i],htops[i],x+rng.uniform(-.34,.34)*F/d,(y0+y1)/2-up,d+rng.uniform(-.25,.25),rng.uniform(.9,1.08),rng.random()<.5,1,rng.uniform(.10,.24))
        for (b,x,y,d) in (WAY[k][1:] if k<3 else WAY[k][1:]):           # the hands that throw the ball
            for s,i in ((-1,(5*int(b)+3)%24),(1,(7*int(b)+11)%24)):
                p=scr(c,x+s*.17*F/d,y+.30*F/d*SIZE/.3,d+.05); yaw=turned(p); o=R.add(bpy.data.objects.new(f"t{k}_{b}_{s}",hands[i])); R.reach.append((o,dict(k=k,b=b,foot=p-Vector((0,0,htops[i]*1.05)),yaw=yaw,s=(s*1.05,1.05,1.05),lean=s*.14)))
    red=(1.,.0232,.0137); R.red=lamp("red",red,1.05,5.); R.ball_=R.ball("ball",SIZE,(0,0,0),R.red)
def over(t,s=1.9): t=min(1,max(0,t))-1; return 1+(s+1)*t**3+s*t*t
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def thrust(t):
    """Up on the drum, then slowly down until the next one."""
    k=math.floor(t); e=t-k; return over(e/.17) if e<.17 else 1-smooth((e-.17)/.83)
def act(R,f):
    b=max(0.,beat(f)); i=shot(b); c=CAMS[i]; k=int(min(8,math.floor(b+.005))); e=b-k if b<8 else b-8; dark=b>=DARK; empty=b>=EMPTY; jolt=math.exp(-e*6.5)*(0 if dark else 1)*(1.6 if k==8 else 1)
    R.scene.render.use_motion_blur=True; cam=R.cam; cam.data.dof.focus_distance=8. if not empty else 17.
    for o in R.hall: o.hide_render=not empty
    R.ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.003,.003,.004,1) if not empty else (.03,.03,.034,1)
    cam.data.lens=c["mm"]; cam.data.shift_y=c.get("shift",0); push=(b-SHOTS[i])*(.16 if i<3 else .05) if not dark else .05*(DARK-SHOTS[3]); M=c["M"]@Matrix.Translation(Vector((.020*jolt*math.sin(f*2.3),.045*jolt,-push-.10*jolt)))@Matrix.Rotation(math.radians(.7)*jolt*math.sin(k*2.4+1),4,"Z"); cam.location=M.translation; cam.rotation_euler=M.to_euler()
    # the letters
    look=LOOKS[k]; word=WORDS[min(3,int(b/2))] if b<DARK+.25 else "NO"; on=.84+.36*math.exp(-e*3.4)
    if k==8: on=1.25+.5*math.exp(-e*5)
    die=math.exp(-(b-DARK)*11) if dark else 1.; on*=die
    levels={w:0. for w in R.rows}; levels[word]=levels["ONE"]=on
    if empty:
        gone=1-smooth((b-10.95)/.72); note=lambda at,a: 0 if b<at-.005 else a*(.52+.48*math.exp(-(b-at)*1.5))*(1+.9*math.exp(-(b-at)*9))*gone; levels={w:0. for w in R.rows}; levels["NO"]=note(9.,1.15); levels["ONE"]=note(10.,1.15); blue=max(levels["NO"],0)+max(levels["ONE"],0)
    for w,(o,m) in R.rows.items():
        v=levels[w]; o.hide_render=not (w=="ONE" or w==(word if not empty else "NO")); n=m.node_tree.nodes; n["on"].outputs[0].default_value=v; n["slide"].outputs[0].default_value=.10*e if not empty else 0
        n["band"].outputs[0].default_value=-.05+.62*e if not dark else -1; n["ring"].outputs[0].default_value=1.5*math.exp(-e*2.2)
        st=look[0] if not empty else ["#1018FF","#1224FF","#1830FF","#1224FF","#1018FF"]; gone=1-smooth((b-10.95)/.72); n["white"].outputs[0].default_value=look[2]*die**.8 if not empty else .9; n["core"].inputs[7].default_value=(1,1,1,1) if not empty else (.16*gone,.55*gone**1.5,1.,1); n["power"].inputs["To Min"].default_value=3.4 if not empty else 46.
        for el,h in zip(n["colours"].color_ramp.elements,st):
            q=R.lin(h)
            if dark and not empty: g=math.exp(-(b-DARK)*9); q=(q[0],q[1]*(.25+.75*g),q[2]*(.35+.65*g))
            el.color=(*q,1)
    # the beams
    cols=look[1]; n_=len(R.beams)
    for o,m,p in R.beams:
        j=p["i"]; out_=j>=18; u=p["x"]/7.6; top=j%3!=2 or out_; swing=math.sin(k*1.9+j*.7)*16+(10*math.sin(b*2.1*p["rate"]+p["ph"])); ang=math.radians(-u*(52 if not out_ else 20)+swing*.8 if top else 180+u*58-swing*.5)
        o.location=(p["x"],FRONT+.95+.006*j,((LOW+2*U-.2) if not out_ else .2) if top else LOW+.9); o.rotation_euler=(math.pi/2,-ang,0) if False else (Matrix.Rotation(-ang,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")).to_euler(); n=m.node_tree.nodes
        v=(.35+1.15*math.exp(-e*2.6))*(1 if (j+k)%4 else .25)*(1.5 if k==8 else 1); v*=0 if dark else 1; n["on"].outputs[0].default_value=1.35*v; n["lamp"].inputs[0].default_value=(*R.lin(cols[(j+k)%len(cols)]),1); n["smoke"].inputs["W"].default_value=b*.35; n["open"].outputs[0].default_value=.10+.05*math.sin(j*1.7+k); o.hide_render=dark
    for i_,(o,m) in enumerate(R.haze): n=m.node_tree.nodes; o.hide_render=dark and not empty; n["lamp"].inputs[0].default_value=(*R.lin(look[3][i_] if not empty else "#1428FF"),1); n["on"].outputs[0].default_value=(.20+.40*math.exp(-e*2.6))*(1.6 if k==8 else 1) if not empty else .085*blue; n["smoke"].inputs["W"].default_value=b*.22+3*i_
    # the crowd
    for q,group in enumerate(R.crowd):
        for o,p in group:
            o.hide_render=q!=i or empty
            if q!=i: continue
            t=b-p["late"]; r=thrust(t)*(1.9 if k==8 else 1) if t>0 else thrust(t+1)*.3; z=p["amp"]*r; sw=math.sin((b+p["sway"]*.12)*math.pi+ (0 if p["sway"]>0 else .4)); o.location=p["foot"]+Vector((0,0,z)); o.scale=p["s"]; o.rotation_euler=(math.pi/2,p["lean"]*(.6+.4*r)+math.radians(4.5 if p["kind"] else 1.6)*sw,p["yaw"])
    for o,q in R.mass: o.hide_render=q!=i or empty
    for o,p in R.reach:
        t=b-p["b"]; o.hide_render=p["k"]!=i or empty or t<-.55 or t>.9
        if p["k"]!=i: continue
        r=smooth((t+.5)/.5) if t<0 else 1+.22*math.sin(min(1,t/.16)*math.pi*.5)-1.25*smooth((t-.16)/.7); o.location=p["foot"]+Vector((0,0,1.1*(r-1)+(.25*max(0,r-1)))); o.scale=p["s"]; o.rotation_euler=(math.pi/2,p["lean"],p["yaw"])
    # the ball
    q,x,y,d=where(b); o=R.ball_; o.location=scr(CAMS[q],x,y,d); g=1-smooth((b-11.05)/.62); n=R.red.node_tree.nodes; n["on"].outputs[0].default_value=g; o.hide_render=g<=.002; n["power"].inputs["To Min"].default_value=5. if not dark else 30.
