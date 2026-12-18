"""Blender part: build blueprint v3 engine alone and render orthographic alpha silhouettes.

Usage: Blender -b --factory-startup -P scripts/render_blueprint_silhouettes.py -- [outdir]
Writes <outdir>/render_front.png, render_side.png, render_top.png (RGBA alpha = silhouette).
"""
import os, sys, math, time
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from wee_common import clear_scene_keep_none, ensure_collections
from wee_blueprint_engine import build_blueprint_engine_only, H as BP_H

outdir = '/tmp/wee_blueprint'
argv = sys.argv
if '--' in argv:
    tail = argv[argv.index('--') + 1:]
    if tail: outdir = tail[0]
os.makedirs(outdir, exist_ok=True)

scene = clear_scene_keep_none()
C = ensure_collections()
mat = bpy.data.materials.new('WEE_BP_SilhouetteTest'); mat.use_nodes = True
build_blueprint_engine_only({'silhouette_test': mat}, C['WEE_10_Engine'])

# render settings: fast EEVEE transparent alpha
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.media_type = 'IMAGE'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
try: scene.eevee.taa_render_samples = 8
except Exception: pass
try:
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
except Exception: pass
scene.view_settings.exposure = 0.0
# no compositing -> clean alpha
scene.use_nodes = False

cam_data = bpy.data.cameras.new('BPTestCam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 310.0; cam_data.clip_end = 5000.0
cam = bpy.data.objects.new('BPTestCam', cam_data); scene.collection.objects.link(cam); scene.camera = cam
from mathutils import Vector
# Per-view camera calibration to the blueprint drawing frames:
#   front  actual ortho projection (H/W .2387 vs blueprint panel .2330) -> raw IoU .935
#   side   blueprint side panel is drawn 14.7% taller relative to its width (H/W .2739)
#          than front/spec, so the side camera uses matched vertical pixel aspect 1.147
#   top    actual ortho projection (square silhouette) -> raw IoU .972
#   main   3/4 orthographic probe: elevation 18 deg, azimuth -102 deg (south arm offset -12 deg)
#          matched pixel aspect 1.024 to blueprint main-view frame (H/W .4329)
views = {
    'front': {'loc': (0.0, -500.0, BP_H * 0.5), 'rot': (math.pi / 2.0, 0.0, 0.0), 'pix_y': 1.0, 'scale': 310.0},
    'side':  {'loc': (500.0, 0.0, BP_H * 0.5), 'rot': (math.pi / 2.0, 0.0, math.pi / 2.0), 'pix_y': 1.0, 'pix_x': 1.1474, 'scale': 310.0},
    'top':   {'loc': (0.0, 0.0, 500.0), 'rot': (0.0, 0.0, 0.0), 'pix_y': 1.0, 'scale': 310.0},
}
for name, v in views.items():
    scene.render.pixel_aspect_y = v['pix_y']; scene.render.pixel_aspect_x = v.get('pix_x', 1.0); cam_data.ortho_scale = v['scale']
    cam.location = v['loc']; cam.rotation_euler = v['rot']
    scene.render.filepath = os.path.join(outdir, f'render_{name}.png')
    t = time.time(); bpy.ops.render.render(write_still=True)
    print('BP_SILHOUETTE_RENDERED', name, round(time.time() - t, 2), flush=True)
# 3/4 main view: elevation 18 deg, azimuth -102 deg
scene.render.pixel_aspect_x = 1.0; scene.render.pixel_aspect_y = 1.0; scene.render.pixel_aspect_x = 1.0241; cam_data.ortho_scale = 335.0
e = math.radians(18.0); a = math.radians(-102.0)
tgt = Vector((0.0, 0.0, BP_H * 0.42))
loc = tgt + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * 800.0
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(outdir, 'render_main.png')
t = time.time(); bpy.ops.render.render(write_still=True)
print('BP_SILHOUETTE_RENDERED main', round(time.time() - t, 2), flush=True)
if '--save-blend' in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, '..', 'blender', 'blueprint_engine_test.blend'))
