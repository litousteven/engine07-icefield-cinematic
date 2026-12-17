"""Cameras, tactical overlay, keyframe animation and timeline markers."""

import math
from math import sin, pi

import bpy
from mathutils import Vector

from wee_common import (
    Builder, obj_from_builder, make_camera, aim_camera, add_text, set_interpolation,
)


def _cam_keys(cam, keys):
    """keys: list of (frame, location, target, lens)."""
    for (frame, loc, target, lens) in keys:
        aim_camera(cam, loc, target)
        cam.data.lens = lens
        cam.keyframe_insert('location', frame=frame)
        cam.keyframe_insert('rotation_euler', frame=frame)
    cam.data.keyframe_insert('lens', frame=keys[0][0])
    cam.data.lens = keys[-1][3]
    cam.data.keyframe_insert('lens', frame=keys[-1][0])
    set_interpolation(cam, 'BEZIER')
    set_interpolation(cam.data, 'BEZIER')


def _pulse_keys(socket, owner, base, amp, period, phase=0.0, end=720, step=6):
    for f in range(1, end + 1, step):
        val = base * (1.0 + amp * sin(2.0 * pi * (f - 1) / period + phase))
        socket.default_value = val
        socket.keyframe_insert('default_value', frame=f)
    set_interpolation(owner, 'LINEAR')


def _linear_socket_keys(socket, owner, start_frame, end_frame, values):
    for f, v in ((start_frame, values[0]), (end_frame, values[1])):
        socket.default_value = v
        socket.keyframe_insert('default_value', frame=f)
    set_interpolation(owner, 'LINEAR')


