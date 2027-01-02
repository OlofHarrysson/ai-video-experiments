"""SOMEONE TAKE THE WORDS OUT OF ME, twelve beats. The full stop has come out of a singing mouth and pulls a satin ribbon after it: the words. SOMEONE is out already when the picture comes; then it pulls on the drum: every drum one tug, and a tug is one word. On the eighth beat the whole sentence hangs there.
The ribbon is taut when it is pulled and sags until the next tug; the eye flies along with the ball and stands still in between. A hand takes the ball and pulls everything out; then the dot comes back and is swallowed. The ribbon has the shape of the one in studies/end-10/output-takes/ribbon-1.png when it is seen through the first camera."""
import json, math, bpy
import numpy as np
from pathlib import Path
HERE=Path(__file__).parent; TXT=json.load(open(HERE/"ribbon-text.json")); DIST,MM=32.,60.
beat=lambda f:(f+.5+.42)/10.6667                                        # beats since this scene began, in the middle of a picture (the first one comes .42 of a frame after the beat)
N,M=1100,21
# the two edges of the ribbon: upper point, lower point (pixels of a 1920 x 1080 picture), how far behind the plane of the picture
WAY=[((258,228),(258,240),.0),((300,222),(304,262),-.15),((350,208),(342,282),-.35),((400,188),(388,290),-.55),((462,150),(445,283),-.75),((560,117),(553,262),-.95),((660,89),(660,236),-1.05),((760,64),(765,213),-1.1),((860,44),(868,192),-1.1),((960,30),(970,177),-1.),((1060,23),(1074,166),-.8),((1150,23),(1170,161),-.55),((1215,32),(1240,170),-.25),
 ((1262,62),(1288,200),.25),((1258,104),(1292,248),.95),((1180,160),(1215,305),1.6),((1000,222),(1030,368),1.95),((800,268),(818,424),1.95),((600,292),(604,462),1.7),((440,330),(420,515),1.25),((340,366),(296,565),.7),
 ((293,392),(232,606),.1),((318,400),(266,606),-.45),((420,396),(385,592),-.95),((520,381),(500,578),-1.25),((620,363),(608,564),-1.45),((720,348),(715,549),-1.55),((820,336),(820,536),-1.6),((920,323),(925,523),-1.6),((1020,311),(1030,513),-1.55),((1120,299),(1135,505),-1.45),((1220,292),(1240,501),-1.3),((1320,290),(1345,502),-1.1),((1420,292),(1448,512),-.8),((1500,300),(1530,533),-.45),
 ((1584,350),(1606,572),.3),((1592,420),(1612,640),1.2),((1480,478),(1508,705),2.1),((1250,540),(1280,768),2.7),((980,588),(1000,806),2.8),((700,607),(700,838),2.6),((450,612),(425,872),2.1),((250,618),(190,915),1.4),((120,640),(50,990),.7),
 ((66,664),(-26,1074),.0),((110,680),(30,1078),-.7),((200,692),(140,1078),-1.2),((340,699),(300,1076),-1.6),((480,700),(455,1074),-1.85),((620,697),(605,1069),-2.),((760,694),(750,1063),-2.),((900,690),(895,1055),-1.95),((1040,694),(1040,1045),-1.8),((1160,706),(1165,1037),-1.6),((1280,724),(1290,1029),-1.4),((1400,746),(1412,1012),-1.15),((1500,772),(1518,970),-.9),((1568,808),(1580,912),-.65),((1612,834),(1614,866),-.5),((1634,846),(1634,852),-.45)]
