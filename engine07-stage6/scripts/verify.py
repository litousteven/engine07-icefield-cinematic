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