def build_cameras(M, C):
    cams = C['WEE_80_Cameras']
    cams_objs = {}
    specs = {
        'WEE_Camera_Overview': ((170.0, -330.0, 210.0), (0.0, -28.0, 55.0), 24.0),
        'WEE_Camera_HeroEngine': ((46.0, -225.0, 2.6), (0.0, -25.0, 68.0), 18.0),
        'WEE_Camera_GroundCheckpoint': ((5.5, -224.0, 1.75), (-1.0, -152.0, 34.0), 20.0),
        'WEE_Camera_EngineBase': ((20.0, -107.0, 30.0), (0.0, -55.0, 13.0), 24.0),
        'WEE_Camera_InteriorControl': ((165.5, 32.5, 2.05), (152.8, 32.5, 5.4), 15.5),
        'WEE_Camera_InteriorPump': ((-164.0, -102.5, 2.0), (-165.0, -85.0, 5.5), 12.0),
        'WEE_Camera_ServiceHangar': ((199.0, -112.0, 2.35), (135.0, -80.0, 7.5), 15.5),
    }
    for name, (loc, tgt, lens) in specs.items():
        cams_objs[name] = make_camera(name, loc, tgt, lens=lens, collection=cams)
    # compatibility alias
    cams_objs['WEE_Camera_GroundUp'] = make_camera(
        'WEE_Camera_GroundUp', (55.0, -250.0, 2.6), (0.0, 0.0, 300.0), lens=16.0, collection=cams)
    # orthographic top-down tactical camera
    top = make_camera('WEE_Camera_LayoutTop', (0.0, -70.0, 1500.0), (0.0, -70.0, 0.0),
                      lens=50.0, collection=cams, ortho=True, ortho_scale=1040.0, clip_end=6000.0)
    top.rotation_euler = (0.0, 0.0, 0.0)
    cams_objs['WEE_Camera_LayoutTop'] = top
    # side silhouette / street-level side cameras (explicit review angles)
    side_ortho = make_camera('WEE_Camera_SideProfile', (0.0, -520.0, 82.0), (0.0, 0.0, 82.0),
                             lens=50.0, collection=cams, ortho=True, ortho_scale=360.0,
                             clip_end=5000.0)
    side_ortho.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    cams_objs['WEE_Camera_SideProfile'] = side_ortho
    cams_objs['WEE_Camera_SideGround'] = make_camera(
        'WEE_Camera_SideGround', (0.0, -238.0, 1.8), (0.0, 0.0, 76.0), lens=22.0, collection=cams)
    cams_objs['WEE_Camera_ThreeQuarter'] = make_camera(
        'WEE_Camera_ThreeQuarter', (185.0, -250.0, 26.0), (0.0, -10.0, 72.0), lens=26.0,
        collection=cams)

    # animated sequence cameras
    seq_specs = {
        'WEE_CamSeq_01_Overview': [
            (1, (205.0, -395.0, 245.0), (0.0, -28.0, 50.0), 25.0),
            (108, (160.0, -310.0, 200.0), (0.0, -28.0, 56.0), 24.0),
        ],
        'WEE_CamSeq_02_Ground': [
            (109, (10.0, -236.0, 1.85), (-1.0, -150.0, 35.0), 21.0),
            (228, (5.5, -204.0, 2.05), (-1.0, -142.0, 42.0), 21.0),
        ],
        'WEE_CamSeq_03_Base': [
            (229, (27.0, -114.0, 36.0), (0.0, -55.0, 13.0), 23.0),
            (348, (18.0, -102.0, 27.0), (0.0, -55.0, 13.0), 24.0),
        ],
        'WEE_CamSeq_04_Pump': [
            (349, (-168.0, -102.5, 2.0), (-165.0, -85.0, 5.5), 12.0),
            (432, (-159.0, -102.5, 2.1), (-165.0, -85.0, 5.7), 12.0),
        ],
        'WEE_CamSeq_05_Hangar': [
            (433, (200.0, -113.0, 2.35), (135.0, -80.0, 7.5), 15.5),
            (516, (195.0, -110.0, 2.55), (132.0, -79.0, 6.7), 15.5),
        ],
        'WEE_CamSeq_06_Bunker': [
            (517, (166.0, 32.5, 2.05), (152.8, 32.5, 5.4), 15.5),
            (600, (163.5, 32.8, 2.1), (152.6, 32.5, 5.6), 15.5),
        ],
        'WEE_CamSeq_07_Hero': [
            (601, (52.0, -240.0, 2.5), (0.0, -15.0, 58.0), 17.0),
            (720, (36.0, -185.0, 3.2), (0.0, -25.0, 84.0), 17.0),
        ],
    }
    seq_objs = {}
    for name, keys in seq_specs.items():
        loc0, tgt0, lens0 = keys[0][1], keys[0][2], keys[0][3]
        cam = make_camera(name, loc0, tgt0, lens=lens0, collection=cams)
        _cam_keys(cam, keys)
        seq_objs[name] = cam
    return cams_objs, seq_objs


