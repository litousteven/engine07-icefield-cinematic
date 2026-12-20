from pathlib import Path
import bpy as b
import sys
root=Path(__file__).resolve().parents[1]
b.ops.wm.open_mainfile(filepath=str(root/'scenes/realism.blend'))
s=b.context.scene
b.data.collections['62 Troposphere'].hide_render=True
s.world=b.data.worlds.new('Neutral')
s.world.color=(.17,.17,.17)
for o in s.objects:
    if o.type=='LIGHT' and o.name.startswith('Softbox'):
        o.hide_render=False;o.data.energy*=1.25
m=b.data.materials.new('Clay proof');m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.51,.51,.51,1)
p.inputs['Roughness'].default_value=.78
b.context.view_layer.material_override=m
s.cycles.samples=8;s.view_settings.look='AgX - Medium High Contrast'
for name,cam,w,h in [('summit','01 | Crosswind',1152,1584),('slope','02 | Western approach',1600,1000),('orbit','03 | Zenith',1800,1440),('bay','04 | Ice canyon',1080,1440)]:
    if '--' in sys.argv and name not in sys.argv:continue
    s.camera=b.data.objects[cam];s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(root/'renders/realism'/('clay_'+name+'.png'))
    b.ops.render.render(write_still=True)
