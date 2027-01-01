"""BURN THE SERVER: six computer racks as tall as towers that spell the word, in a dark hall, with their small blue lamps. BURN THE catches fire in the air above them on the drum, the fire gets up behind the towers, the lamps go out one tower after the other; in the hole of the next drum all of it is sucked in, and bursts out again. The full stop is the last lamp that works.
f = frame since beat 134.75, 10.667 to the beat. Shapes from type_shapes.py, flames from fire.py."""
import bpy, json, math
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; T=json.loads((HERE/"made/type.json").read_text()); FIRE=HERE.parent/"output-rooms/fire"; BLUR=.5; FIRST=round((.413+134.75*60/135)*24); SHARP={"ball":.5}
beat=lambda f: ((FIRST+f+.5)/24-.413)*135/60-134.75
S=2.75; GAP=.20; DEEP=1.15; MM=20; AT=Vector((2.1,-7.0,.48)); TO=Vector((.18,0,2.50)); WIDE=max(x for l in T["SERVER"] for p in l for x,_ in p[0]); X=[-(WIDE*S+5*GAP)/2+i*GAP for i in range(6)]
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def mat(n,L,op,*a):
    o=n.new("ShaderNodeMath"); o.operation=op
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: L(v,o.inputs[i])
    return o.outputs[0]
def power(n,L,cam,gives):
    """How strong a lamp is: for the eye and for mirrors, and for what it lights; times the switch 'on'."""
    lp=n.new("ShaderNodeLightPath"); k=n.new("ShaderNodeMapRange"); k.name="power"; L(mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]),k.inputs["Value"]); k.inputs["To Min"].default_value=gives; k.inputs["To Max"].default_value=cam; on=n.new("ShaderNodeValue"); on.name="on"; on.outputs[0].default_value=1; return mat(n,L,"MULTIPLY",k.outputs[0],on.outputs[0])