def build_overlay(M, C):
    overlay = C['WEE_95_LayoutOverlay']
    z = 700.0

    def ring_obj(name, x, y, r=11.0, mat=None):
        b = Builder()
        b.flat_ring((0.0, 0.0), r - 1.5, r, 0.0, mat, segments=48)
        b.flat_ring((0.0, 0.0), r * 0.42, r * 0.42 + 1.1, 0.0, mat, segments=36)
        ob = obj_from_builder(b, name, overlay, location=(x, y, z + 0.8))
        return ob

    targets = {
        'A': (0.0, -280.0, 13.0), 'B': (0.0, -165.0, 12.0), 'C': (-165.0, -85.0, 15.0),
        'D': (175.0, 35.0, 14.0), 'E': (0.0, -55.0, 17.0), 'F': (180.0, -100.0, 15.0),
        'G': (0.0, 160.0, 13.0),
    }
    for tag, (x, y, r) in targets.items():
        ring_obj(f'WEE_Overlay_Target_{tag}', x, y, r=r, mat=M['target_ring'])

    # routes (flat ribbons above everything, for top-down tactical map)
    routes = [
        ('Central', M['route_central'], 4.0,
         [(0, -320), (0, -280), (0, -212), (0, -165), (0, -130), (0, -55)]),
        ('West', M['route_west'], 3.4,
         [(0, -300), (-55, -272), (-88, -212), (-115, -170), (-160, -112), (-165, -85),
          (-138, -86), (-124, -56), (-130, -40), (-100, -55), (-55, -55), (0, -55)]),
        ('East', M['route_east'], 3.4,
         [(0, -300), (55, -272), (88, -212), (120, -172), (144, -135), (150, -100),
          (145, -132), (165, -128), (220, -125), (232, -80), (232, -30), (205, 0),
          (175, 35), (160, 0), (145, -40), (130, -55), (85, -55), (0, -55)]),
    ]
    for (name, mat, width, pts) in routes:
        b = Builder()
        pts3 = [(x, y) for (x, y) in pts]
        b.strip(pts3, width, 0.0, mat, thickness=0.5)
        # direction chevrons along route
        for i in range(len(pts) - 1):
            if i % 2 == 1:
                continue
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            ang = math.atan2(y1 - y0, x1 - x0)
            mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            b.box((mx, my, 0.4), (6.0, width * 0.55, 0.25), mat, rot_z=ang)
        obj_from_builder(b, f'WEE_Overlay_Route_{name}', overlay, location=(0.0, 0.0, z + 0.2))

    # labels with dark callout plates for readability over the snow map
    label_specs = [
        ('WEE_Overlay_Label_A', 'A  ICE SHELF OUTPOST / 冰原前哨', (0.0, -304.0, z + 2.0), 15.0, M['overlay_white']),
        ('WEE_Overlay_Label_B', 'B  SOUTH CHECKPOINT / 南侧检查站', (0.0, -190.0, z + 2.0), 12.0, M['overlay_white']),
        ('WEE_Overlay_Label_C', 'C  COOLANT PUMP HALL / 冷却泵站', (-165.0, -116.0, z + 2.0), 12.5, M['route_west']),
        ('WEE_Overlay_Label_D', 'D  CONTROL BUNKER / 控制地堡', (175.0, 68.0, z + 2.0), 12.5, M['route_east']),
        ('WEE_Overlay_Label_E', 'E  INJECTOR CONTROL RING / 喷射控制环', (0.0, -86.0, z + 2.0), 12.0, M['target_ring']),
        ('WEE_Overlay_Label_F', 'F  SERVICE HANGAR / 维修机库', (180.0, -138.0, z + 2.0), 12.5, M['route_east']),
        ('WEE_Overlay_Label_G', 'G  EVAC SHAFT / 撤离井', (0.0, 184.0, z + 2.0), 12.5, M['overlay_white']),
        ('WEE_Overlay_Label_South', 'ATTACKER SPAWN / 攻方出生点', (170.0, -332.0, z + 2.0), 9.2, M['sign_amber']),
        ('WEE_Overlay_Label_North', 'DEFENDER SPAWN / 守方出生点', (180.0, 168.0, z + 2.0), 9.2, M['sign_amber']),
    ]
    panels = Builder()

    def plate_width(body, size):
        w = 0.0
        for ch in body:
            w += size * (0.96 if ord(ch) > 127 else 0.58)
        return w + size * 1.6

    for name, body, loc, size, mat in label_specs:
        pw = plate_width(body, size)
        panels.box((loc[0], loc[1], z + 1.45), (pw, size * 1.65, 0.6), M['overlay_panel'])
        add_text(name, body, loc, normal=(0, 0, 1), up=(0, 1, 0), size=size,
                 material=mat, collection=overlay, font='cn_bold', extrude=0.05)
    title = 'EARTH ENGINE 07  ·  TACTICAL MAP  /  行星发动机 07 战术地图'
    panels.box((0.0, 209.0, z + 1.45), (plate_width(title, 14.5), 23.5, 0.6), M['overlay_panel'])
    add_text('WEE_Overlay_Title', title,
             (0.0, 209.0, z + 2.5), normal=(0, 0, 1), up=(0, 1, 0), size=14.5,
             material=M['overlay_white'], collection=overlay, font='cn_bold', extrude=0.06)
    legend = 'CENTRAL ROUTE  /  WEST  /  EAST     ·     A→B→C/D→E     ·     UEG'
    panels.box((0.0, -351.0, z + 1.45), (plate_width(legend, 9.0), 15.0, 0.6), M['overlay_panel'])
    add_text('WEE_Overlay_Legend', legend,
             (0.0, -351.0, z + 2.0), normal=(0, 0, 1), up=(0, 1, 0), size=9.0,
             material=M['overlay_white'], collection=overlay, font='cn', extrude=0.05)
    obj_from_builder(panels, 'WEE_Overlay_Panels', overlay)
    overlay.hide_render = True
    return overlay


