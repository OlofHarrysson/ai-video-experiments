"""NO: two black blocks as tall as houses, the N sliding in from the left and the O rolling in from the right, crash together on the drum. In the hole of the music only a spark is left between them; then an acid green light bursts out, throws them apart and shoots the full stop at us, which had got in between.
f = frame since beat 146, 10.667 to the beat; eleven pictures."""
import bpy, math, random
from mathutils import Matrix, Vector
BLUR=.5; FIRST=round((.413+146*60/135)*24); SHARP={"ball":.25}
beat=lambda f: ((FIRST+f+.5)/24-.413)*135/60-146
N=[(-2.62,0),(-2.62,3.1),(-1.62,3.1),(-.84,1.62),(-.84,3.1),(0,3.1),(0,0),(-.95,0),(-1.80,1.60),(-1.80,0)]
RX,RZ=1.50,1.55                                                            # the O
MM=23; AT=Vector((-.30,-4.9,.62)); TO=Vector((.06,0,1.62))
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def mat(n,L,op,*a):
    o=n.new("ShaderNodeMath"); o.operation=op
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: L(v,o.inputs[i])
    return o.outputs[0]
def num(n,name,v): o=n.new("ShaderNodeValue"); o.name=name; o.outputs[0].default_value=v; return o.outputs[0]
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=6; R.camera(AT,TO,mm=MM); R.cam.data.clip_end=200
    black=R.principled("iron","#08090a",rough=.34,spec=.6,coat=.25,bump=.10,scale=5.,rough_noise=.10)
    R.n=R.outline("n",[N],black,depth=1.7,bevel=.045); ring=lambda rx,rz,cx,cz,k=120: [(cx+rx*math.cos(2*math.pi*i/k),cz+rz*math.sin(2*math.pi*i/k)) for i in range(k)]
    R.o=R.outline("o",[ring(RX,RZ,0,0),ring(.47,.52,.02,.16)],black,depth=1.7,bevel=.045); R.pn=R.add(bpy.data.objects.new("pn",None)); R.po=R.add(bpy.data.objects.new("po",None)); R.n.parent=R.pn; R.o.parent=R.po
    floor=R.principled("floor","#020302",rough=.07,spec=.9,coat=.6,bump=.05,scale=.9,rough_noise=.05); R.plane("floor",(200,200),floor,(0,0,0))
    # the light: a wall far behind, white round the place of the blow, then green, then night
    m,n,L=nodes("light"); geo=n.new("ShaderNodeNewGeometry"); sp=n.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"],sp.inputs[0]); q=mat(n,L,"SUBTRACT",sp.outputs[0],num(n,"x",0)); r=mat(n,L,"SUBTRACT",sp.outputs[2],num(n,"z",1.6)); d=mat(n,L,"DIVIDE",mat(n,L,"SQRT",mat(n,L,"ADD",mat(n,L,"MULTIPLY",q,q),mat(n,L,"MULTIPLY",r,r))),num(n,"size",1.))
    cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp; e.interpolation="B_SPLINE"
    for p,c,k in ((.0,"#FAFFC0",3.4),(.14,"#E4FF50",2.3),(.34,"#9CFF08",1.15),(.64,"#1E9A00",.42),(1.,"#001400",.02)):
        el=e.elements.new(p) if 0<p<1 else e.elements[0 if p==0 else -1]; el.position=p; el.color=(*[v*k for v in lin(c)],1)
    L(d,cr.inputs[0]); em=n.new("ShaderNodeEmission"); L(cr.outputs[0],em.inputs[0]); L(num(n,"on",1),em.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(em.outputs[0],o.inputs[0]); R.light=m; R.plane("floor_wall",(60,40),m,(0,6.,19.9),(math.pi/2,0,0))
    R.front=R.area("front",(5,1.2),0,"#9CFF30",(0,-7.,6.5),(0,0,1.2)); R.front.visible_glossy=False; red,n,L=nodes("red"); e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(1.,.0232,.0137,1); lp=n.new("ShaderNodeLightPath"); k=n.new("ShaderNodeMapRange"); k.name="power"; L(mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]),k.inputs["Value"]); k.inputs["To Max"].default_value=1.05; L(k.outputs[0],e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); R.red=R.disc("ball",red); R.fire=red
    R.ember=R.bulb("ember",.10,0,"#FF1408",(.02,-1.42,1.72)); R.ember.visible_glossy=False
    # splinters that the blow tears off
    rnd=random.Random(5); R.bits=[]
    for i in range(54):
        import bmesh
        me=bpy.data.meshes.new(f"bit{i}"); m=bmesh.new(); bmesh.ops.create_icosphere(m,subdivisions=1,radius=1.)
        for v in m.verts: v.co*=rnd.uniform(.55,1.2)
        bmesh.ops.convex_hull(m,input=m.verts); m.to_mesh(me); m.free(); me.materials.append(black); s=.035+.13*rnd.random()**2.6; o=R.add(bpy.data.objects.new(f"bit{i}",me)); a=rnd.uniform(0,2*math.pi); out=rnd.uniform(.25,1.)
        o["size"]=(s*rnd.uniform(.5,1.1),s*rnd.uniform(.6,1.3),s*rnd.uniform(.8,1.9)); o["from"]=(rnd.uniform(-.1,.2),rnd.uniform(-.9,.1),rnd.uniform(.5,2.9)); o["v"]=(7.5*out*math.cos(a),-rnd.uniform(.5,9.),5.5*out*math.sin(a)+2.2); o["turn"]=[rnd.uniform(-9,9) for _ in range(3)]; R.bits.append(o)
