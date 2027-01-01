"""THAT WAS GOODBYE. A night train whose windows are the words goes by, stands for a breath and leaves; its tail lamp is the full stop."""
import math, bpy
from mathutils import Vector
from pathlib import Path
FONT=str(Path(__file__).resolve().parents[3]/"fonts/BebasNeue-Regular.ttf"); BLUR=.5
TALL,CAP,LOW=3.25,2.06,.5                                              # the wagon, its letters, where they stand
def body(R, name, x0, x1, mat, round_tail):
    """A wagon from x0 (front) to x1 (tail): straight side, soft roof, tail corners round in plan"""
    side=[(0,.06),(0,2.78)]+[(.5*(1-math.cos(a)),2.78+.4*math.sin(a)) for a in [math.pi/2*i/10 for i in range(1,11)]]+[(1.5,TALL)]
    side+= [(3.-y,z) for y,z in reversed(side[:-1])]; n=len(side); st=[x0]+([x1-.55+.55*math.sin(math.pi/2*i/10) for i in range(11)] if round_tail else [x1]); v=[];f=[]
    for x in st:
        k=max(0,(x-(x1-.55))/.55) if round_tail else 0; inset=.55*(1-math.sqrt(max(0,1-k*k))); w=(3.-2*inset)/3.
        v+=[(x,1.5+(y-1.5)*w,z-(inset*.5 if z>2.85 else 0)) for y,z in side]
    for i in range(len(st)-1):
        for k in range(n-1): f.append((i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k))
    f+=[tuple(range(n))[::-1],tuple(range((len(st)-1)*n,len(st)*n))]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return R.add(bpy.data.objects.new(name,me))
