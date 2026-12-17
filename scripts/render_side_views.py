"""Render explicit side silhouette / review cameras of the engine.

Run:
    Blender -b blender/wandering_earth_planetary_engine.blend -P scripts/render_side_views.py -- --samples 32
Outputs: preview_wee_side_profile.png, preview_wee_side_ground.png, preview_wee_three_quarter.png
"""
import argparse, os, sys, time
import bpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse_args():
    argv = sys.argv
    tail = argv[argv.index('--') + 1:] if '--' in argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--samples', type=int, default=32)
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--only', default='')
    return p.parse_args(tail)

def main():
    args = parse_args()
    w, h = (int(x) for x in args.res.lower().split('x'))
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.use_compositing = True
    s.eevee.taa_render_samples = args.samples
    s.eevee.use_raytracing = True
    for m in s.timeline_markers:
        m.camera = None
    bpy.data.collections['WEE_95_LayoutOverlay'].hide_render = True
    comp = bpy.data.node_groups.get('WEE_Compositor_Main')
    node = comp.nodes.get('WEE_Comp_MistStrength') if comp else None
    if node is not None:
        node.inputs[1].default_value = 0.15
    s.view_settings.exposure = -0.12
    views = [('WEE_Camera_SideProfile', 'preview_wee_side_profile.png'),
             ('WEE_Camera_SideGround', 'preview_wee_side_ground.png'),
             ('WEE_Camera_ThreeQuarter', 'preview_wee_three_quarter.png')]
    only = set(x.strip() for x in args.only.split(',') if x.strip())
    for cam_name, fn in views:
        key = fn.replace('preview_wee_', '').replace('.png', '')
        if only and key not in only:
            continue
        s.camera = bpy.data.objects[cam_name]
        s.frame_set(1)
        s.camera = bpy.data.objects[cam_name]
        s.render.filepath = os.path.join(ROOT, fn)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('WEE_SIDE_RENDERED', cam_name, fn, round(time.time() - t, 1), flush=True)

if __name__ == '__main__':
    main()
