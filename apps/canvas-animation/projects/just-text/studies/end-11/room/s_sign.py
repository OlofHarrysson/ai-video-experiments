"""YOU COULD STOP THIS / WHY DON'T YOU STOP IT? One word for every short "ah" of the voice, and dark in the silence between them: from close by they are just words on blocks of glass; with the fourth we stand far enough away to see that they make the sign for pause, and four later the one for play.
In front of it all runs the line of a player with the full stop as its head, at the place where this film is just then. It does not stop in the silence. At last the play sign draws back and shoots off.
f = frame since beat 120, 10.667 to the beat. Shapes come from sign_shapes.py."""
import bpy, json, math
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; D=json.loads((HERE/"made/sign.json").read_text()); BLUR=.5; SHARP={"ball":.5}; FIRST=round((.413+120*60/135)*24); LAST=2276/24
beat=lambda f: ((FIRST+f+.5)/24-.413)*135/60-120; frame=lambda b: round((.413+(120+b)*60/135)*24)-FIRST; CUTS=tuple(frame(b) for b in range(1,8))
WORDS=[D["pause"][w] for w in ("YOU","COULD","STOP","THIS")]+[D["play"][w] for w in ("WHY","DON'T YOU","STOP IT","IT?")]
BAR,GAP,DEEP=1.04,.50,.66; LINE,HEAD=972,22                                 # the line on the screen and the size of its head
CAMS=[dict(at=(-1.72,-1.46,.90),to=(-.66,0,1.52),mm=23,roll=-7,sun=(-4.5,1.)),
      dict(at=(.26,-1.36,.62),to=(-.74,0,.55),mm=23,roll=5,sun=(4.5,2.)),
      dict(at=(-.16,-1.42,.84),to=(.78,0,1.56),mm=23,roll=-8,sun=(-4.,1.)),
      dict(at=(1.70,-3.50,.72),to=(.07,0,1.03),mm=27,roll=0,sun=(-3.4,3.0)),
      dict(at=(-2.15,-1.60,1.05),to=(-.74,0,1.60),mm=23,roll=-6,sun=(-4.5,1.)),
      dict(at=(-2.35,-1.50,.98),to=(-.30,0,1.13),mm=21,roll=5,sun=(4.5,.5)),
      dict(at=(-.10,-1.46,.56),to=(-.80,0,.57),mm=22,roll=-5,sun=(4.,0.)),
      dict(at=(-2.05,-3.45,.72),to=(-.10,0,1.10),mm=25,roll=0,sun=(4.2,1.6))]