def block(R, name, at, size, mat):
    a,b,c=size; me=bpy.data.meshes.new(name); me.from_pydata([(x*a/2,y*b/2,z*c/2) for x in (-1,1) for y in (-1,1) for z in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mat); o=R.add(bpy.data.objects.new(name,me)); o.location=at; return o
def node(t,kind,**kw):
    o=t.nodes.new("ShaderNode"+kind)
    for k,v in kw.items(): setattr(o,k,v)
    return o
def window(R, name, edge, core, seen, gives):
    """Frosted glass with lamps behind it: darker and redder towards its frame"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; L=t.links.new; t.nodes.clear(); out=node(t,"OutputMaterial"); em=node(t,"Emission"); L(em.outputs[0],out.inputs[0])
    ao=node(t,"AmbientOcclusion",samples=8); ao.inputs["Distance"].default_value=.1; p=node(t,"Math",operation="POWER"); L(ao.outputs["AO"],p.inputs[0]); p.inputs[1].default_value=1.5
    no=node(t,"TexNoise"); no.inputs["Scale"].default_value=1.7; no.inputs["Detail"].default_value=1; ob=node(t,"TexCoord"); L(ob.outputs["Object"],no.inputs["Vector"]); q=node(t,"Math",operation="MULTIPLY"); L(p.outputs[0],q.inputs[0]); mr=node(t,"MapRange"); mr.inputs["From Min"].default_value=.3; mr.inputs["From Max"].default_value=.7; mr.inputs["To Min"].default_value=.62; mr.inputs["To Max"].default_value=1.1; L(no.outputs[0],mr.inputs["Value"]); L(mr.outputs[0],q.inputs[1])
    mx=node(t,"Mix",data_type="RGBA"); mx.inputs[6].default_value=(*R.lin(edge),1); mx.inputs[7].default_value=(*R.lin(core),1); L(q.outputs[0],mx.inputs[0]); L(mx.outputs[2],em.inputs[0])
    lp=node(t,"LightPath"); c=node(t,"Math",operation="MAXIMUM"); L(lp.outputs["Is Camera Ray"],c.inputs[0]); L(lp.outputs["Is Glossy Ray"],c.inputs[1]); k=node(t,"MapRange"); k.inputs["To Min"].default_value=gives; k.inputs["To Max"].default_value=seen; L(c.outputs[0],k.inputs["Value"])
    a=node(t,"Math",operation="MULTIPLY_ADD"); L(q.outputs[0],a.inputs[0]); a.inputs[1].default_value=.85; a.inputs[2].default_value=.15; b=node(t,"Math",operation="MULTIPLY"); L(a.outputs[0],b.inputs[0]); L(k.outputs[0],b.inputs[1]); L(b.outputs[0],em.inputs[1]); return m
def slabs(R):
    """Wet stone slabs: dark joints, puddles that mirror sharply, stone in between that only smears"""
    m=bpy.data.materials.new("slabs"); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes["Principled BSDF"]; g=node(t,"NewGeometry"); br=node(t,"TexBrick"); br.inputs["Scale"].default_value=1.; br.inputs["Brick Width"].default_value=1.15; br.inputs["Row Height"].default_value=.62; br.inputs["Mortar Size"].default_value=.008; br.inputs["Color1"].default_value=(1,1,1,1); br.inputs["Color2"].default_value=(.72,.72,.72,1); br.inputs["Mortar"].default_value=(0,0,0,1); L(g.outputs["Position"],br.inputs["Vector"])
    no=node(t,"TexNoise"); no.inputs["Scale"].default_value=.55; no.inputs["Detail"].default_value=5; L(g.outputs["Position"],no.inputs["Vector"]); fi=node(t,"TexNoise"); fi.inputs["Scale"].default_value=34; fi.inputs["Detail"].default_value=5; L(g.outputs["Position"],fi.inputs["Vector"])
    mr=node(t,"MapRange",interpolation_type="SMOOTHSTEP"); mr.inputs["From Min"].default_value=.42; mr.inputs["From Max"].default_value=.62; mr.inputs["To Min"].default_value=.05; mr.inputs["To Max"].default_value=.3; L(no.outputs[0],mr.inputs["Value"]); L(mr.outputs[0],p.inputs["Roughness"])
    mx=node(t,"Mix",data_type="RGBA",blend_type="MULTIPLY"); mx.inputs[0].default_value=1; mx.inputs[6].default_value=(*R.lin("#3A3634"),1); L(br.outputs["Color"],mx.inputs[7]); L(mx.outputs[2],p.inputs["Base Color"])
    h=node(t,"Math",operation="MULTIPLY_ADD"); L(fi.outputs[0],h.inputs[0]); L(mr.outputs[0],h.inputs[1]); L(br.outputs["Fac"],h.inputs[2]); inv=node(t,"Math",operation="MULTIPLY"); L(h.outputs[0],inv.inputs[0]); inv.inputs[1].default_value=-1
    bu=node(t,"Bump"); bu.inputs["Strength"].default_value=.55; bu.inputs["Distance"].default_value=.012; L(inv.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],p.inputs["Normal"]); p.inputs["Specular IOR Level"].default_value=.6; return m
def build(R):
    R.scene.cycles.max_bounces=5; f=bpy.data.fonts.load(FONT); R.parts=[]
    paint=R.principled("paint","#08080A",rough=.16,coat=.8,spec=.6,bump=.05,scale=.7); brass=R.principled("brass","#C98A3A",rough=.2,metal=1.); gold=R.principled("gold","#8A4E14",rough=.3,metal=.9); dark=R.principled("dark","#020202",rough=.5)
    lamp=window(R,"win","#FF6A04","#FFC862",1.9,7)
    R.parts+=[body(R,"wagon",-19.2,0,paint,True),body(R,"ahead",-42,-19.9,paint,False),block(R,"bellows",(-19.5,1.5,1.4),(.9,2.3,2.3),dark)]
    for z,h in ((LOW-.15,.026),(LOW+CAP+.13,.026),(2.78,.014),(.17,.05)): R.parts+=[block(R,f"trim{z}",(-9.9,-.008,z),(18.5,.03,h),brass),block(R,f"trimb{z}",(-31,-.008,z),(22,.03,h),brass)]
    for i in range(46): R.parts.append(R.ball(f"rivet{i}",.014,(-.9-i*.4,-.004,LOW-.3),brass))
    def text(body_,right,name):
        made=[]
        for kind,mat,y in (("rim",gold,-.022),("lit",lamp,-.012)):
            c=bpy.data.curves.new(name+kind,"FONT"); c.body=body_; c.font=f; c.size=1; c.space_character=1.1; c.align_x="RIGHT"; c.materials.append(mat)
            if kind=="rim": c.fill_mode="NONE"; c.extrude=.003; c.bevel_depth=.0042; c.bevel_resolution=3
            o=R.add(bpy.data.objects.new(name+kind,c)); k=CAP/.7; o.scale=(k*1.12,k,k); o.rotation_euler=(math.pi/2,0,0); o.location=(right,y,LOW); bpy.context.view_layer.update(); made.append(o)
        R.parts.extend(made); return right-made[1].dimensions.x
    x=text("GOODBYE",-.95,"bye"); x=text("WAS",x-.95,"was"); x=text("THAT",x-.95,"that"); print("text ends at",x)
    win=window(R,"win2","#FF6A04","#FFB850",1.1,4)
    for i in range(13):                                                # the wagon ahead has plain windows
        x0=-21.2-i*1.62; rr=.16; w,h=1.05,1.02; ring=[(sx*(w/2-rr)+rr*math.cos(a),sy*(h/2-rr)+rr*math.sin(a)) for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [math.radians(a0+q*15) for q in range(7)]]
        o=R.outline(f"w{i}",[ring],win,lambda a,b:(a,b),depth=.02,bevel=.002); o.location=(x0,-.012,1.72); R.parts.append(o)
    R.red=R.lamp_material("red","#FF1A10",1.7,30,side=1); R.dot=R.ball("dot",.135,(-.3,-.1,.8),R.red); R.parts+=[R.dot,block(R,"holder",(-.3,.02,.8),(.2,.16,.2),paint)]
    for o in R.parts: o["x"]=o.location.x
    R.plane("floorstone",(260,40),slabs(R),(-60,-20.32,0))
    for x in range(-60,13,6): R.area(f"strip{x}",(4.6,.12),16,"#FFB066",(x,-1.9,5.4),(x,.3,2.9))          # lamps under the platform roof: they draw the edge of the wagon
    R.moon=R.area("moon",(60,1.2),260,"#5A7BFF",(-22,9,7.5),(-14,1.,3.))
    R.plane("floorline",(260,.11),R.principled("white","#8A8478",rough=.35),(-60,-.95,.002)); R.plane("floorbed",(260,8),dark,(-60,3.4,-.9))
    R.only(R.moon,[o for o in R.parts if o.name in ("wagon","ahead")])
    R.camera((1.75,-3.5,1.1),(0,0,1.5),mm=28.8)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def train(f):
    """Comes past, brakes until the words stand there, creeps, leaves."""
    x=14.6*max(0,1-f/12.5)**2.1-.022*min(f,22); return x-.62*max(0,f-21.5)**2.05
def act(R,f):
    X=train(f)
    for o in R.parts: o.location.x=o["x"]+X
    v=abs(train(f+.5)-train(f-.5)); go=ease((f-21.5)/10); a=math.radians(32-15*go); up=math.tan(math.radians(5.6-1.2*go)); w=.006*min(v,2.5)*math.sin(f*2.4)
    at=(1.75,-3.5,1.1+w); R.aim(at,(at[0]-math.cos(a),at[1]+math.sin(a),at[2]+up+w),roll=math.radians(.35*min(v,2.)*math.sin(f*1.7)))