ROW=[(4,12),(21,34),(44,56)]                                            # stations between which the words stand
def world(p,y): k=(DIST+y)/DIST/100; return ((p[0]-960)*k,y,(540-p[1])*k)
def shape():
    """Both edges, evenly spaced along the ribbon; where each station is; which part of the writing lies where."""
    t=np.array([world(a,y) for a,b,y in WAY]); b=np.array([world(b,y) for a,b,y in WAY]); c=(t+b)/2; k=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(c,axis=0),axis=1)))]
    def cr(P,u):                                                        # a smooth curve through the stations
        i=np.clip(np.searchsorted(k,u,side="right")-1,0,len(k)-2); h=(k[i+1]-k[i])[:,None]; x=((u-k[i])[:,None])/h; d=np.gradient(P,k,axis=0); return (2*x**3-3*x*x+1)*P[i]+(x**3-2*x*x+x)*h*d[i]+(3*x*x-2*x**3)*P[i+1]+(x**3-x*x)*h*d[i+1]
    u=np.linspace(0,k[-1],12000); T,B=cr(t,u),cr(b,u); C=(T+B)/2; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; at=np.interp(k,u,s); S=np.linspace(0,s[-1],N)
    f=lambda P:np.stack([np.interp(S,s,P[:,j]) for j in range(3)],1); T,B=f(T),f(B); w=np.linalg.norm(T-B,axis=1)
    U,V=np.full(N,-1.),np.full(N,0)
    for r,((i,j),(x0,x1,y0,y1,wide)) in enumerate(zip(ROW,TXT["rows"])):
        m=(S>=at[i]-.02)&(S<=at[j]+.02); d=np.r_[0,np.cumsum(np.diff(S)/((w[1:]+w[:-1])/2))]; q=d-np.interp(at[i],S,d); full=np.interp(at[j],S,d)-np.interp(at[i],S,d); U[m]=(q[m]/full)*wide/TXT["wide"]; V[m]=r
    return S,T,B,w,U,V,at
