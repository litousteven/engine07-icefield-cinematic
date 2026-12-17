"""Render WEE-07 animation frames as a resumable PNG sequence.

Usage:
    Blender -b blender/wandering_earth_planetary_engine.blend \
        -P scripts/render_animation.py -- --mode main --frames-dir /tmp/wee_frames_main

Use scripts/encode_video.py (uv + PyAV) afterwards to encode H.264 MP4.

Main sequence: frames 1-720 (30 s @24 fps), 7 shots, camera switched by
timeline markers.  Layout sequence: frames 1-288 (12 s @24 fps), animated
tactical top view.  Existing PNG frames are skipped (resume-friendly).
"""

import argparse
import os
import sys
import time

import bpy


def parse_args():
    argv = sys.argv
    tail = argv[argv.index('--') + 1:] if '--' in argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['main', 'layout'], default='main')
    p.add_argument('--frames-dir', default='')
    p.add_argument('--start', type=int, default=1)
    p.add_argument('--end', type=int, default=0)
    p.add_argument('--samples', type=int, default=16)
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--force', action='store_true')
    return p.parse_args(tail)


def set_socket(tree, node_name, value):
    node = tree.nodes.get(node_name)
    if node is None:
        return
    try:
        node.inputs[1].default_value = value
    except Exception:
        pass


def active_camera_for(frame, markers):
    cam = None
    for mf, mobj in markers:
        if mf <= frame:
            cam = mobj
    return cam


def main():
    args = parse_args()
    w, h = (int(x) for x in args.res.lower().split('x'))
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.media_type = 'IMAGE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.use_compositing = True
    scene.eevee.taa_render_samples = args.samples
    scene.eevee.use_raytracing = True

    comp = bpy.data.node_groups.get('WEE_Compositor_Main')
    overlay = bpy.data.collections.get('WEE_95_LayoutOverlay')
    is_layout = args.mode == 'layout'
    frames_dir = args.frames_dir or (f'/tmp/wee_frames_{args.mode}')
    os.makedirs(frames_dir, exist_ok=True)
    end = args.end or (288 if is_layout else 720)
    start = args.start

    markers = []
    if is_layout:
        overlay.hide_render = False
        scene.view_settings.exposure = -0.30
        if comp is not None:
            set_socket(comp, 'WEE_Comp_MistStrength', 0.0)
        for m in scene.timeline_markers:
            m.camera = None
        for ob in bpy.data.objects:
            if (ob.name.startswith('WEE_PFX_SnowEmitter') or
                    ob.name.startswith('WEE_FX_Beam') or
                    ob.name in ('WEE_Engine_TowerShaft', 'WEE_Engine_Head',
                                'WEE_Engine_LowerCrown', 'WEE_Engine_CrownArms',
                                'WEE_Engine_HeadArms',
                                'WEE_Engine_Sign_ENGINE07', 'WEE_Engine_Sign_CN')):
                ob.hide_render = True
            # keep steam + beams so the map still pulses
        scene.camera = bpy.data.objects['WEE_Camera_LayoutTop']
    else:
        overlay.hide_render = True
        scene.view_settings.exposure = -0.12
        if comp is not None:
            set_socket(comp, 'WEE_Comp_MistStrength', 0.17)
        for ob in bpy.data.objects:
            if ob.name.startswith('WEE_PFX_SnowEmitter'):
                ob.hide_render = False
        for m in scene.timeline_markers:
            if m.camera is not None:
                markers.append((m.frame, m.camera))
        markers.sort(key=lambda x: x[0])

    # pre-roll particle simulation from the start of the scene
    t_all = time.time()
    for frame in range(1, end + 1):
        scene.frame_set(frame)
        if frame < start:
            continue
        out = os.path.join(frames_dir, f'wee_{frame:04d}.png')
        if os.path.exists(out) and not args.force:
            continue
        if is_layout:
            scene.camera = bpy.data.objects['WEE_Camera_LayoutTop']
        else:
            cam = active_camera_for(frame, markers)
            if cam is not None:
                scene.camera = cam
        scene.frame_set(frame)
        if not is_layout:
            cam = active_camera_for(frame, markers)
            if cam is not None:
                scene.camera = cam
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        if frame % 10 == 0 or frame == 1 or frame == end:
            print('WEE_FRAME %s %d/%d %.2fs elapsed=%.0fs cam=%s' % (
                args.mode, frame, end, time.time() - t0, time.time() - t_all,
                scene.camera.name), flush=True)
    print('WEE_ANIMATION_DONE', args.mode, start, end, frames_dir, flush=True)


if __name__ == '__main__':
    main()
