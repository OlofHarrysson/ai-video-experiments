"""I CAN'T STOP: light shoots along one endless tube, writes the sentence and pushes its own full stop out of the picture."""
import json, math, bpy
from pathlib import Path
HERE=Path(__file__).parent; FL=json.load(open(HERE/"stop-flow.json")); LONG=FL["longest"]/200
STOPS=[(0,"#00F0FF"),(.14,"#00F0FF"),(.3,"#3C96FF"),(.42,"#B43CFF"),(.55,"#FF0AC0"),(.7,"#FF0AA0"),(1,"#FF0AA0")]
def build(R):
    px=lambda x,y:((x-1280)/200,(1019-y)/200); R.ms=[]
    def lamp(name):
        m=R.lamp_material(name,"#FF0AA6",1.05,6,side=.55); R.ramp(m,STOPS,0,-6.4,6.4,front=False); R.ms.append(m); return m
    m=lamp("tube"); R.flow(m,HERE/"stop-flow.png",LONG,(200,1280,-200,1019),1)
    for i,p in enumerate(q for q in json.load(open(HERE/"stop.json")) if q["box"][2]>200): R.outline(f"t{i}",p["rings"],m,px,depth=.34,bevel=.05)
    for name,box,at0,when in (("in",(-9000,6,945.5,1007.7),-6.4,0.),("outl",(2552,12000,925,1018),6.36,LONG-.05)):     # the line comes from far away and goes on
        m=lamp(name); t=m.node_tree; n=t.nodes; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0]); a=n.new("ShaderNodeMath"); a.operation="ADD"; a.inputs[1].default_value=when-at0; t.links.new(sp.outputs[0],a.inputs[0]); R.front(m,a.outputs[0])
        if name=="outl":                                                # this piece is only there as far as the light has come, so that its end can push the ball
            L=t.links.new; end=next(q for q in n if q.type=="OUTPUT_MATERIAL"); lit=end.inputs[0].links[0].from_socket; g=n.new("ShaderNodeMath"); g.operation="GREATER_THAN"; L(n["front"].outputs[0],g.inputs[0]); L(a.outputs[0],g.inputs[1])
            mx=n.new("ShaderNodeMixShader"); L(g.outputs[0],mx.inputs[0]); L(n.new("ShaderNodeBsdfTransparent").outputs[0],mx.inputs[1]); L(lit,mx.inputs[2]); L(mx.outputs[0],end.inputs[0])
        x0,x1,y0,y1=box; R.outline(name,[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],m,px,depth=.34,bevel=.001)
    floor=R.principled("floor","#020203",rough=.1,spec=.7,bump=.35,scale=.9,rough_noise=.05); R.plane("floor",(160,120),floor,(0,0,0))
    R.red=R.lamp_material("red","#FF1A10",1.9,25,side=1); R.dot=R.ball("dot",.33,(6.95,0,.33),R.red)
    R.camera((0,-16,1.5),(0,0,2.4),mm=40)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
HIT=31.2; BLUR=.16
def front(f):                                                           # the head of the light: in, through the letters in three beats, out
    k=min(max(f/HIT,0),1); return -2.2+(LONG+2.2+.55)*(.72*k+.28*k*k) if f<HIT else LONG+.55+1.15*(f-HIT)
def head(f):                                                            # where it is, smoothed
    def at(w):
        u=w/LONG*60
        if u<=0: return -6.4+w
        if u>=60: return 6.4+min(w-LONG,0)
        i=int(u); q=[h[1] for h in FL["head"][i:i+2] if h[1] is not None]; return ((q[0] if q else 1280)*(1-u+i)+(q[-1] if q else 1280)*(u-i)-1280)/200
    return sum(at(front(f+d)) for d in range(-5,6))/11
def act(R,f):
    w=front(f)
    for m in R.ms: R.value(m,"front",w); R.value(m,"head",2.4); R.value(m,"soft",.1); R.value(m,"tail",1.5)
    for m in R.ms: R.value(m,"again",-9+ (f-27.5)*3.1 if f>27.5 else -1e6)
    k=ease((f-17)/17); x=head(f); far=5.4+11.2*k; cx=(x-.5)*(1-k)+.35*k
    far+=.028*max(f-32,0); R.aim((cx+1.5*(1-k)-.035*max(f-32,0),-far,.75+.95*k),(cx,0,1.25+1.05*k),roll=math.radians(-5*(1-k)))
    push=max(0,w-LONG-.25); R.dot.location=(6.95+push,0,.33); R.dot.rotation_euler=(0,push/.33,0)
