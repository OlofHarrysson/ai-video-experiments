"""WHO'S THERE? Two walls meet at a door that opens a crack; its light runs along the letters, and something looks in."""
import json, math, bpy
from pathlib import Path
HERE=Path(__file__).parent
A=math.radians(19.5); LEN=5.8; Z0,Z1=.72,2.42
def build(R):
    parts=json.load(open(HERE/"who.json")); R.w=[]; R.m=[]
    dark=R.principled("wall","#0A080D",rough=.5,spec=.3,bump=.15,scale=3)
    for side in (-1,1):
        e=bpy.data.objects.new("side",None); R.add(e)
        m=R.lamp_material(f"let{side}","#FF1CB4",1.05,1.2,side=.5); R.ramp(m,[(0,"#FF2EC0"),(.16,"#FF10B4"),(.4,"#CE12C8"),(.7,"#8C12C4"),(1,"#6A0EB4")],0,0,LEN,flip=side<0)
        R.m.append(m); obs=[]
        for i,p in enumerate(parts):
            x=p["box"][0]
            if (x<1240)!=(side<0): continue
            k=LEN/(1126 if side<0 else 1229); pl=(lambda x,y:((x-1200)*k-.06,Z1-(y-418)/605*(Z1-Z0))) if side<0 else (lambda x,y:((x-1256)*k+.06,Z1-(y-418)/605*(Z1-Z0)))
            ob=R.outline(f"w{i}",p["rings"],m,pl,depth=.016,bevel=.003); ob.parent=e; ob.location=(0,-.012,0); obs.append(ob)
        w=R.plane("wall",(9,9),dark,(side*4.5,0,4.5),(math.pi/2,0,0)); w.parent=e; e.rotation_euler=(0,0,-side*(math.pi/2-A)); R.w.append(e)
    floor=R.principled("floor","#6A5A68",rough=.34,spec=.45,bump=.12,scale=2.2,rough_noise=.08); R.plane("floor",(40,40),floor,(0,-8,0))
    m=bpy.data.materials.new("slit"); m.use_nodes=True; t=m.node_tree; n=t.nodes; n.clear(); L=t.links.new; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    mr=n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-4; mr.inputs["From Max"].default_value=4; L(sp.outputs[1],mr.inputs["Value"]); cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp; st=[(0,"#FF7AE0"),(.3,"#FF5AD6"),(.7,"#E030FF"),(1,"#7A18FF")]
    while len(e.elements)<4: e.elements.new(.5)
    for el,(p,c) in zip(e.elements,st): el.position=p; el.color=(*R.lin(c),1)
    L(mr.outputs[0],cr.inputs[0]); em=n.new("ShaderNodeEmission"); em.name="lamp"; L(cr.outputs[0],em.inputs[0]); o=n.new("ShaderNodeOutputMaterial"); L(em.outputs[0],o.inputs[0]); R.slit=m; R.strip=R.plane("strip",(6,8),m,(0,1.6,4),(math.pi/2,0,0)); R.strip.visible_diffuse=False; R.strip.visible_shadow=False
    R.bulb=R.bulb("behind",.05,900,"#FF14B0",(-.16,.62,2.6))
    R.red=R.lamp_material("red","#FF1A10",1.9,6,side=1); R.dot=R.ball("dot",.105,(0,.05,2.35),R.red)
    R.camera((0,-8.75,1.5),(0,0,1.42),mm=24)
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def gap(f):
    knock=lambda a:.085*max(0,1-abs(f-a-1)/2.5)
    g=.016+knock(0)+knock(5.33)
    if f>=10.67: u=f-10.67; g+=.24*(1-math.exp(-u/2.2))+.01*math.sin(u*.9)*math.exp(-u/8)
    if f>=32: g+=1.5*ease((f-32)/10.67)**1.7
    return g
def act(R,f):
    g=gap(f); t=f/24
    for e,s in zip(R.w,(-1,1)): e.location=(s*g/2,0,0)
    a=min(1,g/.24 if f>=10.67 else g/.09); run=0 if f<10.67 else (f-10.67)/1.55
    for m,s in zip(R.m,(-1,1)):
        fr=.25+run if f>=10.67 else 1.5*(g-.016)/.085
        R.value(m,"front",fr); R.value(m,"soft",.5)
        R.value(m,"head",.9 if f<32 else 0); R.glow(m,.25+.75*a+1.3*ease((f-32)/10.67))
    R.slit.node_tree.nodes["lamp"].inputs[1].default_value=1.25+2*ease((f-34)/8)
    R.bulb.data.energy=330*min(g/.12,1.5)+5000*ease((f-33)/9)
    look=.34-.3*ease((f-15.5)/3.5) if f<21.33 else .04-.085*ease((f-21.33)/2.5)+.045*ease((f-29)/3)           # it slides in from the side, looks left, looks at us
    R.dot.location=(look,.06,2.3); R.dot.hide_render=f<14.9
    go=max(0,(f-31.5)/11.2); y=-8.95+.035*max(f-10.67,0)+7.9*go**2.6; R.aim((0,y,1.5+.55*go**2),(0,y+10,1.42+.9*go**2))
