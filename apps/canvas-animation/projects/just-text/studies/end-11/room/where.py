"""Where the ball of a room is on the screen, worked out from the scene itself (for rooms with red floors, in which rooms.py cannot tell it from its own light):
blender -b --factory-startup -P where.py -- SCENE.py NAME FRAMES     writes x, y, r in 1920 x 1080 into ../ball-rooms.json"""
import bpy, importlib.util, json, math, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as see
HERE=Path(__file__).resolve().parent; scene,name,n=sys.argv[sys.argv.index("--")+1:]; BOOK=HERE.parent/"ball-rooms.json"
def module(file):
    sp=importlib.util.spec_from_file_location(Path(file).stem,file); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
room=module(HERE/"../../end-10/room/room.py"); mod=module(HERE/scene); R=room.Room(10,1); R.lin=room.lin; mod.build(R); got={}
for f in range(int(n)):
    mod.act(R,f+.25*(f+1 not in getattr(mod,"CUTS",()))); bpy.context.view_layer.update(); p=R.dot.matrix_world.translation; q=see(R.scene,R.cam,p); side=R.cam.matrix_world.to_3x3()@Vector((1,0,0)); r=see(R.scene,R.cam,p+side*R.dot.scale[0]*max(v.co.length for v in R.dot.data.vertices)); got[str(f)]=[round(q.x*1920,1),round((1-q.y)*1080,1),round(abs(r.x-q.x)*1920,1)]
book=json.loads(BOOK.read_text()); book[name]=got; BOOK.write_text(json.dumps(book).replace("}, ","},\n ")); print("PLACES",got)