def scr(R,x,y,far): k=MM/36*1920; return R.M@Vector(((x-960)/k*far,(540-y)/k*far,-far))
def act(R,f):
    b=max(0.,beat(f)); i=int(f); go=b-.285; n=R.light.node_tree.nodes
    apart=1.15 if i<=0 else 0.; back=.40*(1-math.exp(-max(0,go)*4.5))         # how far apart they are: before the blow, and thrown back after it
    quake=(.07*math.exp(-max(0,b-.09)*13)+(.10*math.exp(-go*8) if go>0 else 0)); ang=f*2.4
    at=AT+Vector((quake*math.cos(ang),(-.25*(1-math.exp(-max(0,go)*5))),quake*.7*math.sin(ang*1.7))); v=TO-at; M=Matrix.Translation(at)@v.to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(math.radians(-3+10*quake*math.sin(ang)),4,"Z"); R.cam.location=M.translation; R.cam.rotation_euler=M.to_euler(); R.M=M
    t=max(0.,go)*60/135                                                    # seconds since the burst
    for o in R.bits: a,v,w=o["from"],o["v"],o["turn"]; o.location=[a[j]+v[j]*t-(4.9*t*t if j==2 else 0) for j in range(3)]; o.rotation_euler=[q*t for q in w]; o.scale=tuple(q*(1 if go>0 else .001) for q in o["size"])
    lean=-7 if i<=0 else 4.5*math.exp(-max(0,b-.09)*5)-3.2*smooth(go/.35)      # the N leans back while it slides, and nods with the blow
    R.pn.location=(-apart-back*.9,0,.015+.04*math.sin(math.radians(abs(lean)))*2.6); R.pn.rotation_euler=(0,math.radians(lean),0)
    x=RX+apart*1.15+back; R.po.location=(x,0,RZ+.01); R.po.rotation_euler=(0,-(x-RX)/RX-.10+.30*0,0)
    on,size=(.9,5.5) if i<=0 else (.10,2.2) if go<0 else (1.0+1.6*math.exp(-go*7),8.2-3.*math.exp(-go*9))
    n["on"].outputs[0].default_value=on; n["size"].outputs[0].default_value=size; n["x"].outputs[0].default_value=.10; n["z"].outputs[0].default_value=2.0; R.front.data.energy=30*min(1,on); R.ember.data.energy=620*(1. if i==1 else 1.35) if 0<i and go<0 else 0
    # the full stop: falls into the gap, is caught, and shot out towards us
    if i<=0: p=(1120,120,15.)
    elif go<0: p=(972,505,30.-3*i)
    else:
        t=min(1.,go/(1-.285-.047)); u=1-(1-t)**2.2; p=(972+(1306.8-972)*u,505+(842.5-505)*u-330*4*u*(1-u)*.55,24+150*(4*u*(1-u))**1.5*.55+(15.2-24)*u)
    R.fire.node_tree.nodes["power"].inputs["To Min"].default_value=260. if 0<i and go<0 else 30.; far=3. if go>0 or i<=0 else 4.02; c=scr(R,p[0],p[1],far); R.red.location=c; R.red.rotation_euler=R.cam.rotation_euler; s=p[2]*far/(MM/36*1920); q=(.66 if i==1 else .58) if go<0 and i>0 else 1.; R.red.scale=(s*q,s/q**.7,s)   # squeezed between the two