ROOM=[("#FF9A3C","#FF3C8C","#4A12B8"),("#FF4AA0","#B414D8","#1C08A0"),("#20E8F0","#1080F0","#1814B0"),("#FFA850","#FF4C96","#5A1AD0"),("#00F0A0","#00A0A8","#002C98"),("#20D0FF","#1464F0","#2408A0"),("#A8FF30","#18C850","#005878"),("#50FFB0","#00C0B0","#0038B0")]   # the light on the wall: its middle, on its way, far out
def smooth(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links.new
def mat(n,L,op,*a,clamp=False):
    o=n.new("ShaderNodeMath"); o.operation=op; o.use_clamp=clamp
    for i,v in enumerate(a):
        if isinstance(v,(int,float)): o.inputs[i].default_value=v
        else: L(v,o.inputs[i])
    return o.outputs[0]
def num(n,name,v): o=n.new("ShaderNodeValue"); o.name=name; o.outputs[0].default_value=v; return o.outputs[0]
def seen(n,L):
    """1 where the camera looks, straight or by a mirror or through glass; 0 for the light that falls on things."""
    lp=n.new("ShaderNodeLightPath"); return mat(n,L,"MAXIMUM",mat(n,L,"MAXIMUM",lp.outputs["Is Camera Ray"],lp.outputs["Is Glossy Ray"]),lp.outputs["Is Transmission Ray"])
def lamp(name,rgb,cam,gives):
    m,n,L=nodes(name); e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(*rgb,1); k=n.new("ShaderNodeMapRange"); k.name="power"; L(seen(n,L),k.inputs["Value"]); k.inputs["To Min"].default_value=gives; k.inputs["To Max"].default_value=cam; L(mat(n,L,"MULTIPLY",k.outputs[0],num(n,"on",1)),e.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(e.outputs[0],o.inputs[0]); return m
def milk(R,i,w,h,core,rim,ember):
    """Milk glass with the light behind it: the colour is deeper along the edge of a letter, and turns into the ember colour as the light dies."""
    m,n,L=nodes(f"word{i}"); tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/(w+.1),1/(h+.1),0); mp.inputs["Location"].default_value=(.05/(w+.1),.05/(h+.1),0); L(tc.outputs["Object"],mp.inputs[0]); im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(HERE/f"made/deep_sign{i}.png")); im.image.colorspace_settings.name="Non-Color"; im.extension="EXTEND"; L(mp.outputs[0],im.inputs[0])
    on=num(n,"on",1); d=mat(n,L,"SMOOTH_MIN",mat(n,L,"MULTIPLY",im.outputs[0],.25/.05),1.,.4); d=mat(n,L,"MULTIPLY",d,mat(n,L,"POWER",mat(n,L,"MINIMUM",on,1.),.8)); c=n.new("ShaderNodeMix"); c.data_type="RGBA"; L(d,c.inputs[0]); c.inputs[6].default_value=(*R.lin(rim),1); c.inputs[7].default_value=(*R.lin(core),1); z=n.new("ShaderNodeMix"); z.data_type="RGBA"; L(mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",on,.30),.65,clamp=True),z.inputs[0]); z.inputs[6].default_value=(*R.lin(ember),1); L(c.outputs[2],z.inputs[7]); c=z
    k=n.new("ShaderNodeMapRange"); L(seen(n,L),k.inputs["Value"]); k.inputs["To Min"].default_value=3.; k.inputs["To Max"].default_value=1.3
    e=n.new("ShaderNodeEmission"); L(c.outputs[2],e.inputs[0]); L(mat(n,L,"MULTIPLY",mat(n,L,"MULTIPLY",k.outputs[0],mat(n,L,"MULTIPLY_ADD",d,.30,.70)),on),e.inputs[1]); g=n.new("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value=(*[v*.10 for v in R.lin(core)],1); g.inputs["Roughness"].default_value=.12; a=n.new("ShaderNodeAddShader"); L(e.outputs[0],a.inputs[0]); L(g.outputs[0],a.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(a.outputs[0],o.inputs[0]); return m
def glass(R,name,tint):
    """Tinted glass one can look into, ribbed on its flanks."""
    m,n,L=nodes(name); g=n.new("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value=(*R.lin(tint),1); g.inputs["Transmission Weight"].default_value=1.; g.inputs["Roughness"].default_value=.03; g.inputs["IOR"].default_value=1.42; g.inputs["Coat Weight"].default_value=.5
    tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); no=n.new("ShaderNodeTexNoise"); no.noise_dimensions="1D"; no.inputs["Scale"].default_value=9.; no.inputs["Detail"].default_value=2.; L(sp.outputs[2],no.inputs["W"]); bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.5; bu.inputs["Distance"].default_value=.04; L(no.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],g.inputs["Normal"]); o=n.new("ShaderNodeOutputMaterial"); L(g.outputs[0],o.inputs[0]); return m
def water(R):
    """A floor that mirrors in its own colour and keeps the deep colour of the room where the light gives out."""
    m,n,L=nodes("floor"); tc=n.new("ShaderNodeTexCoord"); no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1.3; no.inputs["Detail"].default_value=6; L(tc.outputs["Object"],no.inputs["Vector"]); bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.06; bu.inputs["Distance"].default_value=.02; L(no.outputs[0],bu.inputs["Height"])
    fr=n.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value=2.1; tint=n.new("ShaderNodeRGB"); tint.name="tint"; mx=n.new("ShaderNodeVectorMath"); mx.operation="SCALE"; L(tint.outputs[0],mx.inputs[0]); L(fr.outputs[0],mx.inputs["Scale"]); g=n.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.10; L(mx.outputs[0],g.inputs["Color"]); L(bu.outputs[0],g.inputs["Normal"])
    e=n.new("ShaderNodeEmission"); e.name="deep"; L(mat(n,L,"MULTIPLY",seen(n,L),num(n,"on",1)),e.inputs[1]); a=n.new("ShaderNodeAddShader"); L(g.outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(a.outputs[0],o.inputs[0]); return m
def rounded(p,r,k=7):
    """The outline with its corners turned at the radius r."""
    out=[]
    for i,b in enumerate(p):
        b=Vector(b); u=(Vector(p[i-1])-b).normalized(); v=(Vector(p[(i+1)%len(p)])-b).normalized(); half=u.angle(v)/2; t=r/math.tan(half); c=b+(u+v).normalized()*(r/math.sin(half)); a0=b+u*t-c; a1=b+v*t-c; w=a0.angle(a1)
        out+=[tuple(c+(a0*math.sin(w*(1-j/k))+a1*math.sin(w*j/k))/math.sin(w)) for j in range(k+1)]
    return out
def prism(R,name,outline,deep,mat_,round_=.026):
    """A block with this outline (x, z), its front at y = -deep / 2 of its own middle."""
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=deep/2-round_; c.bevel_depth=round_; c.bevel_resolution=4; c.offset=-round_; pts=rounded(outline,round_*1.6); sp=c.splines.new("POLY"); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
    for q,(x,z) in zip(sp.points,pts): q.co=(x,z,0,1)
    c.materials.append(mat_); o=R.add(bpy.data.objects.new(name,c)); o.rotation_euler=(math.pi/2,0,0); return o
def build(R):
    lin=R.lin; sc=R.scene; sc.cycles.max_bounces=9; sc.cycles.glossy_bounces=6; sc.cycles.transmission_bounces=9; sc.cycles.caustics_refractive=False; sc.cycles.caustics_reflective=False; R.camera((0,-5,1),(0,0,1),mm=30)
    for c in CAMS:
        v=Vector(c["to"])-Vector(c["at"]); c["M"]=Matrix.Translation(Vector(c["at"]))@v.to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(math.radians(c["roll"]),4,"Z"); c["k"]=c["mm"]/36*1920; c["yaw"]=math.atan2(-v.x,v.y)
    R.sets=[[],[]]; R.lamps=[]; R.blocks=[]; R.words=[]; R.sign=R.add(bpy.data.objects.new("sign",None)); mats=[glass(R,"violet glass","#8E62D8"),glass(R,"green glass","#2F9C7C")]
    def keep(o,i,up=None):
        R.sets[i].append(o); o.parent=up; return o
    for i in range(4):                                                    # pause: two bars of two blocks
        up=i%2==0; x0=-(GAP/2+BAR) if i<2 else GAP/2; z0=1.015 if up else .012; h=1.18 if up else .99; m=milk(R,i,1.,1.14 if up else .96,"#FFF1DC","#FF9460","#8A22FF"); R.lamps.append(m); b=R.add(bpy.data.objects.new(f"node{i}",None)); b["home"]=(x0,0,z0); R.blocks.append(b)
        keep(prism(R,f"block{i}",[(0,0),(BAR,0),(BAR,h),(0,h)],DEEP,mats[0]),0,b).location=(0,DEEP/2,0); o=keep(R.outline(f"letters{i}",[r for l in WORDS[i] for r in l],m,depth=.06,bevel=.011),0,b); o.location=(.02,-.012,.02)
    X0=-1.42; keep(prism(R,"play",[(-.05,-.06),(2.83,1.15),(-.05,2.36)],DEEP,mats[1]),1,R.sign).location=(X0,DEEP/2,.075)
    for i in range(4,8):
        m=milk(R,i,2.64,2.3,"#FFF65A","#5CFF1E","#00C890"); R.lamps.append(m); o=keep(R.outline(f"letters{i}",[r for l in WORDS[i] for r in l],m,depth=.06,bevel=.011),1,R.sign); o.location=(X0,-.012,.075); R.words.append(o)
    # the hall: a floor like dark water, and behind everything a wall of light that turns with us
    R.water=water(R); R.plane("floor",(160,160),R.water,(0,0,0))
    m,n,L=nodes("sky"); tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); q=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",sp.outputs[0],num(n,"x",0)),7.); r=mat(n,L,"DIVIDE",mat(n,L,"SUBTRACT",sp.outputs[1],num(n,"z",0)),4.6); d=mat(n,L,"SQRT",mat(n,L,"ADD",mat(n,L,"MULTIPLY",q,q),mat(n,L,"MULTIPLY",r,r)))
    cr=n.new("ShaderNodeValToRGB"); cr.name="colours"; e=cr.color_ramp; e.interpolation="B_SPLINE"; e.elements.new(.5)
    for el,p in zip(e.elements,(.0,.5,1.)): el.position=p
    L(mat(n,L,"DIVIDE",d,1.9),cr.inputs[0]); em=n.new("ShaderNodeEmission"); L(cr.outputs[0],em.inputs[0]); L(num(n,"on",1),em.inputs[1]); o=n.new("ShaderNodeOutputMaterial"); L(em.outputs[0],o.inputs[0]); R.sky=m; R.wall=R.plane("floor_sky",(120,60),m,(0,10,0),(math.pi/2,0,0))
    R.key=[R.area(f"key{i}",(.35,3.4),0,"#ffffff",(x,-1.9,1.9),(x*.1,.3,1.)) for i,x in enumerate((-3.6,3.6))]
    for l in R.key: R.only(l,lit=[o for s in R.sets for o in s if o.name.startswith(("block","play"))])
    # the line of the player and its head
    white=lin("#ffffff"); R.done=lamp("done",white,1.5,1.); R.rest=lamp("rest",lin("#C9B8FF"),.16,.0); R.red=lamp("red",(1.,.0232,.0137),1.05,3.)
    def rod(name,m): o=R.lathe(name,[(0,0),(0,1),(1,1),(1,0)],m,seg=20); o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_shadow=False; return o
    R.bars=[rod("done",R.done),rod("rest",R.rest)]; R.dot=R.disc("ball",R.red); R.dot.visible_glossy=False; R.dot.visible_shadow=False
def scr(c,x,y,far): k=c["k"]; return c["M"]@Vector(((x-960)/k*far,(540-y)/k*far,-far))
def head(b): return 1920*((FIRST/24+b*60/135)/LAST)
def act(R,f):
    b=max(0.,beat(f)); k=int(min(7,math.floor(b+.005))); e=b-k; c=CAMS[k]; cam=R.cam; cam.data.lens=c["mm"]; all_=k%4==3
    jolt=math.exp(-e*8); side=(-1,1,-1,1,-1,1,1,-1)[k]; M=c["M"]@Matrix.Translation(Vector((side*.16*jolt,-.05*jolt,(.20 if all_ else .10)*jolt-.02*e))); cam.location=M.translation; cam.rotation_euler=M.to_euler()
    for i,s in enumerate(R.sets):
        for o in s: o.hide_render=i!=k//4
    fire=7.66; env=(1+.25*math.exp(-e*12)) if e<.50 else math.exp(-(e-.50)*10.)
    if b>=fire: env=max(env,.9*smooth((b-fire)/.06))
    punch=-.34*math.exp(-max(0,e-.02)*9)*math.cos(e*9)                     # a block jumps out towards us and back into its place
    for i,o in enumerate(R.blocks): x,y,z=o["home"]; o.location=(x,y+(punch*(1. if i==k else .0)),z)
    for i,o in enumerate(R.words): o.location.y=-.012+(punch*.5 if i+4==k else 0)
    for i,m in enumerate(R.lamps): m.node_tree.nodes["on"].outputs[0].default_value=env if (i==k or (all_ and i//4==k//4)) else .0
    A,Q,B=(R.lin(h) for h in ROOM[k]); die=min(1,max(0,(1-env)*1.15)); A,Q=(tuple(p+(3*q-p)*die for p,q in zip(v,B)) for v in (A,Q)); n=R.sky.node_tree.nodes; n["on"].outputs[0].default_value=(1. if all_ else .9)*env+.010; n["x"].outputs[0].default_value,n["z"].outputs[0].default_value=c["sun"]
    for el,col in zip(n["colours"].color_ramp.elements,(A,tuple(v*.5 for v in Q),tuple(v*.16 for v in B))): el.color=(*col,1)
    n=R.water.node_tree.nodes; n["tint"].outputs[0].default_value=((1.,.50,1.,1) if k<4 else (.60,1.,1.,1)); n["deep"].inputs[0].default_value=(*B,1); n["on"].outputs[0].default_value=.16*env
    R.wall.rotation_euler=(math.pi/2,0,c["yaw"]); R.wall.location=(-10*math.sin(c["yaw"]),10*math.cos(c["yaw"]),0)
    for o,g in zip(R.key,(A,Q)): o.data.color=g; o.data.energy=90*env
    # the play sign draws back and shoots off to the right
    x=-.42*smooth((b-7.42)/.22) if b<fire else -.42+6.8*((b-fire)/.34)**1.9; R.sign.location=(x if k==7 else 0,0,0)
    c={**c,"M":M}; far=.62; h=head(b)
    if k==7 and b>=fire: p=c["M"].inverted()@Vector((1.38+x,0,1.2)); tip=960-p.x/p.z*c["k"]; h=min(1886,max(h,tip-60)) if p.z<0 else 1886
    a,z,p=scr(c,-120,LINE,far),scr(c,2040,LINE,far),scr(c,h,LINE,far); near=far-.03; w=3.3*far/c["k"]; r=HEAD
    for o,(s,t) in zip(R.bars,((a,p),(p,z))): v=t-s; o.location=s; o.rotation_euler=v.to_track_quat("X","Z").to_euler(); o.scale=(v.length,w,w)
    p=scr(c,h,LINE,near)
    if b<.42:                                                              # the red moon of the last picture falls down to the line
        u=(b/.42)**1.25; x0,y0,r0=951.5,359.,382.; r=r0*(HEAD/r0)**u; p=scr(c,x0+(h-x0)*u,y0+(LINE-y0)*u**1.6,near)
    R.dot.location=p; R.dot.rotation_euler=cam.rotation_euler; s=r*near/c["k"]; R.dot.scale=(s,s,s); R.red.node_tree.nodes["power"].inputs["To Min"].default_value=3. if b>.42 else .8
