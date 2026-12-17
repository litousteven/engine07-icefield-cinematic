"""Build the complete WEE-07 snowstorm-daylight dynamic map scene.

Run (idempotent; rebuilds the whole scene from a clean factory state):

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        -P scripts/10_build_wee07.py

Saves:
    blender/wandering_earth_planetary_engine.blend

Everything is procedural bpy/bmesh geometry and procedural materials; no
reference images/videos are imported as textures or geometry.
"""

import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from wee_common import (  # noqa: E402
    ROOT, BLEND_PATH, clear_scene_keep_none, ensure_collections,
)
from wee_materials import build_materials  # noqa: E402
from wee_terrain import build_terrain  # noqa: E402
from wee_engine import build_engine  # noqa: E402
from wee_structures import build_structures  # noqa: E402
from wee_props import build_props_vehicles  # noqa: E402
from wee_vfx import build_vfx  # noqa: E402
from wee_anim import build_anim_cameras_overlay  # noqa: E402


def main():
    t0 = time.time()
    scene = clear_scene_keep_none()
    C = ensure_collections()
    C['WEE_90_Layout'].hide_render = True
    C['WEE_90_Layout'].hide_viewport = True
    C['WEE_95_LayoutOverlay'].hide_render = True

    # ---------------------------------------------------------------- scene settings
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.film_transparent = False
    scene.render.image_settings.media_type = 'IMAGE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = -0.12
    except Exception as exc:
        print('WEE_COLOR_MANAGEMENT_WARN', exc)
    try:
        scene.eevee.taa_render_samples = 32
    except Exception:
        pass
    scene.frame_start = 1
    scene.frame_end = 720
    scene.frame_set(1)

    # ---------------------------------------------------------------- build
    print('WEE_BUILD materials')
    M = build_materials()
    print('WEE_BUILD terrain')
    build_terrain(M, C)
    print('WEE_BUILD engine')
    build_engine(M, C)
    print('WEE_BUILD structures')
    build_structures(M, C)
    print('WEE_BUILD props/vehicles')
    build_props_vehicles(M, C)
    print('WEE_BUILD vfx/lighting')
    build_vfx(M, C)
    print('WEE_BUILD cameras/animation/overlay')
    cams, seq = build_anim_cameras_overlay(M, C)
    scene.camera = cams['WEE_Camera_Overview']

    # mark level defaults
    for ob in bpy.data.objects:
        if 'wee_level' not in ob:
            ob['wee_level'] = 0
    # hide overlay by default
    C['WEE_95_LayoutOverlay'].hide_render = True
    # scene metadata
    scene['wee_project'] = 'Wandering Earth — Earth Engine 07 / Icefield Maintenance Base'
    scene['wee_stage'] = 'v1.0 dynamic map'
    scene['wee_time_of_day'] = 'snowstorm daylight'
    scene['wee_engine_center'] = '0,0'
    scene['wee_engine_top_m'] = 620
    scene['wee_playfield_bounds_m'] = 'x:-280..280  y:-340..200'
    scene['wee_prefix'] = 'WEE_'
    scene['wee_anim_sequence'] = '1-720 @24fps (30s) camera-marker sequence'
    scene['wee_dynamic_outputs'] = 'preview_wee_dynamic_map.mp4; preview_wee_layout_dynamic.mp4'
    scene['wee_notes'] = ('Snowstorm daylight. All materials/geometry procedural. '
                          'Overlay collection WEE_95_LayoutOverlay is hidden by default; '
                          'enable only for tactical top-down renders.')

    # final stats
    tris = sum(len(o.data.loop_triangles) if hasattr(o.data, 'loop_triangles') else 0
               for o in bpy.data.objects if o.type == 'MESH')
    for o in bpy.data.objects:
        if o.type == 'MESH':
            try:
                o.data.calc_loop_triangles()
            except Exception:
                pass
    tris = sum(len(o.data.loop_triangles) for o in bpy.data.objects if o.type == 'MESH')
    print('WEE_BUILD_STATS objects=%d meshes=%d materials=%d lights=%d tris=%d' % (
        len(bpy.data.objects), sum(1 for o in bpy.data.objects if o.type == 'MESH'),
        len(bpy.data.materials), sum(1 for o in bpy.data.objects if o.type == 'LIGHT'), tris))
    print('WEE_BUILD_ELAPSED_SEC', round(time.time() - t0, 1))

    # remove unused external datablocks (fonts were converted to meshes)
    for font in list(bpy.data.fonts):
        try:
            bpy.data.fonts.remove(font)
        except Exception:
            pass
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)
    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print('WEE_SAVED', BLEND_PATH)


if __name__ == '__main__':
    main()
