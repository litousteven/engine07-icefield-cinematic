"""Snow terrain, roads, ice ridges and distant engine silhouettes."""

import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix, noise

from wee_common import Builder, obj_from_builder


def _ellipsoid(B, center, radii, material, segments=12, rings=8, smooth=True):
    M = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    ret = bmesh.ops.create_uvsphere(B.bm, u_segments=segments, v_segments=rings,
                                    radius=1.0, matrix=M)
    faces = set()
    for v in ret['verts']:
        for f in v.link_faces:
            faces.add(f)
    idx = B.mat(material)
    for f in faces:
        f.material_index = idx
        f.smooth = smooth
    return faces


def _terrain_height(x, y):
    # keep the playable field calm, build drifts outside
    dx = max(abs(x) - 310.0, 0.0)
    dy = max(abs(y + 70.0) - 310.0, 0.0)
    d = math.hypot(dx, dy)
    micro = 0.035 * noise.noise(Vector((x * 0.035, y * 0.035, 0.0)))
    if d <= 0.0:
        return max(-0.08, min(0.06, micro))
    ridge = 0.00032 * (d ** 1.85) * (0.65 + 0.35 * noise.noise(Vector((x * 0.004, y * 0.004, 1.7))))
    ridge += 8.0 * noise.noise(Vector((x * 0.012, y * 0.012, 4.2))) * min(1.0, d / 120.0)
    return min(190.0, max(0.0, ridge)) + micro


