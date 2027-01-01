"""I CAN'T STOP, eight beats. The full stop comes back as the ball of a sing-along, and it is the drum: wherever it lands, a word is switched on, I - CAN'T - STOP, and in between nothing moves but the ball.
On the fourth drum it lands behind the sentence, where a full stop belongs, and the line shoots away from under it. Then it cannot stop: every landing is one more sentence; then we are pushed through the O's, one push for every half beat."""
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
# where the ball lands, in beats: on the I, on the T, on the P; then on the floor behind the P, where the full stop belongs
LAND=[(0.,(-5.17,1.64)),(1.,(-1.0,2.42)),(2.,(5.62,4.68))]; POINT=(7.0,-.62)
# how far the line is lit: it leaps at every drum and stands still until the next one; (beat, from, to, how long the leap takes)
LIT=[(-.12,-.05,.125*LONG,.16),(.94,.125*LONG,.385*LONG,.20),(1.94,.385*LONG,.945*LONG,.22),(2.95,.945*LONG,LONG+15,.34)]
WALL=-5.40                                                             # on the first drum the light ends between I and C, along a line that leans like the letters
HOPS=[(3.5,(*POINT,R0)),*((b,(5.62,GAP*k,R0+4.68)) for k,b in enumerate((4.,4.5,5.,5.25,5.5,5.75,6.,6.125),1))]                  # then it hops from sentence to sentence
def lit(t):
    b,p,q,k=[v for v in LIT if v[0]<=t or v is LIT[0]][-1]; return p+(q-p)*out((t-b)/k,2.2)
def ball(t):
    """x, y, z and how flat it is pressed"""
    flat=lambda k,d=.34: 1-d*max(0,1-k*6)
    for (a,p),(b,q) in zip(LAND,LAND[1:]):
        if a<=t<b: k=(t-a)/(b-a); return p[0]+(q[0]-p[0])*k,-.02,R0+p[1]+(q[1]-p[1])*k+4*k*(1-k)*(1.05 if a==0 else 1.3),flat(k)
    if t<3: k=t-2; return 5.62+(POINT[0]-5.62)*k,-.02+(POINT[1]+.02)*k,R0+4.68*(1-k**1.25)+4*k*(1-k)*.9,flat(k)
    if t<3.5: k=(t-3)/.5; return *POINT,R0+4*k*(1-k)*.95,flat(k,.42)
    if t<6:
        for (a,p),(b,q) in zip(HOPS,HOPS[1:]):
            if a<=t<b: k=(t-a)/(b-a); up=1.7*(b-a)/.5; return p[0]+(q[0]-p[0])*k+(5.6*k*(1-k) if a==3.5 else 0),p[1]+(q[1]-p[1])*k,p[2]+(q[2]-p[2])*k+4*k*(1-k)*up,flat(k)
    k=1-out((t-6)/.26,2.4); return HOLE[0]+.10*math.sin(t*9)+.66*k,fly(t)+8.3-5.9*k+17*ease((t-7.45)/.55)**2,HOLE[1]+.12*math.sin(t*7+1)+1.35*k,1.       # it dives past us into the first O
PUSH=[(6.,2.2,1.5*GAP),(6.5,1.5*GAP,3.5*GAP),(7.,3.5*GAP,6.5*GAP),(7.5,6.5*GAP,12*GAP)]                                              # every half beat throws us through the next O's
def fly(t): b,p,q=[v for v in PUSH if v[0]<=t or v is PUSH[0]][-1]; k=(t-b)/.5; return p+(q-p)*(.84*out(k,2.6)+.16*k if b<7.5 else .45*out(k,2.2)+.55*k)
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
    def wall(m):
        t=m.node_tree; n=t.nodes; L=t.links.new; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); em=n["lamp"]; w=n.new("ShaderNodeValue"); w.name="wall"; w.outputs[0].default_value=1e6
        def op(kind,*a):
            o=n.new("ShaderNodeMath"); o.operation=kind
            for i,v in enumerate(a):
                if isinstance(v,(int,float)): o.inputs[i].default_value=v
                else: L(v,o.inputs[i])
            return o
        lean=op("SUBTRACT",sp.outputs[0],op("MULTIPLY",op("SUBTRACT",sp.outputs[1],.47).outputs[0],.42).outputs[0]); q=op("DIVIDE",op("SUBTRACT",w.outputs[0],lean.outputs[0]).outputs[0],.05); q.use_clamp=True
        L(op("MULTIPLY",em.inputs[1].links[0].from_socket,q.outputs[0]).outputs[0],em.inputs[1])
    wall(first)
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
    next(x for x in first.node_tree.nodes if x.type=="BSDF_DIFFUSE").inputs[0].default_value=(.05,.05,.06,1)
    R.red=R.lamp_material("red","#FF1A10",1.9,25,side=1); R.gives=next(x for x in R.red.node_tree.nodes if x.type=="MAP_RANGE" and x.inputs["To Min"].default_value==25); R.dot=R.ball("dot",R0,(0,0,0),R.red)
    R.camera((0,-16,1.5),(0,0,2.4),mm=40); R.cam.data.clip_start=.02; R.cam.data.clip_end=500
    R.when=[HOPS[k][0] if k<len(HOPS) else 9 for k in range(ROWS)]; R.late=[0. if k<2 else passed(GAP*k,6,8) for k in range(ROWS)]