def build_animation(M, C, seq_objs):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 720
    scene.render.fps = 24
    scene.frame_set(1)

    # timeline markers switch cameras between sequence shots
    marker_defs = [
        ('SEQ_01_Overview', 1, 'WEE_CamSeq_01_Overview'),
        ('SEQ_02_Ground', 109, 'WEE_CamSeq_02_Ground'),
        ('SEQ_03_Base', 229, 'WEE_CamSeq_03_Base'),
        ('SEQ_04_Pump', 349, 'WEE_CamSeq_04_Pump'),
        ('SEQ_05_Hangar', 433, 'WEE_CamSeq_05_Hangar'),
        ('SEQ_06_Bunker', 517, 'WEE_CamSeq_06_Bunker'),
        ('SEQ_07_Hero', 601, 'WEE_CamSeq_07_Hero'),
    ]
    for name, frame, cam_name in marker_defs:
        m = scene.timeline_markers.get(name)
        if m is None:
            m = scene.timeline_markers.new(name, frame=frame)
        m.frame = frame
        m.camera = seq_objs[cam_name]
    scene.camera = bpy.data.objects['WEE_Camera_Overview']

    # ---------------------------------------------------------------- emissive breathing
    _pulse_keys(M['_beam_core_strength'], M['beam_core'].node_tree, 48.0, 0.16, 72.0, 0.0)
    _pulse_keys(M['_beam_outer_strength'], M['beam_outer'].node_tree, 8.5, 0.22, 72.0, 0.4)
    _pulse_keys(M['_beam_far_a_strength'], M['beam_far_a'].node_tree, 5.0, 0.28, 84.0, 0.0)
    _pulse_keys(M['_beam_far_b_strength'], M['beam_far_b'].node_tree, 4.0, 0.26, 96.0, 1.7)
    _pulse_keys(M['_warm_strength'], M['warm_core'].node_tree, 1.2, 0.22, 60.0, 0.0)
    if '_emitter_cap_strength' in M:
        _pulse_keys(M['_emitter_cap_strength'], M['emitter_cap'].node_tree, 5.2, 0.20, 66.0, 0.1)
    _pulse_keys(M['_beacon_strength'], M['beacon_red'].node_tree, 9.0, 0.72, 48.0, 0.0, step=3)
    _pulse_keys(M['_lamp_amber_strength'], M['lamp_amber'].node_tree, 6.0, 0.14, 108.0, 0.4)
    _pulse_keys(M['_target_strength'], M['target_ring'].node_tree, 7.0, 0.35, 48.0, 0.0, step=4)
    for key, base, amp, period, phase in (
        ('_screen_strength', 2.8, 0.18, 54.0, 0.0),
        ('_screen_amber_strength', 2.6, 0.20, 66.0, 1.2),
        ('_route_central_strength', 5.0, 0.12, 60.0, 0.0),
        ('_route_west_strength', 5.0, 0.12, 72.0, 0.7),
        ('_route_east_strength', 5.0, 0.12, 78.0, 1.4),
    ):
        if key in M:
            mat_key = key[1:].replace('_strength', '')
            # map keys back to materials
            mat_lookup = {
                '_screen_strength': 'screen_cyan', '_screen_amber_strength': 'screen_amber',
                '_route_central_strength': 'route_central', '_route_west_strength': 'route_west',
                '_route_east_strength': 'route_east',
            }
            mat = M[mat_lookup[key]]
            _pulse_keys(M[key], mat.node_tree, base, amp, period, phase)

    # ---------------------------------------------------------------- flow noise W
    for key, mat_key in (('_beam_core_w', 'beam_core'), ('_beam_outer_w', 'beam_outer'),
                         ('_beam_far_a_w', 'beam_far_a'), ('_beam_far_b_w', 'beam_far_b'),
                         ('_warm_w', 'warm_core'), ('_emitter_cap_w', 'emitter_cap'),
                         ('_screen_w', 'screen_cyan'),
                         ('_screen_amber_w', 'screen_amber'),
                         ('_route_central_w', 'route_central'), ('_route_west_w', 'route_west'),
                         ('_route_east_w', 'route_east')):
        _linear_socket_keys(M[key], M[mat_key].node_tree, 1, 720, (0.0, 7.5))

    # steam noise/mapping upward drift
    for mat_key in ('steam', 'steam_loose', 'smoke_dark'):
        mat = M[mat_key]
        if mat_key in ('steam', 'steam_loose'):
            mapping = M.get(f'{mat_key}_mapping')
            if mapping is not None:
                loc = mapping.inputs['Location']
                for f, v in ((1, 0.0), (720, 16.0)):
                    loc.default_value = (0.0, 0.0, v)
                    loc.keyframe_insert('default_value', frame=f)
                set_interpolation(mat.node_tree, 'LINEAR')

    # ---------------------------------------------------------------- mechanical / vehicle animation
    for i in range(1, 4):
        fw = bpy.data.objects.get(f'WEE_Anim_C_Pump_Flywheel_{i:02d}')
        if fw:
            fw.rotation_euler = (0.0, 0.0, 0.0)
            fw.keyframe_insert('rotation_euler', index=0, frame=1)
            fw.rotation_euler = (2.0 * pi * (13.0 + i * 1.5), 0.0, 0.0)
            fw.keyframe_insert('rotation_euler', index=0, frame=720)
            set_interpolation(fw, 'LINEAR')
    radar = bpy.data.objects.get('WEE_Anim_D_Radar')
    if radar:
        radar.rotation_euler = (0.0, 0.0, 0.0)
        radar.keyframe_insert('rotation_euler', index=2, frame=1)
        radar.rotation_euler = (0.0, 0.0, 2.0 * pi * 7.0)
        radar.keyframe_insert('rotation_euler', index=2, frame=720)
        set_interpolation(radar, 'LINEAR')
    trolley = bpy.data.objects.get('WEE_Anim_F_Crane_Trolley')
    if trolley:
        keys = [(1, -108.0), (340, -108.0), (432, -100.0), (516, -92.0), (720, -92.0)]
        for f, y in keys:
            trolley.location = (181.0, y, 14.9)
            trolley.keyframe_insert('location', index=1, frame=f)
        set_interpolation(trolley, 'BEZIER')
    convoy = bpy.data.objects.get('WEE_Anim_Veh_Convoy')
    if convoy:
        keys = [(1, -334.0), (90, -292.0), (108, -268.0), (228, -206.0),
                (270, -186.0), (720, -186.0)]
        for f, y in keys:
            convoy.location = (-1.2, y, 0.10)
            convoy.keyframe_insert('location', index=1, frame=f)
        set_interpolation(convoy, 'BEZIER')
    return scene


def build_anim_cameras_overlay(M, C):
    cams_objs, seq_objs = build_cameras(M, C)
    overlay = build_overlay(M, C)
    build_animation(M, C, seq_objs)
    return cams_objs, seq_objs
