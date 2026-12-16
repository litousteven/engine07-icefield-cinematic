"""Blender 5.3.1 preflight check for the WEE-07 pipeline.

Verifies, in a throwaway factory-startup scene:
- EEVEE renders a still with a volume + emissive beam
- the Blender 5.3 compositor NodeGroup API (Glare/Bloom + Mist pass)
- animation -> H.264 MP4 output (requires media_type='VIDEO' first)
- loading a system CJK font for 3D text

Run:
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_preflight_check.py

All artifacts are written to the system temp directory, not the project.
"""

import os
import tempfile
import time

import bpy
from mathutils import Vector

OUT_DIR = os.path.join(tempfile.gettempdir(), 'wee_preflight')
os.makedirs(OUT_DIR, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.eevee.taa_render_samples = 16
scene.render.fps = 24

results = {}

# ---------------------------------------------------------------- color management
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    results['color_management'] = 'OK'
except Exception as exc:  # pragma: no cover - environment dependent
    results['color_management'] = f'ERR {exc}'

# ---------------------------------------------------------------- world + sun
world = scene.world or bpy.data.worlds.new('WEE_Preflight_World')
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.32, 0.38, 0.44, 1)
bg.inputs[1].default_value = 0.8

bpy.ops.object.light_add(type='SUN', location=(0, 0, 50))
bpy.context.object.data.energy = 2.5

# ---------------------------------------------------------------- ground
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
ground = bpy.context.object
mat = bpy.data.materials.new('WEE_Preflight_Snow')
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.62, 0.72, 0.80, 1)
bsdf.inputs['Roughness'].default_value = 0.8
ground.data.materials.append(mat)

# ---------------------------------------------------------------- emissive beam (animated)
bpy.ops.mesh.primitive_cylinder_add(radius=2.0, depth=80, location=(0, 0, 40))
beam = bpy.context.object
beam_mat = bpy.data.materials.new('WEE_Preflight_Beam')
beam_mat.use_nodes = True
nt = beam_mat.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
emission = nt.nodes.new('ShaderNodeEmission')
emission.inputs['Color'].default_value = (0.4, 0.85, 1.0, 1)
emission.inputs['Strength'].default_value = 30.0
nt.links.new(emission.outputs[0], out.inputs['Surface'])
beam.data.materials.append(beam_mat)
emission.inputs['Strength'].keyframe_insert('default_value', frame=1)
emission.inputs['Strength'].default_value = 8.0
emission.inputs['Strength'].keyframe_insert('default_value', frame=4)

# ---------------------------------------------------------------- volume (cheap smoke)
bpy.ops.mesh.primitive_cube_add(size=20, location=(6, 4, 8))
volume = bpy.context.object
vol_mat = bpy.data.materials.new('WEE_Preflight_Smoke')
vol_mat.use_nodes = True
vnt = vol_mat.node_tree
vnt.nodes.clear()
vout = vnt.nodes.new('ShaderNodeOutputMaterial')
vol = vnt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Density'].default_value = 0.05
vol.inputs['Color'].default_value = (0.7, 0.8, 0.9, 1)
vnt.links.new(vol.outputs[0], vout.inputs['Volume'])
volume.data.materials.append(vol_mat)

# ---------------------------------------------------------------- camera
bpy.ops.object.camera_add(location=(30, -45, 22))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 25)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

# ---------------------------------------------------------------- compositor NodeGroup
# Enable Mist BEFORE creating the Render Layers node so the output socket appears.
scene.view_layers[0].use_pass_mist = True
tree = bpy.data.node_groups.new('WEE_Preflight_Comp', 'CompositorNodeTree')
tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = tree.nodes.new('CompositorNodeRLayers')
glare = tree.nodes.new('CompositorNodeGlare')
for socket_name, value in (
    ('Type', 'Bloom'),
    ('Quality', 'High'),
    ('Threshold', 1.0),
    ('Strength', 0.5),
    ('Size', 0.6),
):
    glare.inputs[socket_name].default_value = value
gout = tree.nodes.new('NodeGroupOutput')
tree.links.new(rl.outputs['Image'], glare.inputs['Image'])
tree.links.new(glare.outputs['Image'], gout.inputs['Image'])
scene.compositing_node_group = tree
results['compositor'] = 'OK' if 'Mist' in [o.name for o in rl.outputs] else 'WARN no Mist output'
results['compositor_node_api'] = 'OK'

# ---------------------------------------------------------------- still render
scene.render.image_settings.media_type = 'IMAGE'
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT_DIR, 'preflight_frame.png')
scene.frame_set(1)
t0 = time.time()
bpy.ops.render.render(write_still=True)
results['still_render_sec'] = round(time.time() - t0, 2)
results['still_png'] = os.path.exists(scene.render.filepath) and os.path.getsize(scene.render.filepath) > 0

# ---------------------------------------------------------------- MP4 animation
scene.render.image_settings.media_type = 'VIDEO'
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.render.filepath = os.path.join(OUT_DIR, 'preflight_anim.mp4')
scene.frame_start, scene.frame_end = 1, 4
t0 = time.time()
bpy.ops.render.render(animation=True)
results['anim_render_sec'] = round(time.time() - t0, 2)
results['anim_mp4'] = os.path.exists(scene.render.filepath) and os.path.getsize(scene.render.filepath) > 0

# ---------------------------------------------------------------- CJK font
font_ok = False
for font_path in (
    '/System/Library/Fonts/Hiragino Sans GB.ttc',
    '/System/Library/Fonts/STHeiti Medium.ttc',
):
    try:
        font = bpy.data.fonts.load(font_path)
        curve = bpy.data.curves.new('WEE_Preflight_Text', 'FONT')
        curve.body = '行星发动机 07 UEG'
        curve.font = font
        obj = bpy.data.objects.new('WEE_Preflight_Text', curve)
        scene.collection.objects.link(obj)
        font_ok = True
        results['cjk_font'] = font_path
        break
    except Exception:
        continue
if not font_ok:
    results['cjk_font'] = 'ERR no usable CJK font'

print('WEE_PREFLIGHT_RESULTS', results)
for key, value in results.items():
    print(f'WEE_PREFLIGHT {key}: {value}')
print('WEE_PREFLIGHT_OUT_DIR', OUT_DIR)
