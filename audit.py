import bpy as b, math, json
p=b.data.filepath
from mathutils import Vector
eng=[o for o in b.context.scene.objects if o.type=='MESH' and o.name.startswith(('01','11','12')) and not o.get('distant')]
bb=[]
for o in eng:
 for c in o.bound_box:bb.append(o.matrix_world@Vector(c))
lo=[min(v[i] for v in bb) for i in range(3)]
hi=[max(v[i] for v in bb) for i in range(3)]
distant=[o for o in b.context.scene.objects if o.get('distant')]
groups={c.name:len(c.objects) for c in b.data.collections if len(c.objects)}
result={'blend':p,'hero_mesh_objects':[o.name for o in eng],
'hero_bounds_m':{'min':[round(x,3) for x in lo],'max':[round(x,3) for x in hi],
'diameter':round(max(hi[0]-lo[0],hi[1]-lo[1]),3),'height':round(hi[2]-lo[2],3)},
'distant_engine_mesh_parts':len(distant),'crown_matrix_vertices':sum(len(o.data.vertices) for o in b.data.objects if o.type=='MESH' and o.name.startswith('12') and not o.get('distant')),
'camera_count':sum(o.type=='CAMERA' for o in b.context.scene.objects),'camera_markers':[(x.frame,x.camera.name if x.camera else None) for x in b.context.scene.timeline_markers if x.camera],
'collections':groups,'resolution':[b.context.scene.render.resolution_x,b.context.scene.render.resolution_y,b.context.scene.render.resolution_percentage],
'frames':[b.context.scene.frame_start,b.context.scene.frame_end,b.context.scene.render.fps],'render_engine':b.context.scene.render.engine,'cycles_device':b.context.scene.cycles.device}
print(json.dumps(result,ensure_ascii=False,indent=2))
assert result['hero_bounds_m']['diameter']>100 and result['hero_bounds_m']['height']<55
assert result['distant_engine_mesh_parts']>=5
assert len(result['camera_markers'])==3
assert len([x for x in b.context.scene.objects if x.type=='MESH' and x.get('distant')])>5
import mathutils
from mathutils.bvhtree import BVHTree
body=next(o for o in eng if o.name.startswith('11'))
tree=BVHTree.FromObject(body,b.context.evaluated_depsgraph_get())
for i in range(8):
 angle=i*math.pi/4
 for lateral in (-1.5,0,1.5):
  for h in (1.25,2.3,3.9):
   ray=Vector((-math.sin(angle),math.cos(angle),0))
   orig=Vector((lateral*math.cos(angle),lateral*math.sin(angle),h))-ray*46
   assert tree.ray_cast(orig,ray,26)[0] is None,(i,lateral,h)
 angle+=math.pi/8
 for rad in (23,31,40,46):
  p=Vector((rad*math.sin(angle),-rad*math.cos(angle),25))
  assert tree.ray_cast(p,Vector((0,0,-1)),25)[0] is not None
print("PASS: 8 arm axes, 8 unobstructed bays, 72 approach rays, 32 load paths")
if len(b.data.scenes)>1:
 base=b.data.scenes['02 • WEE07 | A–G map archive']
 for name in ['WEE_Overlay_Target_'+x for x in 'ABCDEFG']+['WEE_Overlay_Route_'+x for x in ['Central','West','East']]+['WEE_C_PumpHall_ShellPumps','WEE_D_Bunker_Interior','WEE_F_Hangar_Shell']:
  assert base.objects.get(name),name
 assert not b.data.libraries
 print("PASS: map scene, A–G, 3 routes, C/D/F geometry and no linked Blender libraries")