def lamp(name,rgb,cam,gives): m,n,L=nodes(name); e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(*rgb,1); L(power(n,L,cam,gives),e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); return m
def flames(R,name,pictures,w,h,at,cam,gives,flip=False,times=1):
    """A picture plane of light that covers what is behind it only where the picture says so; at: the middle of its lower edge. times: the picture repeats itself to the side."""
    m,n,L=nodes(name); tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=((-1 if flip else 1)/w,1/h,0); mp.inputs["Location"].default_value=(.5,.5,0); L(tc.outputs["Object"],mp.inputs[0]); im=n.new("ShaderNodeTexImage"); im.name="picture"; im.extension="REPEAT" if times>1 else "CLIP"; L(mp.outputs[0],im.inputs[0]); im.image=pictures[0]
    tint=n.new("ShaderNodeVectorMath"); tint.operation="MULTIPLY"; tint.name="tint"; tint.inputs[1].default_value=(1,1,1); L(im.outputs[0],tint.inputs[0]); e=n.new("ShaderNodeEmission"); L(tint.outputs[0],e.inputs[0]); L(power(n,L,cam,gives),e.inputs[1]); t=n.new("ShaderNodeBsdfTransparent"); c=n.new("ShaderNodeCombineColor"); [L(mat(n,L,"SUBTRACT",1.,im.outputs[1]),q) for q in c.inputs if pictures[0].channels==4 and name=="words"]; c.inputs[0].default_value=c.inputs[1].default_value=c.inputs[2].default_value=1.; L(c.outputs[0],t.inputs[0]); a=n.new("ShaderNodeAddShader"); L(e.outputs[0],a.inputs[0]); L(t.outputs[0],a.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(a.outputs[0],o.inputs[0]); p=R.plane("floor_"+name,(w*times,h),m,(at[0],at[1],at[2]+h/2),(math.pi/2,0,0)); p.visible_shadow=False; return m
def show(m,picture,on,tint): n=m.node_tree.nodes; n["picture"].image=picture; n["on"].outputs[0].default_value=on; n["tint"].inputs[1].default_value=tint
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=7; sc.cycles.transparent_max_bounces=12; R.camera(AT,TO,mm=MM); R.cam.data.clip_end=200
    steel=R.principled("rack","#1c2430",rough=.30,metal=.75,coat=.3,bump=.08,scale=6.,rough_noise=.10); inner=R.principled("inner","#05070a",rough=.5)
    R.plane("floor",(200,200),R.principled("floor","#040406",rough=.08,spec=.9,coat=.6,bump=.06,scale=.9,rough_noise=.05),(0,0,0)); import bmesh; R.blue=[]
    for i,(units,l) in enumerate(zip(T["racks"],T["SERVER"])):
        X0=X[i]
        for j,(r,_) in enumerate(units): R.outline(f"u{i}_{j}",[[(X0+x*S,y*S) for x,y in r]],steel,depth=DEEP,bevel=.012).location=(0,0,.02)
        R.outline(f"core{i}",[[(X0+x*S,y*S) for x,y in r] for r in l[0]],inner,depth=DEEP-.16,bevel=0.).location=(0,0,.02)
        m=lamp(f"blue{i}",lin("#4CC4FF"),5.5,40.); R.blue.append(m); me=bpy.data.meshes.new(f"lamps{i}"); b=bmesh.new()
        for _,ls in units:
            for x,y in ls: bmesh.ops.create_circle(b,cap_ends=True,segments=14,radius=.026,matrix=Matrix.Translation((X0+x*S,-DEEP/2-.016,y*S+.02))@Matrix.Rotation(math.pi/2,4,"X"))
        b.to_mesh(me); b.free(); me.materials.append(m); R.add(bpy.data.objects.new(f"lamps{i}",me))
    load=lambda name: [bpy.data.images.load(str(FIRE/f"{name}-{i:02d}.exr")) for i in range(25)]; R.words,R.wall=load("words"),load("wall")
    for q in R.words: q.alpha_mode="CHANNEL_PACKED"                        # light and cover are two things
    R.f_words=flames(R,"words",R.words,9.2,9.2*9/16,(-.35,-DEEP/2+.1,2.62),1.,2.2); R.f_far=flames(R,"far",R.wall,19.,19*9/16,(-1.,4.6,-.66),.95,1.6,times=3); R.f_near=flames(R,"near",R.wall,13.,13*9/16,(.3,1.7,-.45),.40,1.1,flip=True,times=3)
    R.cold=R.area("cold",(6,3),0,"#3A78FF",(-6.5,-6.,4.0),(0,0,1.2)); R.hot=R.area("hot",(6,1.6),0,"#FF7A1E",(-1.2,-4.6,5.2),(0,0,1.2)); R.cold.visible_glossy=False; R.hot.visible_glossy=False
    R.red=lamp("red",(1.,.0232,.0137),1.05,20.); R.dot=R.disc("ball",R.red)
def scr(M,x,y,far): k=MM/36*1920; return M@Vector(((x-960)/k*far,(540-y)/k*far,-far))
def act(R,f):
    b=max(0.,beat(f)); i=max(0,min(24,int(round(f)))); hit=1.25; hole=b-hit; boom=hole-.26; suck=1. if hole<.03 else .30 if boom<0 else 1.+.7*math.exp(-boom*6); tint=(1,1,1) if suck>.9 else (.62,.12,1.5)   # while it holds its breath the fire is violet
    q=.05*math.exp(-max(0,b-.25)*9)*(b>.25)+(.12*math.exp(-boom*8) if boom>0 else 0); w=f*2.3; near=smooth((b-.2)/2.2)*.35+(.55*(1-math.exp(-boom*5)) if boom>0 else 0)
    home=Vector((X[5]+(WIDE-.13)*S,-DEEP/2-.07,.27)); at=AT+(home-AT).normalized()*near+Vector((q*math.sin(w*1.7)*.4,0,q*math.sin(w))); M=Matrix.Translation(at)@(TO-AT).to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(math.radians(-3+4*q*math.sin(w+1)),4,"Z"); R.cam.location=M.translation; R.cam.rotation_euler=M.to_euler()
    lit=smooth((b-.22)/.06); flick=1+.10*math.sin(f*2.1)+.07*math.sin(f*3.7+1)
    show(R.f_words,R.words[i],lit*suck*(1+.8*math.exp(-max(0,b-.25)*9)),tint); show(R.f_far,R.wall[i],lit*suck,tint); show(R.f_near,R.wall[max(0,i-2)],lit*suck,tint)
    for j,m in enumerate(R.blue): out=.95+.10*j; m.node_tree.nodes["on"].outputs[0].default_value=(1. if b<out else 0.)*(1. if (j+i)%7 or b<.25 else .25)
    R.cold.data.energy=2600*(1-.62*lit); R.hot.data.energy=900*lit*suck*flick
    # the full stop jumps from where the cut left it into the foot of the last tower
    q=M.inverted()@home; far=-q.z; k=MM/36*1920; r1=.085
    if b<.24: u=smooth(b/.24); z=1.9+(far-1.9)*u; c=scr(M,1828+(960+q.x/far*k-1828)*u,1017.7+(540-q.y/far*k-1017.7)*u,z); r=(51.5+(r1*k/far-51.5)*u)*z/k
    else: c,r=home,r1
    R.dot.location=c; R.dot.rotation_euler=R.cam.rotation_euler; R.dot.scale=(r,r,r)
