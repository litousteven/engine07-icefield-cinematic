"""Render the 8 required still previews from the final WEE-07 scene.

Run:
    /Applications/Blender.app/Contents/MacOS/Blender -b \
        blender/wandering_earth_planetary_engine.blend -P scripts/render_previews.py

Optional args after `--`:
    --samples 64 --res 1920x1080 --only overview,hero

Outputs (project root):
    preview_wee_overview.png
    preview_wee_hero_engine.png
    preview_wee_ground_checkpoint.png
    preview_wee_engine_base.png
    preview_wee_interior_control.png
    preview_wee_interior_pump.png
    preview_wee_service_hangar.png
    preview_wee_layout_top.png
"""

import argparse
import os
import sys
import time

import bpy


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_args():
    argv = sys.argv
    tail = argv[argv.index('--') + 1:] if '--' in argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--samples', type=int, default=64)
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--only', default='')
    return p.parse_args(tail)


def set_socket(tree, node_name, value):
    node = tree.nodes.get(node_name)
    if node is None:
        return
    try:
        node.inputs[1].default_value = value
    except Exception:
        try:
            node.inputs[0].default_value = value
        except Exception:
            pass


def main():
    args = parse_args()
    w, h = (int(x) for x in args.res.lower().split('x'))
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = 'IMAGE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.use_compositing = True
    scene.eevee.taa_render_samples = args.samples
    scene.eevee.use_raytracing = True
    scene.frame_set(1)
    # still renders should use the explicit scene.camera, not marker cameras
    saved_markers = []
    for m in scene.timeline_markers:
        saved_markers.append((m, m.camera))
        m.camera = None

    comp = bpy.data.node_groups.get('WEE_Compositor_Main')
    overlay = bpy.data.collections.get('WEE_95_LayoutOverlay')

    views = [
        ('overview', 'WEE_Camera_Overview', 'preview_wee_overview.png'),
        ('hero', 'WEE_Camera_HeroEngine', 'preview_wee_hero_engine.png'),
        ('ground', 'WEE_Camera_GroundCheckpoint', 'preview_wee_ground_checkpoint.png'),
        ('base', 'WEE_Camera_EngineBase', 'preview_wee_engine_base.png'),
        ('control', 'WEE_Camera_InteriorControl', 'preview_wee_interior_control.png'),
        ('pump', 'WEE_Camera_InteriorPump', 'preview_wee_interior_pump.png'),
        ('hangar', 'WEE_Camera_ServiceHangar', 'preview_wee_service_hangar.png'),
        ('layout', 'WEE_Camera_LayoutTop', 'preview_wee_layout_top.png'),
    ]
    only = set(x.strip() for x in args.only.split(',') if x.strip())

    for short, cam_name, filename in views:
        if only and short not in only:
            continue
        is_layout = (short == 'layout')
        # reset collection/object visibility for normal views
        if overlay is not None:
            overlay.hide_render = not is_layout
        hidden = []
        if is_layout:
            scene.view_settings.exposure = -0.35
            if comp is not None:
                set_socket(comp, 'WEE_Comp_MistStrength', 0.0)
            for ob in bpy.data.objects:
                if (ob.name.startswith('WEE_PFX_SnowEmitter') or
                        ob.name.startswith('WEE_FX_Beam') or
                        ob.name.startswith('WEE_FX_Steam') or
                        ob.name in ('WEE_Engine_TowerShaft', 'WEE_Engine_Head',
                                    'WEE_Engine_LowerCrown', 'WEE_Engine_CrownArms',
                                    'WEE_Engine_HeadArms',
                                    'WEE_Engine_Sign_ENGINE07', 'WEE_Engine_Sign_CN')):
                    hidden.append((ob, ob.hide_render))
                    ob.hide_render = True
        else:
            scene.view_settings.exposure = -0.12
            if comp is not None:
                set_socket(comp, 'WEE_Comp_MistStrength', 0.17)
            for ob in bpy.data.objects:
                if ob.name.startswith('WEE_PFX_SnowEmitter'):
                    pass
        scene.camera = bpy.data.objects[cam_name]
        scene.frame_set(1)
        scene.camera = bpy.data.objects[cam_name]
        out_path = os.path.join(ROOT, filename)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print('WEE_PREVIEW_RENDERED %s %.1fs -> %s' % (short, time.time() - t0, out_path))
        for ob, old in hidden:
            ob.hide_render = old

    for m, cam in saved_markers:
        m.camera = cam
    print('WEE_PREVIEWS_DONE')


if __name__ == '__main__':
    main()