def ease(a): a=min(max(a,0),1); return a*a*(3-2*a)
def out(a,p=3): return 1-(1-min(max(a,0),1))**p
def spline(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    if t>=keys[-1][0]: return keys[-1][1]
    n=next(i for i in range(len(keys)-1) if keys[i+1][0]>=t); s=[(keys[i+1][1]-keys[i][1])/(keys[i+1][0]-keys[i][0]) for i in range(len(keys)-1)]
    m=lambda i: s[0] if i==0 else s[-1] if i==len(keys)-1 else 0 if s[i-1]*s[i]<=0 else 2*s[i-1]*s[i]/(s[i-1]+s[i])
    (a,p),(b,q)=keys[n],keys[n+1]; h=b-a; u=(t-a)/h; return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*m(n)+(3*u*u-2*u**3)*q+(u**3-u*u)*h*m(n+1)
# the tugs: when, and how far along the ribbon the ball is then (where the words end: SOME 6.7, ONE 10, TAKE 27.7, THE 30.8, WORDS 36.2, OUT 63.7, OF 67.6, ME 71.9). SOMEONE is there from the first picture; then a word a drum, and with the seventh the whole sentence
TUGS=[(-9.,11.2),(0.,12.5),(1.,29.3),(2.,32.5),(3.,38.1),(4.,65.4),(5.,69.3),(6.,72.9),(7.,None)]; LEAD=.06
BEND=(1.,4.)                                                            # these go round a bend: a long way, so they set off earlier
START=lambda b: b+.086 if b==0 else b-(.34 if b in BEND else .17)       # it sets off before the drum, so that it arrives with it
LONG=lambda b: .42 if b in BEND else .23
HITS=[0.,1.,2.,3.,4.,5.,6.,7.,8.,9.,10.,10.5,11.,11.5]
def since(t): return t-max([h for h in HITS if h-LEAD<=t] or [0.])+LEAD        # beats since the last tug
def ahead(A,t):
    """How far the ball has come along the ribbon: it jumps there, then gives back a little."""
    give=lambda e: .38*ease((e-.25)/.6); p=TUGS[0][1]
    for (b,q),(c,_) in zip(TUGS[1:],TUGS[2:]+[(99.,0)]):
        q=A.L if q is None else q
        e=max(min(t,START(c))-START(b),0); v=p+(q-p)*out(e/LONG(b),2.6)-(0 if q==A.L else give(e-LONG(b)+.23))
        if t<START(c) or c==99.: return min(v,A.L)
        p=v
def build(R):
    sc=R.scene; A=R.A=type("A",(),{})(); A.S,A.T,A.B,A.w,A.U,A.V,A.at=shape(); at=A.at; A.L=A.S[-1]
    # the satin
    m=bpy.data.materials.new("satin"); m.use_nodes=True; t=m.node_tree; n=t.nodes; L=t.links.new; b=n["Principled BSDF"]; uv=n.new("ShaderNodeUVMap"); uv.uv_map="words"; im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(HERE/"ribbon-text.png")); im.image.colorspace_settings.name="Non-Color"; im.extension="CLIP"; L(uv.outputs[0],im.inputs[0])
    mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(.56,.0002,.235,1); mx.inputs[7].default_value=(.86,.82,.9,1); L(im.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=.34; b.inputs["Specular IOR Level"].default_value=.8; b.inputs["Metallic"].default_value=.38; b.inputs["Anisotropic"].default_value=.75; b.inputs["Specular Tint"].default_value=(1,.3,.8,1); b.inputs["Sheen Weight"].default_value=.25; b.inputs["Sheen Roughness"].default_value=.35; b.inputs["Sheen Tint"].default_value=(1,.4,.75,1)
    tg=n.new("ShaderNodeTangent"); tg.direction_type="UV_MAP"; tg.uv_map="cloth"; L(tg.outputs[0],b.inputs["Tangent"])
    cl=n.new("ShaderNodeUVMap"); cl.uv_map="cloth"; mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.34,.95,1); mp.inputs["Rotation"].default_value=(0,0,.5); L(cl.outputs[0],mp.inputs[0]); no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=.9; no.inputs["Detail"].default_value=1.; L(mp.outputs[0],no.inputs["Vector"])
    bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.8; bu.inputs["Distance"].default_value=.3; L(no.outputs[0],bu.inputs["Height"])
    we=n.new("ShaderNodeTexNoise"); we.inputs["Scale"].default_value=55; mw=n.new("ShaderNodeMapping"); mw.inputs["Scale"].default_value=(1,6,1); L(cl.outputs[0],mw.inputs[0]); L(mw.outputs[0],we.inputs["Vector"]); bw=n.new("ShaderNodeBump"); bw.inputs["Strength"].default_value=.12; bw.inputs["Distance"].default_value=.01; L(we.outputs[0],bw.inputs["Height"]); L(bu.outputs[0],bw.inputs["Normal"]); L(bw.outputs[0],b.inputs["Normal"]); R.satin=m
    me=bpy.data.meshes.new("ribbon"); f=[(i*M+j,(i+1)*M+j,(i+1)*M+j+1,i*M+j+1) for i in range(N-1) for j in range(M-1)]; me.from_pydata([(0,0,0)]*(N*M),[],f); me.materials.append(m); me.polygons.foreach_set("use_smooth",[True]*len(f))
    a=me.uv_layers.new(name="words"); c=me.uv_layers.new(name="cloth"); v=np.linspace(0,1,M); W=[]; C=[]
    for i in range(N-1):
        ok=A.U[i]>=0 and A.U[i+1]>=0 and A.V[i]==A.V[i+1]
        for j in range(M-1):
            for p,q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)): W+=[A.U[p] if ok else -5.,(2-A.V[i]+v[q])/3 if ok else -5.]; C+=[A.S[p],v[q]*A.w[p]]
    a.data.foreach_set("uv",W); c.data.foreach_set("uv",C); ob=R.ribbon=R.add(bpy.data.objects.new("ribbon",me)); ob.shape_key_add(name="Basis"); k=ob.shape_key_add(name="next"); k.value=0; k.keyframe_insert("value",frame=0); k.value=1; k.keyframe_insert("value",frame=1)
    so=ob.modifiers.new("thick","SOLIDIFY"); so.thickness=.035; so.offset=0
    # light: a large soft lamp in front, a hard one from behind for the edges
    R.key=R.area("key",(13,8),6800,"#FFF2FB",(-9,-17,13),(0,0,0)); R.area("rim",(26,2),6000,"#FFA0DC",(2,9,12),(0,-1,0)); R.area("side",(4,12),2600,"#FF8AD8",(19,-7,2),(0,0,0)); R.area("low",(18,5),900,"#C850FF",(0,-12,-13),(0,0,-1))
    w=sc.world.node_tree; n=w.nodes; L=w.links.new; bg=n["Background"]; lp=n.new("ShaderNodeLightPath"); mi=n.new("ShaderNodeMix"); mi.data_type="RGBA"; mi.inputs[6].default_value=(.10,.0,.16,1); mi.inputs[7].default_value=(0,.0006,.77,1); R.sky=mi.inputs[7]; L(lp.outputs["Is Camera Ray"],mi.inputs[0]); L(mi.outputs[2],bg.inputs[0])
    R.red=R.lamp_material("red","#FF1A10",1.9,16,side=1); R.dot=R.ball("dot",.24,(0,0,0),R.red); R.camera((0,-DIST,0),(0,0,0),mm=MM); R.cam.data.clip_start=.05
    # the drawn head and hand stand in front of the cameras they were drawn for
    def card(name,file,d):
        p=bpy.data.materials.new(name); p.use_nodes=True; t=p.node_tree; n=t.nodes; n.clear(); L=t.links.new; im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(HERE/file)); im.image.alpha_mode="STRAIGHT"; em=n.new("ShaderNodeEmission"); L(im.outputs[0],em.inputs[0]); tr=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); lp=n.new("ShaderNodeLightPath"); mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L(im.outputs[1],mu.inputs[0]); L(lp.outputs["Is Camera Ray"],mu.inputs[1]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); o=n.new("ShaderNodeOutputMaterial"); L(mx.outputs[0],o.inputs[0]); p.cycles.emission_sampling="NONE"
        q=R.plane(name,(1,9/16),p); q.data.uv_layers.new(name="u"); q.data.uv_layers[0].data.foreach_set("uv",[0,0,1,0,1,1,0,1]); q.visible_shadow=False; q.visible_diffuse=False; q.visible_glossy=False; return q
    R.cards={k:card(f"card_{k}",f"../output-cards/{k}.png",0) for k in ("head_shut","head_open","hand_open","hand_shut","big_open","big_half","big_shut") if (HERE/f"../output-cards/{k}.png").exists()}