def build_terrain(M, C):
    terrain = C['WEE_00_Terrain']
    random.seed(7)

    # ---------------------------------------------------------------- local ground patch
    g = Builder()
    ret = bmesh.ops.create_grid(g.bm, x_segments=140, y_segments=140, size=700.0)
    faces = set()
    for v in ret['verts']:
        for f in v.link_faces:
            faces.add(f)
    idx = g.mat(M['snow'])
    for f in faces:
        f.material_index = idx
        f.smooth = True
    for v in g.bm.verts:
        v.co.z = _terrain_height(v.co.x, v.co.y)
    obj_from_builder(g, 'WEE_Terrain_GroundPatch', terrain)

    # ---------------------------------------------------------------- outer flat snow
    ob = Builder()
    ob.box((0.0, 0.0, -0.8), (12000.0, 12000.0, 1.2), M['snow'])
    obj_from_builder(ob, 'WEE_Terrain_OuterSnow', terrain)

    # ---------------------------------------------------------------- distant ridges (jagged ice hills)
    rb = Builder()
    ridge_specs = [
        (-1750, -850, 260, 520), (1750, -900, 300, 560), (-2600, 250, 340, 650),
        (2650, 420, 360, 700), (1400, 2300, 320, 640), (-1450, 2450, 300, 620),
        (2600, 2100, 330, 650), (-700, 3200, 280, 600), (700, 3200, 320, 680),
        (-3100, -900, 300, 600), (3200, -1000, 320, 640), (-2500, 2700, 350, 700),
        (1000, -2300, 240, 560), (-1200, -2300, 260, 600), (2900, -1900, 320, 640),
        (-2900, -1700, 300, 620), (-900, 1500, 170, 430), (1100, 1500, 150, 390),
    ]
    for (x, y, h, r) in ridge_specs:
        # a cluster of 3-4 uneven cones forms one ridge
        for k in range(4):
            ox = x + random.uniform(-0.55, 0.55) * r
            oy = y + random.uniform(-0.35, 0.35) * r
            rr = r * random.uniform(0.35, 0.75)
            hh = h * random.uniform(0.55, 1.0)
            rb.cylinder((ox, oy, hh * 0.5 - 2.0), rr, hh, M['snow'],
                        segments=7, top_radius=rr * random.uniform(0.03, 0.16), smooth=False)
    obj_from_builder(rb, 'WEE_Terrain_DistantRidges', terrain)

    # ---------------------------------------------------------------- compacted roads
    roads = Builder()
    central = [(0, -350), (0, -149)]
    west_1 = [(-5, -212), (-85, -212), (-115, -170), (-150, -135), (-168, -120), (-168, -103)]
    west_2 = [(-138, -86), (-124, -56), (-140, -38), (-170, -30)]
    east_1 = [(5, -212), (85, -212), (120, -172), (140, -140), (150, -122), (150, -115)]
    east_2 = [(145, -132), (145, -72), (150, -36), (170, -30)]
    east_3 = [(145, -135), (218, -135), (232, -90), (232, -30), (210, 0), (185, 12), (175, 20)]
    north = [(-8, 130), (-8, 151)]
    for pts, w in ((central, 11.0), (west_1, 7.5), (west_2, 7.0), (east_1, 7.5),
                   (east_2, 7.0), (east_3, 6.5), (north, 6.0)):
        roads.strip(pts, w, 0.015, M['ice_road'], thickness=0.055)
    # tire tracks on the main approach
    for off in (-1.7, 1.7):
        roads.strip([(off, -345), (off, -150)], 0.5, 0.075, M['ice_track'], thickness=0.02)
    for off in (-1.4, 1.4):
        roads.strip([(150 + off, -118), (150 + off, -112)], 0.35, 0.075, M['ice_track'], thickness=0.02)
    obj_from_builder(roads, 'WEE_Terrain_Roads', terrain)

    # ---------------------------------------------------------------- drifts, snow berms, ice chunks
    drifts = Builder()
    drift_specs = [
        (-62, -285, 38, 12, 5.0, 'snow'), (-50, -308, 26, 9, 3.5, 'snow'),
        (58, -300, 34, 11, 4.5, 'snow'), (76, -272, 22, 8, 3.0, 'snow'),
        (-88, -235, 30, 10, 4.0, 'snow'), (92, -232, 30, 9, 3.6, 'snow'),
        (-102, -145, 24, 9, 3.0, 'snow'), (108, -150, 28, 10, 4.2, 'snow'),
        (-118, -10, 26, 9, 3.2, 'snow'), (118, 12, 26, 9, 3.4, 'snow'),
        (-120, 105, 30, 12, 4.0, 'snow'), (128, 115, 34, 12, 4.5, 'snow'),
        (-40, -330, 22, 8, 3.2, 'snow'), (42, -332, 24, 8, 3.6, 'snow'),
        (-20, 186, 30, 8, 5.0, 'snow'), (18, 186, 28, 8, 4.5, 'snow'),
        (-77, -165, 10, 6, 2.8, 'ice'), (78, -170, 12, 6, 3.0, 'ice'),
        (-40, -246, 9, 4, 2.0, 'ice'), (45, -252, 8, 4, 2.2, 'ice'),
        (-115, -190, 15, 7, 4.0, 'snow'), (118, -195, 16, 7, 4.5, 'snow'),
        (-230, 70, 22, 10, 4.5, 'snow'), (235, -40, 22, 10, 4.5, 'snow'),
    ]
    for (x, y, rx, ry, rz, kind) in drift_specs:
        _ellipsoid(drifts, (x, y, rz * 0.25), (rx, ry, rz),
                   M['snow'] if kind == 'snow' else M['ice_road'], segments=12, rings=6)
    # exposed dark ice chunks / rock outcrops
    for (x, y, r) in [(-55, -318, 3.2), (48, -328, 2.4), (-74, -290, 2.8), (84, -278, 3.4),
                      (-95, -120, 2.6), (96, -118, 2.8), (-132, 92, 3.2), (138, -72, 2.6),
                      (-42, -238, 1.8), (39, -242, 1.5), (58, -240, 2.0), (-18, 178, 2.6),
                      (22, 176, 2.3)]:
        _ellipsoid(drifts, (x, y, r * 0.35), (r * 1.5, r * 0.9, r * 0.65),
                   M['ice_track'], segments=9, rings=5, smooth=False)
    obj_from_builder(drifts, 'WEE_Terrain_Drifts', terrain)

    # ---------------------------------------------------------------- distant engines
    build_distant_engines(M, C)


