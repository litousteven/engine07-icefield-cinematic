"""Standalone look/review renders for the blueprint v3 engine (production materials & lighting).

Run: Blender -b --factory-startup -P scripts/preview_blueprint_engine.py -- --outdir /tmp/wee_bp_preview --samples 24 --res 1600x900
Writes hero / front / side / top / crown PNGs.
"""
import os, sys, math, time, argparse
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from wee_common import (clear_scene_keep_none, ensure_collections, Builder, obj_from_builder,
                        make_world_overcast, add_sun_light, add_point_light, make_camera)
from wee_materials import build_materials
from wee_blueprint_engine import build_blueprint_engine_only, H as BP_H

argv = sys.argv
tail = argv[argv.index('--') + 1:] if '--' in argv else []
ap = argparse.ArgumentParser(); ap.add_argument('--outdir', default='/tmp/wee_bp_preview'); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--res', default='1600x900'); ap.add_argument('--only', default=''); ap.add_argument('--save-blend', action='store_true')
args = ap.parse_args(tail)
os.makedirs(args.outdir, exist_ok=True)
rw, rh = (int(x) for x in args.res.split('x'))
scene = clear_scene_keep_none(); C = ensure_collections()
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = rw, rh, 100
scene.render.image_settings.media_type = 'IMAGE'; scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGB'
scene.eevee.taa_render_samples = args.samples
try: scene.eevee.use_raytracing = True
except Exception: pass
try:
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = -0.03
except Exception: pass
M = build_materials()
engine = C['WEE_10_Engine']
build_blueprint_engine_only(M, engine)
# snowfield ground
g = Builder(); g.cylinder((0, 0, -0.6), 900.0, 1.0, M['snow'], segments=96); obj_from_builder(g, 'WEE_BP_Ground', C['WEE_00_Terrain'])
# world & lights
world = make_world_overcast(scene)
try: world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
except Exception: pass
lighting = C['WEE_60_Lighting']
add_sun_light('WEE_BP_Sun', (-0.35, 0.5, -0.8), 3.2, '#f4f8fc', angle_deg=10.0, collection=lighting)
add_sun_light('WEE_BP_Fill', (0.55, -0.35, -0.75), 1.8, '#d8e8f4', angle_deg=25.0, collection=lighting)
add_point_light('WEE_BP_ReactorGlow', (0, 0, BP_H * 0.94), 180000.0, '#8fe8ff', radius=2.0, shadow=False, collection=lighting)
# cameras
cams = C['WEE_80_Cameras']
hero = make_camera('WEE_BP_Cam_Hero', (-78.0, -252.0, 108.0), (0.0, -2.0, 20.0), lens=29.0, collection=cams)
front = make_camera('WEE_BP_Cam_Front', (0.0, -520.0, BP_H * 0.5), (0.0, 0.0, BP_H * 0.5), lens=50.0, collection=cams, ortho=True, ortho_scale=300.0, clip_end=5000.0)
front.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
side = make_camera('WEE_BP_Cam_Side', (520.0, 0.0, BP_H * 0.5), (0.0, 0.0, BP_H * 0.5), lens=50.0, collection=cams, ortho=True, ortho_scale=300.0, clip_end=5000.0)
side.rotation_euler = (math.pi / 2.0, 0.0, math.pi / 2.0)
top = make_camera('WEE_BP_Cam_Top', (0.0, 0.0, 520.0), (0.0, 0.0, 0.0), lens=50.0, collection=cams, ortho=True, ortho_scale=300.0, clip_end=5000.0)
top.rotation_euler = (0.0, 0.0, 0.0)
from mathutils import Vector
_e = math.radians(18.0); _a = math.radians(-102.0); _tgt = Vector((0.0, 0.0, BP_H * 0.42))
_bp_main = make_camera('WEE_BP_Cam_MainBlueprint', (0.0, -800.0, 40.0), tuple(_tgt), lens=50.0, collection=cams, ortho=True, ortho_scale=335.0, clip_end=5000.0)
_bp_main.location = _tgt + Vector((math.cos(_e) * math.cos(_a), math.cos(_e) * math.sin(_a), math.sin(_e))) * 800.0
_bp_main.rotation_euler = (_tgt - _bp_main.location).to_track_quat('-Z', 'Y').to_euler()
_bp_main['bp_pixel_aspect_x'] = 1.0241; side['bp_pixel_aspect_x'] = 1.1474
crown = make_camera('WEE_BP_Cam_Crown', (42.0, -104.0, 70.0), (0.0, 0.0, 52.0), lens=43.0, collection=cams)
low = make_camera('WEE_BP_Cam_Low', (-62.0, -218.0, 3.2), (0.0, -2.0, 30.0), lens=28.0, collection=cams)
views = [('hero', hero, 'preview_bp_hero.png'), ('front', front, 'preview_bp_front.png'), ('side', side, 'preview_bp_side.png'),
         ('top', top, 'preview_bp_top.png'), ('crown', crown, 'preview_bp_crown.png'), ('low', low, 'preview_bp_low.png'), ('mainbp', _bp_main, 'preview_bp_main.png')]
if '--save-blend' in argv:
    scene.camera = hero
    scene.render.pixel_aspect_x = 1.0; scene.render.pixel_aspect_y = 1.0
    blend_path = os.path.join(HERE, '..', 'blender', 'wandering_earth_planetary_engine.blend')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path)); print('BP_BLEND_SAVED', os.path.abspath(blend_path), flush=True)
only = set(x for x in args.only.split(',') if x)
for key, cam, fn in views:
    if only and key not in only: continue
    scene.camera = cam
    scene.render.pixel_aspect_x = float(cam.get('bp_pixel_aspect_x', 1.0)); scene.render.pixel_aspect_y = 1.0
    scene.render.filepath = os.path.join(args.outdir, fn)
    t = time.time(); bpy.ops.render.render(write_still=True); print('BP_PREVIEW', key, round(time.time() - t, 1), flush=True)