def pull(t):
    """The hand: a first tug with 73, then twice as hard as it can."""
    if t<9-LEAD: return 0.
    if t<10-LEAD: e=t-9+LEAD; return 1.75*out(e/.17,2.2)*(1-.85*ease((e-.24)/.5))-.56*ease((e-.78)/.2)
    if t<10.5-LEAD: return -.3+26.3*out((t-10+LEAD)/.46,2.3)
    return 26+33*out((t-10.5+LEAD)/.5,1.9)
def body(A,t):
    """The ribbon at beat t: points of the grid, place of the ball."""
    S,T,B,w=A.S,A.T,A.B,A.w; C=(T+B)/2; X=(T-B)/w[:,None]; F=ahead(A,t)
    if F<16:                                                            # SOMEONE flies straight out of the mouth; the first bend is only there once the ball has turned round
        o=np.searchsorted(S,9.4); g=C[o]-C[o-40]; g/=np.linalg.norm(g); h=ease((16-F)/3.2)*np.clip((S-S[o]+.8)/1.6,0,1); h=(h*h*(3-2*h))[:,None] if F<12.8 else (h*np.clip((S-S[o]+.8)/1.6,0,1))[:,None]; C=C*(1-h)+(C[o]+g*(S-S[o])[:,None])*h; X=X*(1-h)+X[o]*h; X/=np.linalg.norm(X,axis=1)[:,None]; w=w*(1-h[:,0])+w[o]*h[:,0]
    G=np.gradient(C,S,axis=0); G/=np.linalg.norm(G,axis=1)[:,None]; Q=np.cross(G,X); Q/=np.linalg.norm(Q,axis=1)[:,None]
    e=since(t); loose=ease((e-.06)/.62); twang=math.exp(-e/.16)*math.sin(e*24)
    if t<11: near=np.clip((F-S)/8.5,0,1); hang=np.sin(near*math.pi)*np.clip(S/2.5,0,1); C=C.copy(); C[:,2]+=hang*(.16*twang-.42*loose*(t<8.9))                         # it hangs between the mouth and the ball and is pulled straight again
    far=np.minimum(S,F); tap=np.clip((F-S)/((1.2-.45*loose)*np.maximum(np.interp(far,S,w),.3)),0,1); q=tap*tap*(3-2*tap); q=.06+.94*q if F<A.L else np.ones(N); q=np.where(S>=F,0,q)   # drawn together behind the ball
    wave=(.13*np.sin(S*1.15-t*2.1)+.07*np.sin(S*2.3-t*3.3+1))*(.25+1.35*loose)
    for h in HITS[:10]: k=t-h+LEAD; wave+=.42*np.exp(-((S-(F-.8-k*44))/1.25)**2)*(k>0)*math.exp(-max(k,0)*2.2)                              # every tug runs back along it to the mouth
    v=np.linspace(0,1,M)[None]; soft=.45+.85*loose; slant=S[:,None]+.55*w[:,None]*(v-.5); fold=.055*np.sin(slant*2.6-t*2.6)+.035*np.sin(slant*4.3+t*1.9+2)+.03*np.sin(S[:,None]*1.7-1.1*w[:,None]*v*2-t*3.1); fold=fold*soft   # creases that wander through the cloth, more of them when it is slack
    wave*=np.clip(S/2,0,1)*np.clip((F-S)/2.5,0,1)
    W0=np.maximum(w,.9+.55*np.clip(S/3,0,1)); pl=np.clip(1-(w*q)/W0,0,1); n=5.
    y=(v-.5)*(w*q)[:,None]; d=wave[:,None]+fold*(np.clip(w/1.6,0,1.6)*q)[:,None]+.05*w[:,None]*(1-(2*v-1)**2)*q[:,None]+(pl*np.minimum(w*q*.16,.12))[:,None]*np.sin(v*math.pi*2*n/2+1.)
    i=np.searchsorted(S,F); i=min(max(i,1),N-1); a=(F-S[i-1])/(S[i]-S[i-1]); end=C[i-1]*(1-a)+C[i]*a+0*Q[i]
    if t>=11:                                                           # the tail slips out of the mouth; then the ball comes back alone
        go=np.array([1,-.10,.06]); go/=np.linalg.norm(go); z=-1.6+26*(t-11)**1.25; u=np.clip(S,0,9)+z; C=np.array(world((258,234),0))+go*np.maximum(u,0)[:,None]; C[:,2]+=.10*np.sin(u*1.3-t*6)*np.clip(u/2,0,1); w0=1.45*np.clip(u/1.1,0,1)*np.clip((S+.25)/.8,0,1); w0[S>9]=0
        side=np.cross(go,[0,0,1.]); P=C[:,None]+np.array([0,0,1.])*((v-.5)*w0[:,None])[...,None]+side*((.16*np.sin(u*1.9-t*9)*np.clip(u,0,1))[:,None]+fold*1.3)[...,None]; return P.reshape(-1,3),back(t)
    D=pull(t)
    if D!=0:                                                            # the hand runs off with the end: the ribbon is pulled straight from there, back to the mouth
        way=np.array([1,0,-.09]); way/=np.linalg.norm(way); H=C[-1]+way*D; c=A.L-S; slack=np.linalg.norm(H-C,axis=1)-c; ok=np.where(slack[:-1]<=0)[0]; j=int(ok[-1]) if len(ok) else 0
        if D>0:
            sc=S[j]; p0=C[j] if len(ok) else H-(H-C[0])/np.linalg.norm(H-C[0])*A.L; l=(H-p0)/max(A.L-sc,.01); line=p0+l*(S-sc)[:,None]; h=np.clip((S-sc+1.6)/3.2,0,1) if len(ok) else np.ones(N); h=(h*h*(3-2*h))[:,None]; C=C*(1-h)+line*h; X=X*(1-h)+np.array([.04,0,1.])*h; X/=np.linalg.norm(X,axis=1)[:,None]; G=np.gradient(C,S,axis=0); G/=np.maximum(np.linalg.norm(G,axis=1),1e-6)[:,None]; Q=np.cross(G,X); Q/=np.maximum(np.linalg.norm(Q,axis=1),1e-6)[:,None]; d=d*(1-.6*h)
        else: e=np.clip((S-(A.L-9))/9,0,1)[:,None]; C=C+way*D*e*e
        end=C[-1]
    c=np.where((S>=F)[:,None],end[None],C); P=c[:,None]+X[:,None]*y[...,None]+Q[:,None]*(d*(S<F)[:,None])[...,None]; g=G[i]; return P.reshape(-1,3),end+g*.18
