"""I CAN'T STOP, eight beats. The full stop comes back as the ball of a sing-along: it hops from letter to letter and switches them on. Then it cannot stop:
it hops onto the next sentence and the next, to the horizon; then we fly after it through the O of every one of them."""
import json, math, bpy
from pathlib import Path
HERE=Path(__file__).parent; OLD=HERE.parent.parent/"end-10/room"; FL=json.load(open(OLD/"stop-flow.json")); LONG=FL["longest"]/200
PINK=[(0,"#00F0FF"),(.14,"#00F0FF"),(.3,"#3C96FF"),(.42,"#B43CFF"),(.55,"#FF0AC0"),(.7,"#FF0AA0"),(1,"#FF0AA0")]
CYAN=[(0,"#FF0AA0"),(.2,"#D220FF"),(.45,"#5A46FF"),(.68,"#00AAFF"),(.8,"#00E6FF"),(1,"#00FFD2")]
VIOLET=[(0,"#00FFC8"),(.2,"#00C8FF"),(.45,"#3C50FF"),(.68,"#8A28FF"),(.85,"#DC28FF"),(1,"#FF28B4")]
MINT=[(0,"#B428FF"),(.2,"#5A3CFF"),(.45,"#008CFF"),(.68,"#00F5BE"),(.85,"#3CFFA0"),(1,"#78FF8C")]
ROWS,GAP,HOLE=18,5.,(2.6,1.83); CUTS=(64,); BLUR=.3
beat=lambda f:(f+.255)/10.6667                                         # beats since the first picture
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def out(a,p=3): return 1-(1-min(max(a,0),1))**p
def spline(keys,t):
    """Smooth through the keys, never turning back between them."""
    if t<=keys[0][0]: return keys[0][1]
    if t>=keys[-1][0]: (a,p),(b,q)=keys[-2:]; return q+(q-p)/(b-a)*(t-b)
    n=next(i for i in range(len(keys)-1) if keys[i+1][0]>=t); s=[(keys[i+1][1]-keys[i][1])/(keys[i+1][0]-keys[i][0]) for i in range(len(keys)-1)]
    m=lambda i: s[0] if i==0 else s[-1] if i==len(keys)-1 else 0 if s[i-1]*s[i]<=0 else 2*s[i-1]*s[i]/(s[i-1]+s[i])
    (a,p),(b,q)=keys[n],keys[n+1]; h=b-a; u=(t-a)/h; return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*m(n)+(3*u*u-2*u**3)*q+(u**3-u*u)*h*m(n+1)
R0=.33
# where the ball lands, in beats; the letter under it is lit by then
STRIKE=(-6.5,.37); LAND=[(.5,(-5.05,1.62)),(1.,(-3.4,1.88)),(1.5,(-.95,2.4)),(2.,(.9,3.2)),(2.5,(3.45,3.94)),(3.,(5.62,4.68))]
LIT=[(0,-.05),(.5,.075*LONG),(1.,.185*LONG),(1.5,.315*LONG),(2.,.59*LONG),(2.5,.735*LONG),(3.,.885*LONG),(3.3,LONG+.4),(3.6,LONG+14)]
HOPS=[(4.,(4.55,-.74,R0)),*((b,(5.62,GAP*k,R0+4.68)) for k,b in enumerate((4.5,5.,5.25,5.5,5.625,5.75,5.875,6.,6.125),1))]      # then it hops from sentence to sentence
def ball(t):
    """x, y, z and how flat it is pressed"""
    if t<.5: k=max(t-.03,0)/.47; p,q=STRIKE,LAND[0][1]; return p[0]+(q[0]-p[0])*k,-.02,R0+p[1]+(q[1]-p[1])*k+4*k*(1-k)*1.25,1-.30*max(0,1-k*6)     # it strikes the line on the drum, and that lights it
    for (a,p),(b,q) in zip(LAND,LAND[1:]):
        if a<=t<b: k=(t-a)/(b-a); up=.85+.25*(b>2.2); return p[0]+(q[0]-p[0])*k,-.02,R0+p[1]+(q[1]-p[1])*k+4*k*(1-k)*up,1-.22*max(0,1-k*6)
    if t<4:
        if t<3.5: k=(t-3)/.5; return 5.62-.95*k,-.02-.72*out(k,2),R0+4.68*(1-k)+4*k*(1-k)*.75,1-.22*max(0,1-k*6)
        k=min(1,(t-3.5)/.34); return 4.67-.12*k,-.74,R0+4*k*(1-k)*.55,1-.22*max(0,1-k*5)
    if t<6:
        for (a,p),(b,q) in zip(HOPS,HOPS[1:]):
            if a<=t<b: k=(t-a)/(b-a); up=1.5*(b-a)/.5; return p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k,p[2]+(q[2]-p[2])*k+4*k*(1-k)*up,1-.22*max(0,1-k*6)
    k=1-out((t-6)/.3); return HOLE[0]+.10*math.sin(t*9)+1.3*k,fly(t)+10.5-2.2*ease((t-6)/.3)+17*ease((t-7.45)/.55)**2,HOLE[1]+.12*math.sin(t*7+1)+2.7*k,1.
