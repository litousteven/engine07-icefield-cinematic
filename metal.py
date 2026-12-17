import bpy as b
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL'
p.refresh_devices()
for d in p.devices:
 d.use=d.type=='METAL'
 print('Device:',d.name,d.type,d.use,flush=True)
assert any(d.use for d in p.devices)
s=b.context.scene;s.cycles.device='GPU';s.render.engine='CYCLES'