def back(t):
    """The ball comes out of the night, into the mouth and down the throat (pixels of the close picture)."""
    big=lambda x,y,d: (-5.95+(x-960)/1920*6.9*(4.6+d)/4.6,d,3.05+(540-y)/1920*6.9*(4.6+d)/4.6)
    if t<11.5: k=ease((t-11.2)/.3)*.5+.5*max(0,(t-11.2)/.3); a,b=np.array(big(2150,330,-1.6)),np.array(big(640,532,-.14)); return a+(b-a)*min(k,1)+np.array([0,0,.28])*4*min(k,1)*(1-min(k,1))
    keys=[(11.5,(640,532)),(11.6,(530,556)),(11.7,(400,620)),(11.8,(275,700)),(11.9,(175,800)),(12.,(112,905))]; return np.array(big(spline([(a,p[0]) for a,p in keys],t),spline([(a,p[1]) for a,p in keys],t),-.14))
first=lambda b:round((.413+(64+b)*60/135)*24)-693
CUTS=(first(11),)
# one flight: what is in the middle of the picture (x, depth, z), how wide the piece is that we see, from where (yaw: from the right, pitch: from above), tilt and lens
VIEWS=[(-9.,(-2.3,-.4,3.4),10.8,-5,-5,1.5,24),(0.,(-1.85,-.5,3.4),12.2,-9,-7,2.5,24),(1.,(-4.0,-1.2,.72),8.9,15,8,-4,24),(2.,(-1.35,-1.5,1.0),8.7,-15,-10,4,24),(3.,(2.1,-1.,.75),11.2,13,9,-3.5,24),
       (4.,(-5.0,-1.5,-2.95),11.2,13,-7,-3.5,24),(5.,(-.45,-1.9,-3.0),10.2,-14,9,3.5,24),(6.,(2.2,-1.5,-3.0),10.4,12,-7,-3,24),(7.,(0,0,0),19.2,0,0,0,60),(11.,(-5.95,0,3.05),6.9,0,0,0,24)]
