"""HALT: we race along an empty road in the evening sun. A red ball rolls into our lane, we brake so hard that the picture tips forward, and the ball rolls on past the word and lies still behind it as its full stop, for one beat; then it simply rolls on. Its long shadow is the line under the word."""
import math, bpy
from mathutils import Vector
FONT="/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"; BLUR=.5
SUN=Vector((.965,.262,.128)).normalized()                             # towards the sun: low, on the right, a little in front of us
WIDE,LONG,LEFT,R0=3.,9.,-.14,.15                                    # the word on the road, its middle, the ball
GO,STOP=13.5,24.5; V=2.05; END=-2.55                                  # brake, standstill, speed per picture, where we stand
def node(t,kind,**kw):
    o=t.nodes.new("ShaderNode"+kind)
    for k,v in kw.items(): setattr(o,k,v)
    return o
def stones(R, name, dark, light, rough, bump, tint=.5):
    """Rolled asphalt: small round stones side by side, each with its own shade"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes["Principled BSDF"]; co=node(t,"NewGeometry")
    vo=node(t,"TexVoronoi"); vo.inputs["Scale"].default_value=95; L(co.outputs["Position"],vo.inputs["Vector"])
    no=node(t,"TexNoise"); no.inputs["Scale"].default_value=260; no.inputs["Detail"].default_value=4; L(co.outputs["Position"],no.inputs["Vector"])
    wi=node(t,"TexNoise"); wi.inputs["Scale"].default_value=.9; wi.inputs["Detail"].default_value=3; L(co.outputs["Position"],wi.inputs["Vector"])
    sep=node(t,"SeparateColor"); L(vo.outputs["Color"],sep.inputs[0])
    a=node(t,"Math",operation="MULTIPLY_ADD"); L(sep.outputs[0],a.inputs[0]); a.inputs[1].default_value=tint; a.inputs[2].default_value=-.5*tint+.1
    b=node(t,"Math",operation="ADD"); b.use_clamp=True; L(a.outputs[0],b.inputs[0]); L(wi.outputs[0],b.inputs[1])
    mx=node(t,"Mix",data_type="RGBA"); mx.inputs[6].default_value=(*R.lin(dark),1); mx.inputs[7].default_value=(*R.lin(light),1); L(b.outputs[0],mx.inputs[0]); L(mx.outputs[2],p.inputs["Base Color"])
    h=node(t,"Math",operation="MULTIPLY_ADD"); L(vo.outputs["Distance"],h.inputs[0]); h.inputs[1].default_value=-1; h.inputs[2].default_value=1
    h2=node(t,"Math",operation="MULTIPLY_ADD"); L(no.outputs[0],h2.inputs[0]); h2.inputs[1].default_value=.35; L(h.outputs[0],h2.inputs[2])
    bu=node(t,"Bump"); bu.inputs["Strength"].default_value=bump; bu.inputs["Distance"].default_value=.0042; L(h2.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],p.inputs["Normal"]); p.inputs["Roughness"].default_value=rough; p.inputs["Specular IOR Level"].default_value=.45; return m
def sky(R):
    """Apricot over the road, brighter towards the sun; above, where the camera never looks, deep blue that fills the shadows"""
    w=R.scene.world; t=w.node_tree; L=t.links.new; bg=t.nodes["Background"]; tc=node(t,"TexCoord"); sp=node(t,"SeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0])
    cr=node(t,"ValToRGB"); e=cr.color_ramp; e.interpolation="B_SPLINE"; st=[(0,"#FF9A3C"),(.05,"#FF9440"),(.13,"#F97F55"),(.22,"#E0709A"),(.32,"#7A64F0"),(.42,"#3050FF"),(1,"#2244FF")]
    while len(e.elements)<len(st): e.elements.new(.5)
    for el,(p,c) in zip(e.elements,st): el.position=p; el.color=(*R.lin(c),1)
    L(sp.outputs[2],cr.inputs[0]); d=node(t,"VectorMath",operation="DOT_PRODUCT"); L(tc.outputs["Generated"],d.inputs[0]); d.inputs[1].default_value=SUN
    mr=node(t,"MapRange",interpolation_type="SMOOTHERSTEP"); mr.inputs["From Min"].default_value=-.15; mr.inputs["From Max"].default_value=1.05; L(d.outputs["Value"],mr.inputs["Value"])
    mx=node(t,"Mix",data_type="RGBA"); mx.inputs[7].default_value=(1.25,.78,.17,1); L(mr.outputs[0],mx.inputs[0]); L(cr.outputs[0],mx.inputs[6]); L(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.
def build(R):
    R.scene.cycles.sample_clamp_indirect=3; sky(R)
    s=bpy.data.lights.new("sun","SUN"); s.energy=31; s.angle=math.radians(.9); s.color=R.lin("#FFD2A0"); ob=R.add(bpy.data.objects.new("sun",s)); ob.rotation_euler=(-SUN).to_track_quat("-Z","Y").to_euler()
    R.plane("floor",(600,1200),stones(R,"asphalt","#14132A","#393556",.7,1.0),(0,200,0))
    paint=stones(R,"paint","#CFC8CC","#FFFFFF",.55,.8,.9)
    f=bpy.data.fonts.load(FONT); c=bpy.data.curves.new("word","FONT"); c.body="HALT"; c.font=f; c.size=3; c.align_x="CENTER"; c.offset=.058; c.space_character=1.08; c.materials.append(paint)
    ob=R.add(bpy.data.objects.new("wallword",c)); bpy.context.view_layer.update(); lo,hi=Vector(ob.bound_box[0]),Vector(ob.bound_box[6]); sx,sy=WIDE/(hi.x-lo.x),LONG/(hi.y-lo.y); ob.scale=(sx,sy,1); ob.location=(LEFT-sx*(lo.x+hi.x)/2,-sy*lo.y,.003)
    for k in range(-14,-2): R.plane(f"floordash{k}",(.17,2.6),paint,(0,k*5.5,.005))
    m=R.principled("red","#FF2A1F",rough=.25,coat=.3); p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value=(*R.lin("#FF1A10"),1); p.inputs["Emission Strength"].default_value=.5
    R.dot=R.ball("dot",R0,(0,-1,R0),m); R.camera((0,-60,.5),(0,0,.4),mm=26)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def drive(f):
    """Where the camera is on the road: constant speed, then an even braking"""
    if f>=STOP: return END
    d=STOP-GO; back=V*d/2
    return END-back*((STOP-f)/d)**2 if f>GO else END-back-V*(GO-f)
def act(R,f):
    y=drive(f); tip=ease((f-GO)/(STOP-GO)); after=max(f-STOP,0); swing=math.exp(-after/3.2)*math.cos(after*.62)*(f>STOP)+(tip if f<=STOP else 0)
    settle=1-math.exp(-after/3.2) if f>STOP else 0
    z=.46+.74*tip+.16*swing; pitch=math.radians(4.3+5.7*tip+3.6*swing); shake=(f<GO)*.35
    R.aim((0,y,z),(0,y+math.cos(pitch),z-math.sin(pitch)),roll=math.radians(shake*math.sin(f*1.3)))
    u=min(max((f-5.5)/25,0),1); k=1-(1-u)**2; x0=-17; x1=LEFT+1.33; x=x0+(x1-x0)*k+.045*max(f-37.3,0)**2; R.dot.location=(x,-.06-.9*(1-k),R0); R.dot.hide_render=f<5.5