def fly(t): return spline([(6,2.2),(6.25,GAP),(6.5,2*GAP),(6.75,3*GAP),(7,4*GAP),(7.125,4.9*GAP),(7.25,5.8*GAP),(7.5,7.8*GAP),(7.75,9.9*GAP),(8,12*GAP)],t)
def passed(y,lo,hi):
    """When the ball goes through the sentence that stands at y."""
    for _ in range(30):
        m=(lo+hi)/2
        if ball(m)[1]<y: lo=m
        else: hi=m
    return hi
def build(R):
    px=lambda x,y:((x-1280)/200,(1019-y)/200); R.rows=[]; shape=[q["rings"] for q in json.load(open(OLD/"stop.json")) if q["box"][2]>200]
    def lamp(name,stops):
        m=R.lamp_material(name,"#FF0AA6",1.,6,side=.42); R.ramp(m,stops,0,-6.4,6.4,front=False); t=m.node_tree; n=t.nodes; L=t.links.new; em=n["lamp"]
        # the middle of a stroke is brighter and a little paler, like in a glass tube
        tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(200/2560,200/1440,0); mp.inputs["Location"].default_value=(1280/2560,1-1019/1440,0); L(tc.outputs["Object"],mp.inputs[0])
        im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(HERE/"stop-core.png"),check_existing=True); im.image.colorspace_settings.name="Non-Color"; im.extension="EXTEND"; L(mp.outputs[0],im.inputs[0])
        pw=n.new("ShaderNodeMath"); pw.operation="MULTIPLY"; pw.inputs[1].default_value=.04; L(im.outputs[0],pw.inputs[0]); mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; col=em.inputs[0].links[0].from_socket
        L(pw.outputs[0],mx.inputs[0]); L(col,mx.inputs[6]); mx.inputs[7].default_value=(1,1,1,1); L(mx.outputs[2],em.inputs[0])
        st=em.inputs[1].links[0].from_socket; ma=n.new("ShaderNodeMath"); ma.operation="MULTIPLY_ADD"; L(im.outputs[0],ma.inputs[0]); ma.inputs[1].default_value=.62; ma.inputs[2].default_value=.5; mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L(st,mu.inputs[0]); L(ma.outputs[0],mu.inputs[1]); L(mu.outputs[0],em.inputs[1]); return m
    first=lamp("tube",PINK); R.flow(first,OLD/"stop-flow.png",LONG,(200,1280,-200,1019),1); R.first=[first]
    letters=[R.outline(f"t{i}",r,first,px,depth=.34,bevel=.05) for i,r in enumerate(shape)]
    for name,box,at0,when in (("in",(-9000,46,945.5,1007.7),-6.4,0.),("outl",(2535,12000,918.5,1018.5),6.36,LONG-.05)):     # the line comes from far away and goes on
        m=lamp(name,PINK); t=m.node_tree; n=t.nodes; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0]); a=n.new("ShaderNodeMath"); a.operation="ADD"; a.inputs[1].default_value=when-at0; t.links.new(sp.outputs[0],a.inputs[0]); R.front(m,a.outputs[0]); R.first.append(m)
        x0,x1,y0,y1=box; letters.append(R.outline(name,[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],m,px,depth=.338,bevel=.05))
    for k in range(1,ROWS):
        m=lamp(f"row{k}",[PINK,CYAN,VIOLET,MINT][k%4]); t=m.node_tree; n=t.nodes; L=t.links.new; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
        mid=n.new("ShaderNodeValue"); mid.name="mid"; a=n.new("ShaderNodeMath"); a.operation="SUBTRACT"; L(mid.outputs[0],a.inputs[1]); L(sp.outputs[0],a.inputs[0]); q=n.new("ShaderNodeMath"); q.operation="ABSOLUTE"; L(a.outputs[0],q.inputs[0]); R.front(m,q.outputs[0]); m.cycles.emission_sampling="NONE"; R.rows.append(m)
        for o in letters:
            c=o.copy(); c.location.y=GAP*k; R.add(c); c.material_slots[0].link="OBJECT"; c.material_slots[0].material=m
    floor=R.principled("floor","#020203",rough=.1,spec=.7,bump=.35,scale=.9,rough_noise=.05); R.plane("floor",(400,400),floor,(0,150,0))
    R.red=R.lamp_material("red","#FF1A10",1.9,25,side=1); R.dot=R.ball("dot",R0,(0,0,0),R.red)
    R.camera((0,-16,1.5),(0,0,2.4),mm=40); R.cam.data.clip_start=.02; R.cam.data.clip_end=500
    R.when=[HOPS[k][0] if k<len(HOPS) else 9 for k in range(ROWS)]; R.late=[passed(GAP*k,6,8) for k in range(ROWS)]
