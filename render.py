import bpy as b
s=b.context.scene
s.view_layers[0].use_pass_z=True
r=s.render;r.image_settings.media_type='MULTI_LAYER_IMAGE';r.image_settings.exr_codec='NONE';r.image_settings.color_depth='32'
r.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=True
s.cycles.device='GPU'
