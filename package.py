import bpy as b,os
s=b.context.scene
s.name='01 • Icefield ignition'
project='../wandering-earth-engine/blender/wandering_earth_planetary_engine.blend'
with b.data.libraries.load(os.path.abspath(project),link=False) as (src,dst):
 dst.scenes=['Scene']
base=dst.scenes[0]
base.name='02 • WEE07 | A–G map archive'
base['source']='Original WEE-07 gameplay layout. Kept separate from cinematic geometry.'
b.context.window.scene=s
b.context.preferences.filepaths.save_version=0
for name in ['build.py','saucer.py','district.py','trim.py','grade.py','final.py','exr.py','sound.py','metal.py','render.py','audit.py']:
 text=b.data.texts.new(name);text.write(open(name).read())
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Icefield.blend'),compress=True)