def build_distant_engines(M, C):
    distant = C['WEE_11_DistantEngines']
    specs = [
        (-1800, 650, 140, 80), (-2500, 1400, 145, 86), (-1950, 1700, 138, 78),
        (-900, 3000, 140, 80), (300, 3000, 136, 76), (700, 1900, 142, 82),
        (1200, 2500, 148, 88), (1400, -1200, 140, 78),
    ]
    static_builder = Builder()
    for i, (x, y, h, r) in enumerate(specs):
        # Reference-12 style squat exterior: wide shallow saucer + radial arms
        static_builder.cylinder((x, y, 4.0), r, 8.0, M['concrete_dark'], segments=28)
        static_builder.cylinder((x, y, 31.0), r, 46.0, M['concrete_dark'],
                                segments=28, top_radius=r * 0.42)
        for deg in (45, 135, 225, 315):
            a = math.radians(deg)
            cx, cy = x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62
            static_builder.box((cx, cy, 25.0), (r * 0.68, r * 0.17, 14.0),
                               M['steel_dark'], rot_z=a)
            static_builder.box((cx, cy, 34.0), (r * 0.42, r * 0.09, 3.5),
                               M['steel'], rot_z=a)
            tx, ty = x + math.cos(a) * r * 0.96, y + math.sin(a) * r * 0.96
            static_builder.box((tx, ty, 9.0), (r * 0.14, r * 0.24, 10.0),
                               M['steel_dark'], rot_z=a)
        for deg in (0, 90, 180):
            a = math.radians(deg)
            cx, cy = x + math.cos(a) * r * 0.58, y + math.sin(a) * r * 0.58
            static_builder.box((cx, cy, 24.0), (r * 0.55, r * 0.11, 10.0),
                               M['steel_dark'], rot_z=a)
        # central crown drum directly forms the top (no tall shaft / second head)
        static_builder.cylinder((x, y, 57.0), r * 0.42, 8.0, M['concrete_dark'], segments=28)
        static_builder.cylinder((x, y, 66.0), r * 0.47, 10.0, M['steel_dark'], segments=28)
        static_builder.cylinder((x, y, 70.5), r * 0.48, 3.0, M['rust'], segments=28)
        static_builder.cylinder((x, y, 79.5), r * 0.52, 8.0, M['steel_dark'], segments=28)
        static_builder.cylinder((x, y, 84.5), r * 0.48, 2.5, M['steel'], segments=28)
        static_builder.cylinder((x, y, 105.0), r * 0.42, 38.0, M['steel_dark'],
                                segments=28, top_radius=r * 0.48)
        static_builder.cylinder((x, y, 128.0), r * 0.49, 8.0, M['steel_dark'], segments=28)
        for deg in (30, 90, 150, 210, 270, 330):
            a = math.radians(deg)
            cx, cy = x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62
            static_builder.box((cx, cy, 82.0), (r * 0.24, r * 0.12, 8.0), M['steel_dark'], rot_z=a)
            static_builder.box((cx, cy, 88.5), (r * 0.12, r * 0.10, 4.0), M['steel'], rot_z=a)
            static_builder.sphere((cx, cy, 92.0), 1.8, M['lamp_amber'], segments=7, rings=4)
        for k in range(18):
            if k % 3 == 0:
                continue
            a = math.radians(k * 20.0 + 10.0)
            cx, cy = x + math.cos(a) * r * 0.47, y + math.sin(a) * r * 0.47
            static_builder.box((cx, cy, 132.5), (r * 0.05, r * 0.15, 8.0),
                               M['steel_dark'] if k % 2 else M['steel'], rot_z=a)
        # bright circular emitter cap on top
        static_builder.cylinder((x, y, 131.0), r * 0.37, 1.4, M['emitter_cap'], segments=24)
        static_builder.sphere((x + r * 0.51, y, 132.0), 2.0, M['beacon_red'], segments=8, rings=5)
        # beam starts from the emitter face
        bb = Builder()
        top_z = 2400.0
        beam_start = 132.0
        depth = top_z - beam_start
        mat = M['beam_far_a'] if i % 2 == 0 else M['beam_far_b']
        bb.cylinder((0.0, 0.0, 0.0), max(5.0, r * 0.22), depth, mat, segments=14,
                    top_radius=max(8.0, r * 0.34))
        bo = obj_from_builder(bb, f'WEE_DistantEngine_Beam_{i:02d}', distant,
                              location=(x, y, beam_start + depth * 0.5))
        bo['wee_asset'] = 'distant_beam'
    obj_from_builder(static_builder, 'WEE_DistantEngines_Silhouettes', distant)