EYES=[(0.,(-2.75,-8.1,1.0),(-3.05,0,1.86),-2.5),(1.,(.72,-17.4,1.75),(.72,0,2.34),0.)]                                              # from where we see it: near the I, and with the second drum far enough back for the whole sentence
def eye(t):
    n=[i for i,v in enumerate(EYES) if v[0]-.06<=t or i==0][-1]; b,at,to,ro=EYES[n]
    if n==0: return at,to,ro
    _,a0,t0,r0=EYES[n-1]; k=out((t-b+.06)/.36,3); m=lambda p,q:tuple(x+(y-x)*k for x,y in zip(p,q)); return m(a0,at),m(t0,to),r0+(ro-r0)*k
def act(R,f):
    t=beat(f); x,y,z,flat=ball(t); R.dot.location=(x,y,z); R.dot.scale=(1/math.sqrt(flat),1/math.sqrt(flat),flat)
    w=lit(t); last=math.floor(t); e=t-last; drum=math.exp(-e/.13); hat=math.exp(-(e-.5)/.07) if e>=.5 else 0.                          # everything that is lit beats with the drum and flickers with the hi-hat
    for m in R.first:
        R.value(m,"front",w if t<6 else 1e6); R.value(m,"head",2.4 if t<3.6 else 0); R.value(m,"soft",.12); R.value(m,"tail",1.5); R.value(m,"again",-1e6); R.glow(m,.84+1.55*drum+.22*hat if t<6 else 1.)
    R.value(R.first[0],"wall",WALL if t<1 else 1e6)
    for k,m in enumerate(R.rows,1):
        d=t-(R.when[k] if t<6 else R.late[k]); R.value(m,"mid",5.6 if t<6 else HOLE[0]); R.value(m,"front",95*d if d>0 else -1e3); R.value(m,"soft",.9); R.value(m,"head",3.); R.value(m,"tail",2.4); R.value(m,"again",-1e6)
        R.glow(m,(1+1.9*math.exp(-max(d,0)/.10)+(.7*drum if t<6 else 0))*(math.exp(-GAP*k/75) if t<6 else 1))
    R.gives.inputs["To Min"].default_value=150-125*ease((t-1.9)/.2)                                              # in the dark the ball is the only lamp: its light runs along the tubes that are still off
    c=R.cam.data
    if t<6:
        c.lens=40; c.shift_x=c.shift_y=0; at,to,roll=eye(t); near=-at[1]/17.4
        p=math.exp(-e/.12); s=(1,-1,1,-1,1,-1)[last]; roll+=1.3*p*s*math.cos(e*30); at=(at[0],at[1]+1.0*p*near*(last>0),at[2]+.16*p*near*math.cos(e*34))      # the drum shakes us
        if t>=4:
            j=sum(out((t-q)/.34,4) for q in (4.,4.5,5.,5.5))/4; at=(.72+.93*j,-17.4+.8*j+.7*p,1.75+9.6*j+.16*p*math.cos(e*34)); to=(.72+.53*j,6.8*j,2.34+.75*j)
        R.aim(at,to,roll=math.radians(roll)); return
    y=fly(t); q=[v[0] for v in PUSH if v[0]<=t][-1]; c.lens=21-5.5*math.exp(-(t-q)/.13); turn=sum((15 if n%2 else -17)*out((t-v[0])/.28,4) for n,v in enumerate(PUSH) if v[0]<=t)
    c.shift_x=.1667*ease((t-7.25)/.7)*c.lens/21; c.shift_y=0.                     # the far end moves to where the mouth opens in the next scene
    R.aim((HOLE[0],y,HOLE[1]),(HOLE[0],y+10,HOLE[1]),roll=math.radians(turn))
