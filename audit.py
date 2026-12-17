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
