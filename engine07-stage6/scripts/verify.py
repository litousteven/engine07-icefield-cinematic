from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
for file in ['clay','cinematic']:
    bpy.ops.wm.open_mainfile(filepath=str(root/'scenes'/(file+'.blend')))
    s=bpy.context.scene
    paths=bpy.utils.blend_paths(absolute=True,packed=False)
    assert not [p for p in paths if p and not Path(p).exists()]
    assert Path(bpy.path.abspath(s.render.filepath)).resolve().parent==root/'renders'
    assert len(bpy.data.collections['63 Cinematic cameras'].objects)==5
    assert len([c for c in bpy.data.collections if c.name.startswith('30 Arm')])==7
    assert bool(bpy.context.view_layer.material_override)==(file=='clay')
    print(file, len(s.objects),'objects',len(bpy.data.collections),'collections',s.render.filepath)
    for c in bpy.data.collections:
        if c.name[:2] in ['60','61','62','63']:print(c.name,len(c.objects))
    print('Paths and collections OK')

from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(root/'scenes/realism.blend'))
s=bpy.context.scene
assert not [p for p in bpy.utils.blend_paths(absolute=True,packed=False) if p and not Path(p).exists()]
assert Path(bpy.path.abspath(s.render.filepath)).resolve().parent==root/'renders/realism'
assert len(bpy.data.collections['63 Survey cameras'].objects)==4
assert len([c for c in bpy.data.collections if c.name.startswith('30 Arm')])==7
master=bpy.data.objects['Engine | 30 km x 11 km']
points=[ob.matrix_world@Vector(pt) for ob in master.children for pt in ob.bound_box]
for axis,expected in enumerate((30000,30000,11000)):
    extent=(max(p[axis] for p in points)-min(p[axis] for p in points))*s.unit_settings.scale_length
    print('XYZ'[axis],round(extent,3),'m')
    assert abs(extent-expected)<2
print('realism',len(master.children),'engine meshes',len(s.objects),'objects')
print('Camera and scale checks OK')