def act(R,f):
    t=beat(f); x,y,z,flat=ball(t); R.dot.location=(x,y,z); R.dot.scale=(1/math.sqrt(flat),1/math.sqrt(flat),flat)
    w=spline(LIT,t); tail=1.5
    for m in R.first:
        R.value(m,"front",w if t<6 else 1e6); R.value(m,"head",2.2 if t<4 else 0); R.value(m,"soft",.12); R.value(m,"tail",tail)
        s=max([q for q in (3.,3.5,4.,4.5,5.,5.5) if q<=t],default=None); R.value(m,"again",-1e6 if s is None or t>=6 else -1+(t-s)*40); R.glow(m,1+1.6*math.exp(-t/.09) if t<.5 else 1.)      # the blow lights it
    for k,m in enumerate(R.rows,1):
        d=t-(R.when[k] if t<6 else R.late[k]); R.value(m,"mid",5.6 if t<6 else HOLE[0]); R.value(m,"front",70*d if d>0 else -1e3); R.value(m,"soft",.9); R.value(m,"head",3.); R.value(m,"tail",2.4); R.value(m,"again",-1e6)
        R.glow(m,(1+1.6*math.exp(-max(d,0)/.12))*(math.exp(-GAP*k/75) if t<6 else 1))
    c=R.cam.data
    if t<6:
        c.lens=40; c.shift_x=c.shift_y=0
        k=ease((t-1.2)/1.75); cx=spline([(0,-3.45),(.5,-3.3),(1,-2.7),(1.5,-1.),(2,.2),(2.5,.9),(3,.35),(3.01,.35),(4,.35)],min(t,4)); far=7.2+9.6*k
        at,to,roll=(cx+1.6*(1-k),-far,.9+.85*k),(cx,0,1.75+.55*k),-4.5*(1-k)
        n=max([q for q in (3.,3.5) if q<=t],default=None)
        if n: p=math.exp(-(t-n)/.13); at=(at[0],at[1]+1.1*p,at[2]); roll+=.9*p*(1 if n==3. else -1)
        if t>=4:
            j=sum(out((t-q)/.34,4) for q in (4.,4.5,5.,5.5))/4; at=(.35+1.3*j,-16.8+.2*j,1.75+9.6*j); to=(.35+.9*j,6.8*j,2.3+.1*j); roll=0
        R.aim(at,to,roll=math.radians(roll)); return
    c.lens=21; y=fly(t); s=max(q for q in (6.,6.5,7.,7.25,7.5,7.75) if q<=t); i=(6.,6.5,7.,7.25,7.5,7.75).index(s); turn=sum((14 if n%2 else -16)*out((t-q)/.3,4)*1. for n,q in enumerate((6.,6.5,7.,7.25,7.5,7.75)) if q<=t)
    c.shift_x=.1667*ease((t-7.25)/.7); c.shift_y=0.                              # the far end moves to where the mouth opens in the next scene
    R.aim((HOLE[0],y,HOLE[1]),(HOLE[0],y+10,HOLE[1]),roll=math.radians(turn))
