"""Blender stage: letters as lamps in a black room. blender -b --factory-startup -P room.py -- SCENE.py OUTDIR FRAMES [percentage] [samples]"""
import bpy, json, math, sys, time, importlib.util
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:]

def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)

class Room:
    def __init__(s, pct=50, samples=48):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=s.scene=bpy.context.scene
        sc.render.engine="CYCLES"
        p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="METAL"; p.get_devices()
        for d in p.devices: d.use=d.type=="METAL"
        sc.cycles.device="GPU"; sc.cycles.samples=samples; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.02
        sc.cycles.use_denoising=True; sc.cycles.denoiser="OPENIMAGEDENOISE"; sc.cycles.denoising_use_gpu=True
        sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=4; sc.cycles.sample_clamp_indirect=6
        sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
        sc.render.use_persistent_data=True
        sc.render.resolution_x=2560; sc.render.resolution_y=1440; sc.render.resolution_percentage=pct
        sc.render.image_settings.file_format="OPEN_EXR"; sc.render.image_settings.color_depth="16"; sc.render.image_settings.exr_codec="DWAA"
        sc.view_settings.view_transform="Standard"
        w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0,0,0,1)
        s.col=sc.collection
    def add(s, ob): s.col.objects.link(ob); return ob
    def camera(s, at, to, mm=40, focus=None, fstop=2.8):
        c=bpy.data.cameras.new("cam"); c.lens=mm; ob=s.add(bpy.data.objects.new("cam",c)); s.scene.camera=ob; s.cam=ob; s.aim(at,to)
        if focus is not None: c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=fstop
        return ob
    def aim(s, at, to, roll=0):
        v=Vector(to)-Vector(at); q=v.to_track_quat("-Z","Y"); s.cam.location=at; e=q.to_matrix().to_4x4()
        from mathutils import Matrix
        s.cam.rotation_euler=(e@Matrix.Rotation(roll,4,"Z")).to_euler()
    def lamp_material(s, name, colour, seen=1., gives=5., core=None, side=.4, edge=.12):
        """A letter of coloured glass with the light inside. seen: how bright the camera (and a mirror) finds it, gives: how much light it throws into the room;
        core: a softly brighter middle of the strokes from an image laid over the letter (see trace.py)."""
        m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes; n.clear(); L=t.links.new
        out=n.new("ShaderNodeOutputMaterial"); em=n.new("ShaderNodeEmission"); em.name="lamp"; em.inputs[0].default_value=(*lin(colour),1)
        lp=n.new("ShaderNodeLightPath"); on=n.new("ShaderNodeValue"); on.name="on"; on.outputs[0].default_value=1
        geo=n.new("ShaderNodeNewGeometry"); tc=n.new("ShaderNodeTexCoord"); sep=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Normal"],sep.inputs[0])
        ab=n.new("ShaderNodeMath"); ab.operation="ABSOLUTE"; L(sep.outputs[2],ab.inputs[0])            # 1 on the flat front, 0 on the flanks
        fr=n.new("ShaderNodeMapRange"); fr.inputs["From Min"].default_value=.3; fr.inputs["From Max"].default_value=1; fr.inputs["To Min"].default_value=side; fr.inputs["To Max"].default_value=1; L(ab.outputs[0],fr.inputs["Value"])
        cam=n.new("ShaderNodeMath"); cam.operation="MAXIMUM"; L(lp.outputs["Is Camera Ray"],cam.inputs[0]); L(lp.outputs["Is Glossy Ray"],cam.inputs[1])
        mix=n.new("ShaderNodeMapRange"); mix.inputs["To Min"].default_value=gives; mix.inputs["To Max"].default_value=seen; L(cam.outputs[0],mix.inputs["Value"])
        k=n.new("ShaderNodeMath"); k.operation="MULTIPLY"; L(mix.outputs[0],k.inputs[0]); L(fr.outputs[0],k.inputs[1])
        k2=n.new("ShaderNodeMath"); k2.operation="MULTIPLY"; L(k.outputs[0],k2.inputs[0]); L(on.outputs[0],k2.inputs[1]); L(k2.outputs[0],em.inputs[1])
        g=n.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.06; g.inputs["Color"].default_value=(edge,edge,edge,1); fz=n.new("ShaderNodeFresnel"); fz.inputs[0].default_value=1.5
        tr=n.new("ShaderNodeBsdfDiffuse"); tr.inputs[0].default_value=(.004,.004,.005,1); mx=n.new("ShaderNodeMixShader"); L(fz.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); g.inputs["Color"].default_value=(.8,.8,.8,1); L(g.outputs[0],mx.inputs[2])
        add=n.new("ShaderNodeAddShader"); L(em.outputs[0],add.inputs[0]); L(mx.outputs[0],add.inputs[1]); L(add.outputs[0],out.inputs[0])
        return m
    def ramp(s, m, stops, axis=0, lo=0., hi=1., space="Object", flip=False, front=True):
        """Colour of a lamp that changes along an axis of its object; with front=True it is also switched on along that axis up to m['front'], in the same units."""
        t=m.node_tree; n=t.nodes; L=t.links.new; em=n["lamp"]; tc=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); L(tc.outputs[space],sp.inputs[0]); along=sp.outputs[axis]
        if flip: mi=n.new("ShaderNodeMath"); mi.operation="MULTIPLY"; mi.inputs[1].default_value=-1; L(along,mi.inputs[0]); along=mi.outputs[0]
        mr=n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=lo; mr.inputs["From Max"].default_value=hi; L(along,mr.inputs["Value"])
        cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp; e.interpolation="B_SPLINE"
        while len(e.elements)<len(stops): e.elements.new(.5)
        for el,(p,c) in zip(e.elements,stops): el.position=p; el.color=(*lin(c),1)
        L(mr.outputs[0],cr.inputs[0]); L(cr.outputs[0],em.inputs[0])
        if front: s.front(m,along)
    def front(s, m, when):
        """Switches a lamp on where `when` is smaller than m['front'], with a soft edge ('soft') and a brighter head of light behind it ('head', as long as 'tail')."""
        t=m.node_tree; n=t.nodes; L=t.links.new; em=n["lamp"]
        def val(name,v): o=n.new("ShaderNodeValue"); o.name=name; o.outputs[0].default_value=v; return o.outputs[0]
        def math_(op,*a):
            o=n.new("ShaderNodeMath"); o.operation=op
            for i,v in enumerate(a):
                if isinstance(v,(int,float)): o.inputs[i].default_value=v
                else: L(v,o.inputs[i])
            return o
        d=math_("SUBTRACT",val("front",1e6),when).outputs[0]; q=math_("DIVIDE",d,val("soft",.25)); q.use_clamp=True
        h=math_("SUBTRACT",1,math_("DIVIDE",d,val("tail",1.1)).outputs[0]); h.use_clamp=True
        k=math_("MULTIPLY_ADD",math_("POWER",h.outputs[0],2.5).outputs[0],val("head",0),1).outputs[0]
        a=math_("SUBTRACT",val("again",-1e6),when).outputs[0]; b=math_("SUBTRACT",1,math_("DIVIDE",math_("ABSOLUTE",math_("SUBTRACT",a,.9).outputs[0]).outputs[0],.9).outputs[0]); b.use_clamp=True      # a second wave of light that runs through what is already lit
        k=math_("MULTIPLY_ADD",math_("POWER",b.outputs[0],1.6).outputs[0],1.5,k).outputs[0]
        old=em.inputs[1].links[0].from_socket; L(math_("MULTIPLY",old,math_("MULTIPLY",q.outputs[0],k).outputs[0]).outputs[0],em.inputs[1])
    def flow(s, m, picture, longest, place, scale):
        """The light runs along the strokes: picture from flow.py (2560x1440 pixels of the drawing), longest way in units, place(x,y) of object to pixels as (ax,bx,ay,by): px=ax*x+bx, py=ay*y+by."""
        t=m.node_tree; n=t.nodes; L=t.links.new; tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); ax,bx,ay,by=place
        mp.inputs["Scale"].default_value=(ax/2560,-ay/1440,0); mp.inputs["Location"].default_value=(bx/2560,1-by/1440,0); L(tc.outputs["Object"],mp.inputs[0])
        im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(str(picture)); im.image.colorspace_settings.name="Non-Color"; im.extension="EXTEND"; L(mp.outputs[0],im.inputs[0])
        k=n.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=longest; L(im.outputs[0],k.inputs[0]); s.front(m,k.outputs[0])
    def value(s, m, name, v): m.node_tree.nodes[name].outputs[0].default_value=v
    def glow(s, m, on, colour=None):
        m.node_tree.nodes["on"].outputs[0].default_value=on
        if colour: m.node_tree.nodes["lamp"].inputs[0].default_value=(*lin(colour),1)
    def area(s, name, size, power, colour, at, to, spread=180):
        l=bpy.data.lights.new(name,"AREA"); l.spread=math.radians(spread); l.shape="RECTANGLE"; l.size,l.size_y=size; l.energy=power; l.color=lin(colour); ob=s.add(bpy.data.objects.new(name,l)); ob.location=at
        ob.rotation_euler=(Vector(to)-Vector(at)).to_track_quat("-Z","Y").to_euler(); return ob
    def bulb(s, name, r, power, colour, at):
        l=bpy.data.lights.new(name,"POINT"); l.shadow_soft_size=r; l.energy=power; l.color=lin(colour); ob=s.add(bpy.data.objects.new(name,l)); ob.location=at; return ob
    def only(s, lamp, lit=None, blocked_by=None):
        """A lamp that lights only some things, or is held back only by some things."""
        for what,obs in (("receiver_collection",lit),("blocker_collection",blocked_by)):
            if obs is None: continue
            c=bpy.data.collections.new(lamp.name+what)
            for o in obs: c.objects.link(o)
            setattr(lamp.light_linking,what,c)
    def shadow_only(s, ob): ob.visible_camera=False; ob.visible_glossy=False; ob.visible_diffuse=False; return ob
    def principled(s, name, colour="#000000", rough=.3, metal=0., coat=0., spec=.5, bump=0., scale=3., rough_noise=0.):
        m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(*lin(colour),1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
        b.inputs["Coat Weight"].default_value=coat; b.inputs["Specular IOR Level"].default_value=spec
        if bump or rough_noise:
            co=t.nodes.new("ShaderNodeTexCoord"); no=t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=scale; no.inputs["Detail"].default_value=6; t.links.new(co.outputs["Object"],no.inputs["Vector"])
            if bump:
                bu=t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=bump; bu.inputs["Distance"].default_value=.02; t.links.new(no.outputs[0],bu.inputs["Height"]); t.links.new(bu.outputs[0],b.inputs["Normal"])
            if rough_noise:
                mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=max(rough-rough_noise,.01); mr.inputs["To Max"].default_value=rough+rough_noise; t.links.new(no.outputs[0],mr.inputs["Value"]); t.links.new(mr.outputs[0],b.inputs["Roughness"])
        return m
    def outline(s, name, rings, mat, place=lambda x,y:(x,y), depth=.15, bevel=.01):
        """A flat shape with holes, standing upright in the xz plane at y=0, as thick as depth."""
        c=bpy.data.curves.new(name,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=depth/2; c.bevel_depth=bevel; c.bevel_resolution=3; c.offset=-bevel
        for r in rings:
            sp=c.splines.new("POLY"); sp.points.add(len(r)-1)
            for q,(x,y) in zip(sp.points,r):
                a,b=place(x,y); q.co=(a,b,0,1)
            sp.use_cyclic_u=True
        c.materials.append(mat); ob=s.add(bpy.data.objects.new(name,c)); ob.rotation_euler=(math.pi/2,0,0); return ob
    def plane(s, name, size, mat, at=(0,0,0), rot=(0,0,0)):
        me=bpy.data.meshes.new(name); a,b=size[0]/2,size[1]/2
        me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); me.materials.append(mat); ob=s.add(bpy.data.objects.new(name,me)); ob.location=at; ob.rotation_euler=rot; return ob
    def lathe(s, name, profile, mat, seg=128, smooth=True, round_=0):
        """Turned body round the x axis; profile: (x, radius) points."""
        v=[];f=[]
        if round_:
            for _ in range(round_):                                   # Chaikin: cuts the corners of the profile
                q=[profile[0]]
                for a,b in zip(profile,profile[1:]): q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
                profile=q+[profile[-1]]
        for x,r in profile:
            for k in range(seg): a=2*math.pi*k/seg; v.append((x,r*math.cos(a),r*math.sin(a)))
        for i in range(len(profile)-1):
            for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
        me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mat)
        for p in me.polygons: p.use_smooth=smooth
        return s.add(bpy.data.objects.new(name,me))
    def tube(s, name, pts, radius, mat):
        c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=radius; c.bevel_resolution=8; c.resolution_u=24
        sp=c.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
        for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type="AUTO"
        c.materials.append(mat); return s.add(bpy.data.objects.new(name,c))
    def disc(s, name, mat, seg=96):
        """A flat round lamp, radius 1. Turned like the camera it is a true circle in every picture, also close to the edge of a wide lens."""
        me=bpy.data.meshes.new(name); me.from_pydata([(math.cos(2*math.pi*k/seg),math.sin(2*math.pi*k/seg),0) for k in range(seg)],[],[tuple(range(seg))]); me.materials.append(mat); return s.add(bpy.data.objects.new(name,me))
    def ball(s, name, r, at, mat):
        import bmesh
        me=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=64,v_segments=32,radius=r); b.to_mesh(me); b.free(); me.materials.append(mat)
        for p in me.polygons: p.use_smooth=True
        ob=s.add(bpy.data.objects.new(name,me)); ob.location=at; return ob

