"""VOID: four drums build the word, then its O swallows the rest until only the red full stop is left."""
import json, math, bpy
from pathlib import Path
HERE=Path(__file__).parent
IN=[0,10.67,16]; BALL=5.33
def build(R):
    px=lambda x,y:((x-1120)/200,(715-y)/200)
    black=R.principled("black","#020203",rough=.18,spec=.6,coat=.5); R.l=[]
    for i,p in enumerate(json.load(open(HERE/"void.json"))):
        x,y,w,h=p["box"]
        if h>900 or w>2400: continue                                       # the O becomes a ball of black glass
        cx,cy=(x+w/2-1120)/200,(715-y-h/2)/200; ob=R.outline(f"v{i}",p["rings"],black,lambda a,b:((a-1120)/200-cx,(715-b)/200-cy),depth=.9,bevel=.05); R.l.append((ob,cx,cy))
    R.o=R.ball("o",2.45,(0,0,0),R.principled("glass","#000000",rough=.05,spec=.8,coat=1.)); R.o.scale=(1,.55,1)
    m=bpy.data.materials.new("field"); m.use_nodes=True; t=m.node_tree; n=t.nodes; n.clear(); L=t.links.new          # one immense field of light behind everything
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.name="size"; mp.inputs["Scale"].default_value=(1/12.5,1/7.4,1); L(tc.outputs["Object"],mp.inputs[0]); ln=n.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; L(mp.outputs[0],ln.inputs[0])
    cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp; e.interpolation="B_SPLINE"; st=[(0,"#FF10C8"),(.3,"#FF14D2"),(.5,"#C414FF"),(.7,"#3A0CE8"),(.86,"#1206A0"),(1,"#05003A")]
    while len(e.elements)<len(st): e.elements.new(.5)
    for el,(p,c) in zip(e.elements,st): el.position=p; el.color=(*R.lin(c),1)
    L(ln.outputs["Value"],cr.inputs[0]); em=n.new("ShaderNodeEmission"); em.name="lamp"; em.inputs[1].default_value=1.1; L(cr.outputs[0],em.inputs[0]); o=n.new("ShaderNodeOutputMaterial"); L(em.outputs[0],o.inputs[0]); R.f=m
    R.plane("field",(60,40),m,(0,3.2,0),(math.pi/2,0,0))
    R.area("top",(14,.5),120,"#FF6AE0",(0,-3,8.5),(0,0,0),spread=100); R.area("low",(14,.5),80,"#5A4BFF",(0,-3,-8.5),(0,0,0),spread=100)
    R.red=R.lamp_material("red","#FF1A10",1.9,8,side=1); R.dot=R.ball("dot",.2,(0,-1.62,0),R.red); R.camera((.35,-16.5,0),(.35,0,0),mm=42)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def land(u): return 1+1.6*math.exp(-max(u,0)/1.1)*math.cos(max(u,0)*.9)                 # comes in large from the front and settles
def act(R,f):
    t=f/24; pull=ease((f-22.5)/11)**1.7; beat=min((f-h) for h in (0,5.33,10.67,16,21.33) if f>=h-.6) if f<32 else 99; kick=math.exp(-max(beat,0)/2.2)
    for (ob,x,y),a in zip(R.l,IN):
        ob.hide_render=f<a-.5; k=land(f-a) if f>=a-.5 else 1
        ob.location=(x*(1-pull),2.2*pull-(k-1)*1.5,y); ob.scale=(k*(1-.97*pull),k*(1-.8*pull),1)
    b=land(f-BALL) if f>=BALL-.5 else 0; grow=(1+.06*kick*(f>6))*b+2.6*pull; R.o.hide_render=f<BALL-.5; R.o.scale=(grow,.55*grow,grow)
    R.dot.location=(0,-1.55*max(grow,.1)-.1 if f>=BALL-.5 else -1.6,0); R.dot.scale=(1+.25*kick*(f<22),)*3; R.dot.hide_render=f<BALL-.5
    R.f.node_tree.nodes["lamp"].inputs[1].default_value=(1.0+.55*kick); g=1-.1*kick; R.f.node_tree.nodes["size"].inputs["Scale"].default_value=(g/12.5,g/7.4,1)
    R.aim((.6-.6*pull,-17.9+1.1*t,0),(.6-.6*pull,0,0),roll=math.radians(-2+3.2*t))
