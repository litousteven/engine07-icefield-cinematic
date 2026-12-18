"""Render orthographic 3/4 probe silhouettes for camera fitting against blueprint main view."""
import os, sys, math, time
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from wee_common import clear_scene_keep_none, ensure_collections
from wee_blueprint_engine import build_blueprint_engine_only, H as BP_H
outdir = '/tmp/wee_blueprint/fit'; os.makedirs(outdir, exist_ok=True)
scene = clear_scene_keep_none(); C = ensure_collections()
mat = bpy.data.materials.new('Sil'); mat.use_nodes = True
build_blueprint_engine_only({'silhouette_test': mat}, C['WEE_10_Engine'])
scene.render.engine = 'BLENDER_EEVEE'; scene.render.resolution_x = 800; scene.render.resolution_y = 600; scene.render.resolution_percentage = 100
scene.render.film_transparent = True; scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'
try: scene.eevee.taa_render_samples = 4
except Exception: pass
scene.use_nodes = False
cam_d = bpy.data.cameras.new('FitCam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 320.0; cam_d.clip_end = 5000.0
cam = bpy.data.objects.new('FitCam', cam_d); scene.collection.objects.link(cam); scene.camera = cam
elevs = [6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 30, 35]
azs = [-20, -12, -6, 0, 6, 12, 20]
for el in elevs:
    for az in azs:
        e = math.radians(el); a = math.radians(-90 + az)
        tgt = Vector((0, 0, BP_H * 0.42))
        loc = tgt + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * 800.0
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(outdir, f'e{el:02d}_a{az:+03d}.png')
        bpy.ops.render.render(write_still=True)
print('FIT_DONE', flush=True)