def moving(R): return [o for o in R.scene.objects if not (o.type=="MESH" and o.name.startswith(("floor","wall")))]
def places(R): return {o.name:(o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for o in moving(R)}
def shoot(R, mod, f, path, blur=.5):
    """One picture. Objects that move within the frame are blurred, except over a cut of the scene (mod.CUTS); mod.SHARP: {name: share of its way that is seen} for things that should stay clearer."""
    cut=any(f<c<=f+1 for c in getattr(mod,"CUTS",())); then={}
    if blur and not cut: mod.act(R,f+1); then=places(R)
    mod.act(R,f); now=places(R); moved=[k for k in then if any((a-b).length>1e-5 if hasattr(a-b,"length") else 0 for a,b in ((then[k][0],now[k][0]),(then[k][2],now[k][2]))) or any(abs(x-y)>1e-5 for x,y in zip(then[k][1],now[k][1]))] if then else []
    for k,v in getattr(mod,"SHARP",{}).items():
        if k in moved: then[k]=(now[k][0].lerp(then[k][0],v),then[k][1],now[k][2].lerp(then[k][2],v))
    R.scene.render.use_motion_blur=bool(moved); R.scene.render.motion_blur_shutter=blur; R.scene.render.motion_blur_position="START"
    for k in moved:
        o=bpy.data.objects[k]
        for fr,d in ((0,now),(1,then)):
            o.location,o.rotation_euler,o.scale=d[k]
            for c in ("location","rotation_euler","scale"): o.keyframe_insert(c,frame=fr)
    if moved: R.scene.frame_set(0)
    R.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
    for k in moved: bpy.data.objects[k].animation_data_clear()
if __name__=="__main__":
    scene,out,frames=argv[:3]; pct=int(argv[3]) if len(argv)>3 else 50; smp=int(argv[4]) if len(argv)>4 else 48; off=float(argv[5]) if len(argv)>5 else 0.
    sp=importlib.util.spec_from_file_location("scene",scene); mod=importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    R=Room(pct,smp); R.lin=lin; mod.build(R); Path(out).mkdir(parents=True,exist_ok=True); bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
    fr=[]
    for a in frames.split(","):
        if "-" in a: x,y=a.split("-"); y,*st=y.split(":"); fr+=range(int(x),int(y)+1,int(st[0]) if st else 1)
        else: fr.append(int(a))
    for f in fr:
        t=time.time(); shoot(R,mod,f+off,f"{out}/{f:05d}.exr",getattr(mod,"BLUR",.4)); print("FRAME",f,round(time.time()-t,2),flush=True)