def view(t):
    """It follows the ball like something heavy on a spring: there within a quarter of a beat, a little too far, then still. Every drum shakes it."""
    n=[i for i,v in enumerate(VIEWS) if (START(v[0]) if v[0]<11 else 11)<=t][-1]; v=VIEWS[n]; c,W,*r=v[1:]
    if -9<v[0]<11:
        e=t-START(v[0]); k=1-math.exp(-e/.105)*math.cos(e*11); c0,W0,*r0=VIEWS[n-1][1:]; big=min(k,1.) if v[0]==7 else k; W=W0*(W/W0)**big; m=lambda a,b:a+(b-a)*(big if v[0]==7 else k); c=tuple(m(a,b) for a,b in zip(c0,c)); r=[m(a,b) for a,b in zip(r0,r)]
    yaw,pitch,roll,mm=r; e=since(t); q=math.exp(-e/.11); W*=1-.035*q*(t>=7)*(t<11); a,b=math.radians(yaw),math.radians(pitch); d=W*mm/36
    if t>=11: d-=.25*math.exp(-max(0,t-11.5+LEAD)/.12)*(t>=11.5-LEAD)
    s=.0045*W*q; c=(c[0]+s*math.sin(e*41),c[1],c[2]+s*math.cos(e*37))
    return (c[0]+d*math.sin(a)*math.cos(b),c[1]-d*math.cos(a)*math.cos(b),c[2]+d*math.sin(b)),c,roll+.9*q*math.cos(e*33)*(t<11),mm
def cards(R,t,big):
    """Which drawing of the head and the hand is there, and where."""
    far=1-out((t-7.5)/.46,2.2) if t<8-LEAD else 0; go=pull(t) if t>=9-LEAD else 0
    on={"head_shut":not big and t<10.45,"head_open":not big and t>=10.45,"hand_open":7.5<t<8-LEAD,"hand_shut":8-LEAD<=t<11,"big_open":big and t<11.56,"big_half":big and 11.56<=t<11.66,"big_shut":big and t>=11.66}
    for k,q in R.cards.items():
        q.hide_render=not on[k]; s=(1,1,1); q.rotation_euler=(math.pi/2,0,0)
        if k.startswith("big"): q.location=(-5.95,-.06,3.05); w=6.9*4.54/4.6
        elif k.startswith("head"): q.location=(.16*max(0,go) if t<10-LEAD else .34*math.exp(-(t-10+LEAD)/.16)+.34*math.exp(-(t-10.5+LEAD)/.16)*(t>=10.5-LEAD),-.06,0); w=19.2*(DIST-.06)/DIST
        else: q.location=(far*6.5+go*.996,-.42,-far*1.6-go*.09); w=19.2*(DIST-.42)/DIST
        q.scale=(w,w,w)
        go_on=1 if k.startswith("hand") else -1; q.scale=(w*1.25,w*1.25,w*1.25); q.location=(q.location[0]+go_on*w/8,q.location[1],q.location[2]-go_on*w*9/16/8)      # the head is continued to the left and upwards, the arm to the right and downwards
def act(R,f):
    A=R.A; n=sum(f>=c for c in CUTS); t=beat(f); t=max(t,11.) if n else t; P,e=body(A,t); P2,_=body(A,beat(f+1) if n or f+1<CUTS[0] else 10.999); k=R.ribbon.data.shape_keys.key_blocks; k["Basis"].data.foreach_set("co",P.ravel()); k["next"].data.foreach_set("co",P2.ravel()); R.ribbon.data.update()
    R.dot.location=e; R.dot.scale=[.9 if t>11.5 else 1]*3; cards(R,t,n>0); at,to,roll,mm=view(t); R.cam.data.lens=mm; R.aim(at,to,roll=math.radians(roll))
    q=math.exp(-since(t)/.15); R.key.data.energy=6800*(.86+.62*q); R.sky.default_value=tuple(c*(.80+.55*q) for c in (0,.0006,.77))+(1,)        # the light beats with the tugs
