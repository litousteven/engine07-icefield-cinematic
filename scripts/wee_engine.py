"""Hero planetary engine rebuilt to follow the original reference images.

Design sources (kept local, never used as textures):
- 12_engine_design_wenhui_a.jpg: wide low saucer base with radial arms/petals,
  recessed machinery bays, and a wide ribbed drum/crown on top of the base.
- 13_engine_design_wenhui_b.jpg: lower crown assembly with slotted brim ring,
  flared ribbed cup wall, X-braced truss bays, trapezoid louver blocks and
  projecting articulated maintenance arm pods.
- 14_engine_design_wenhui_c.jpg: E injector control ring as a deep concentric
  shaft with central flanged column and a truss bridge spanning across it.
- 01_planet_engine_poster_gaobei.jpg: megastructure layering, dense trusses,
  heavy collars and industrial detail on the exterior tower.

Note: 11_engine_image_sina.jpg is an INTERIOR view of the engine's ignition
system (not an exterior design); it is only used as mood/lighting reference
for the E injector / ignition core and never copied onto the exterior.

All geometry is original procedural bmesh; no reference pixels are imported.
"""

import math

import bmesh
import bpy
from mathutils import Vector

from wee_common import Builder, obj_from_builder, add_text


def _radial(angle, r, z=0.0, lateral=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    return (r * ca - lateral * sa, r * sa + lateral * ca, z)


def _add_sector_shell(B, angle_c, half_ang, stations, z_bottom, mat_top, mat_side, nseg=12):
    """Annular-sector solid shell between radial stations [(r, z_top), ...]."""
    bm = B.bm
    idx_top = B.mat(mat_top)
    idx_side = B.mat(mat_side)
    top, bot = [], []
    for j in range(nseg + 1):
        a = angle_c - half_ang + 2.0 * half_ang * j / nseg
        ct, st = math.cos(a), math.sin(a)
        rt, rb = [], []
        for (r, zt) in stations:
            rt.append(bm.verts.new((r * ct, r * st, zt)))
            rb.append(bm.verts.new((r * ct, r * st, z_bottom)))
        top.append(rt)
        bot.append(rb)
    ns = len(stations)

    def face(verts, mat_idx):
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        f.smooth = False
        return f

    for j in range(nseg):
        for i in range(ns - 1):
            face((top[j][i], top[j + 1][i], top[j + 1][i + 1], top[j][i + 1]), idx_top)
        face((top[j][0], bot[j][0], bot[j + 1][0], top[j + 1][0]), idx_side)
        face((top[j][-1], top[j + 1][-1], bot[j + 1][-1], bot[j][-1]), idx_side)
    for j in (0, nseg):
        for i in range(ns - 1):
            vs = [top[j][i], top[j][i + 1], bot[j][i + 1], bot[j][i]]
            if j == nseg:
                vs.reverse()
            face(vs, idx_side)


def _slope_box(B, a, r_mid, z_mid, dr, tang, thick, mat, alpha, offset=0.0):
    """Box tangent to a radial slope whose local X points outward/downhill."""
    pos = _radial(a, r_mid + math.sin(alpha) * (thick * 0.5 + offset),
                  z_mid + math.cos(alpha) * (thick * 0.5 + offset))
    B.box(pos, (dr, tang, thick), mat, rot=(0.0, alpha, a))


def _arc_box(B, a, r, z, radial, tang, height, mat):
    B.box(_radial(a, r, z), (radial, tang, height), mat, rot_z=a)


def _louver_ring(B, M, r, z, count, radial=3.2, tang=6.0, height=8.0, frame_mat=None,
                 start_deg=0.0):
    frame_mat = frame_mat or M['steel']
    for k in range(count):
        a = math.radians(start_deg + 360.0 * k / count)
        _arc_box(B, a, r, z, radial + 1.4, tang + 1.4, height + 1.6, frame_mat)
        _arc_box(B, a, r + radial * 0.55, z, 0.35, tang * 0.82, height * 0.72, M['water_dark'])
        for fz in (z - height * 0.25, z, z + height * 0.25):
            _arc_box(B, a, r + radial * 0.62, fz, 0.25, tang * 0.86, 0.32, M['steel_dark'])


def _crenellation_ring(B, M, r, z, count, height=8.0, radial=2.4, skip_every=0,
                       alt_mats=None):
    alt_mats = alt_mats or (M['steel_dark'], M['steel'])
    arc = 2.0 * math.pi * r / count
    for k in range(count):
        if skip_every and k % skip_every == 0:
            continue
        a = math.radians(360.0 * k / count)
        _arc_box(B, a, r, z, radial, arc * 0.78, height, alt_mats[k % 2])
        if k % 3 == 0:
            _arc_box(B, a, r + radial * 0.55, z + height * 0.1, 0.35, arc * 0.5, height * 0.45,
                     M['steel_light'])


def _x_brace_ring(B, M, z0, z1, r0, r1, count, radius=0.22, mat=None):
    mat = mat or M['steel_light']
    step = 360.0 / count
    for k in range(count):
        a0 = math.radians(k * step)
        a1 = math.radians((k + 1) * step)
        p0 = _radial(a0, r0 + 0.45, z0)
        p1 = _radial(a1, r1 + 0.45, z1)
        q0 = _radial(a1, r0 + 0.45, z0)
        q1 = _radial(a0, r1 + 0.45, z1)
        B.cylinder_between(p0, p1, radius, mat, segments=5)
        B.cylinder_between(q0, q1, radius, mat, segments=5)
        B.box(_radial(a0, r0 + 0.55, (z0 + z1) * 0.5),
              (0.55, 0.55, z1 - z0), M['steel_dark'], rot_z=a0)


def _machinery_arm(B, M, a, z0, r_shoulder, r_elbow, r_pod, pod_size=(8.0, 7.0, 6.0),
                   boom_h=2.6, boom_w=3.0):
    # shoulder bracket on the drum
    B.box(_radial(a, r_shoulder, z0), (7.5, 5.2, 6.0), M['steel_dark'], rot_z=a)
    B.box(_radial(a, r_shoulder - 1.5, z0 + 3.3), (5.0, 4.2, 0.8), M['steel'], rot_z=a)
    # first boom
    l1 = r_elbow - r_shoulder
    B.box(_radial(a, (r_shoulder + r_elbow) * 0.5, z0 + 1.5), (l1, boom_w, boom_h),
          M['paint_blue'] if False else M['steel'], rot_z=a)
    B.box(_radial(a, (r_shoulder + r_elbow) * 0.5, z0 + 1.5 + boom_h * 0.5),
          (l1 * 0.86, boom_w * 0.55, 0.45), M['paint_yellow'], rot_z=a)
    # elbow joint (vertical-axis cylinder)
    B.cylinder(_radial(a, r_elbow, z0 + 1.2), 1.8, 4.0, M['steel_light'], segments=14)
    B.cylinder(_radial(a, r_elbow, z0 + 3.3), 0.8, 0.5, M['steel_dark'], segments=10)
    # second boom to the pod, slightly raised
    l2 = r_pod - r_elbow
    B.box(_radial(a, (r_elbow + r_pod) * 0.5, z0 + 2.6), (l2, boom_w * 0.85, boom_h * 0.85),
          M['steel_dark'], rot_z=a)
    # hydraulic pistons
    for lat in (-boom_w * 0.36, boom_w * 0.36):
        p0 = _radial(a, r_shoulder + 2.0, z0 - 1.8, lat)
        p1 = _radial(a, r_elbow - 2.0, z0 + 2.8, lat)
        B.cylinder_between(p0, p1, 0.34, M['steel_light'], segments=8)
        d = (Vector(p1) - Vector(p0)).normalized()
        B.cylinder_between(p1, Vector(p1) + d * 2.4, 0.46, M['steel_dark'], segments=8)
    # pod / maintenance module
    pod = pod_size
    B.box(_radial(a, r_pod, z0 + 1.6), pod, M['steel_dark'], rot_z=a)
    B.box(_radial(a, r_pod + pod[0] * 0.52, z0 + 1.8), (0.45, pod[1] * 0.72, pod[2] * 0.62),
          M['water_dark'], rot_z=a)
    for lz in (-pod[2] * 0.22, 0.0, pod[2] * 0.22):
        B.box(_radial(a, r_pod + pod[0] * 0.56, z0 + 1.8 + lz), (0.35, pod[1] * 0.8, 0.45),
              M['steel'], rot_z=a)
    B.box(_radial(a, r_pod, z0 + 1.6 + pod[2] * 0.5), (pod[0] * 0.88, pod[1] * 0.62, 0.55),
          M['steel'], rot_z=a)
    # top cap, amber marker, hanging cables
    B.box(_radial(a, r_pod, z0 + 1.6 + pod[2] * 0.5 + 0.55), (pod[0] * 0.7, pod[1] * 0.5, 0.2),
          M['paint_yellow'], rot_z=a)
    B.sphere(_radial(a, r_pod - pod[0] * 0.25, z0 + 1.6 + pod[2] * 0.5 + 0.9), 0.36,
             M['lamp_amber'], segments=8, rings=5)
    for lat in (-pod[1] * 0.28, pod[1] * 0.28):
        p0 = _radial(a, r_pod - pod[0] * 0.3, z0 + 1.6 - pod[2] * 0.42, lat)
        p1 = _radial(a, r_pod - pod[0] * 0.75, z0 - 2.6, lat * 1.2)
        B.cylinder_between(p0, p1, 0.13, M['rubber'], segments=5)
        B.cylinder_between((p1[0], p1[1], p1[2]), (p1[0], p1[1], p1[2] - 1.6), 0.10,
                           M['rubber'], segments=5)


def _radial_arm(B, M, deg, stations, main=True, top_mat=None, side_mat=None):
    a = math.radians(deg)
    top_mat = top_mat or M['concrete']
    side_mat = side_mat or M['concrete_dark']
    B.prism(stations, a, side_mat)
    # top armor strip following the slope (built from tangent boxes)
    for i in range(len(stations) - 1):
        r0, zb0, zt0, hw0 = stations[i]
        r1, zb1, zt1, hw1 = stations[i + 1]
        dr = r1 - r0
        if abs(dr) < 1e-4:
            continue
        dz = zt1 - zt0
        length = math.hypot(dr, dz)
        alpha = math.atan2(-dz, dr) if dr > 0 else math.atan2(dz, -dr)
        rm, zm = (r0 + r1) * 0.5, (zt0 + zt1) * 0.5
        wm = (hw0 + hw1) * 0.5
        # central walkway
        _slope_box(B, a, rm, zm, length * 1.02, wm * 1.05, 0.55, M['steel_dark']
                   if i % 2 == 0 else M['steel'], alpha, offset=0.0)
        # side ribs / armored rails
        for lat in (-wm * 0.72, wm * 0.72):
            ca, sa = math.cos(a), math.sin(a)
            x = rm * ca - lat * sa
            y = rm * sa + lat * ca
            # placed with combined rotation; lateral shift via helper offset
            _slope_box(B, a, rm, zm, length * 0.96, 1.8, 0.9, side_mat, alpha, offset=0.15)
        # side warning / panel details
        if i in (1, 3):
            _slope_box(B, a, rm, zm, length * 0.55, wm * 0.45, 0.25, M['paint_yellow'], alpha,
                       offset=0.65)
        if i in (2, 4):
            _slope_box(B, a, rm, zm, length * 0.4, wm * 0.5, 0.22, M['snow_cap'], alpha,
                       offset=0.68)
    # rows of side trusses/fins on the arm flanks + outer hammerhead toe
    for i in range(len(stations) - 1):
        r0, zb0, zt0, hw0 = stations[i]
        r1, zb1, zt1, hw1 = stations[i + 1]
        if r0 < 60:
            continue
        rm, zm = (r0 + r1) * 0.5, (zt0 + zt1) * 0.5
        wm = (hw0 + hw1) * 0.5
        # dark recessed bays on arm top (two per segment) and edge lamps
        for lat in (-wm * 0.42, wm * 0.42):
            ca, sa = math.cos(a), math.sin(a)
            px = rm * ca - lat * sa
            py = rm * sa + lat * ca
            B.box((px, py, zm - 0.7), (3.0, 3.6, 1.4), M['steel_dark'], rot_z=a)
            B.box((px, py, zm + 0.25), (2.0, 2.6, 0.35),
                  M['lamp_amber'] if (i + int(lat)) % 2 else M['lamp_cyan'], rot_z=a)
        # cross brace on side faces
        for lat in (-wm - 0.1, wm + 0.1):
            p0 = _radial(a, r0 + 1.0, zb0 + 1.2, lat)
            p1 = _radial(a, r1 - 1.0, zt1 - 2.2, lat)
            B.cylinder_between(p0, p1, 0.11, M['steel_light'], segments=5)
    # outer anchor / hammerhead pod
    r_last, zb_last, zt_last, hw_last = stations[-1]
    B.box(_radial(a, r_last - 2.0, max(2.0, zt_last + 1.5)), (9.0, hw_last * 2.2, 5.0),
          M['steel_dark'], rot_z=a)
    B.box(_radial(a, r_last - 2.0, max(2.0, zt_last + 4.2)), (6.0, hw_last * 1.6, 0.45),
          M['paint_yellow'], rot_z=a)
    B.sphere(_radial(a, r_last - 6.0, max(2.0, zt_last + 5.0)), 0.65, M['beacon_red'],
             segments=8, rings=5)


# ====================================================================== main builder
def build_engine(M, C):
    engine = C['WEE_10_Engine']
    vfx = C['WEE_70_VFX']

    # ---------------------------------------------------------------- 1. saucer base / deck
    base = Builder()
    base.cylinder((0.0, 0.0, 3.6), 130.0, 7.2, M['concrete'], segments=72)
    base.cylinder((0.0, 0.0, 7.6), 130.15, 0.8, M['concrete_dark'], segments=72)
    # outer apron ring plates + hazard rim + radial seams
    base.flat_ring((0.0, 0.0), 121.0, 129.8, 8.02, M['concrete_dark'], segments=72)
    base.flat_ring((0.0, 0.0), 126.2, 127.3, 8.035, M['paint_yellow'], segments=72)
    base.flat_ring((0.0, 0.0), 128.6, 130.2, 8.03, M['steel_dark'], segments=72)
    for k in range(36):
        a = math.radians(k * 10.0)
        arc = math.radians(10.0) * 125.0
        mat = M['steel'] if k % 3 == 0 else M['concrete']
        base.box(_radial(a, 125.4, 8.12), (8.2, arc * 0.86, 0.18), mat, rot_z=a)
        if k % 4 == 1:
            base.box(_radial(a, 125.4, 8.24), (6.0, arc * 0.55, 0.14), M['snow_cap'], rot_z=a)
    # outer rim equipment pods (capsule-like tanks/modules around the saucer edge)
    for deg in (10, 35, 60, 80, 100, 125, 150, 170, 190, 215, 240, 300, 325, 350):
        if 240 <= deg <= 300:
            continue
        a = math.radians(deg)
        _arc_box(base, a, 124.0, 9.4, 5.0, 7.0, 2.2, M['steel_dark'])
        base.cylinder(_radial(a, 124.6, 9.8), 1.1, 6.0, M['paint_blue'] if deg % 3 else M['paint_white'],
                      segments=12, rot=(0.0, math.pi / 2.0, 0.0))
        _arc_box(base, a, 124.0, 10.65, 4.4, 6.0, 0.32, M['snow_cap'])
    # deck plating / seams / drain grates
    for k in range(24):
        a = math.radians(k * 15.0)
        if k in (0, 6, 12, 18):
            continue
        base.box(_radial(a, 45.0, 8.02), (52.0, 0.28, 0.03), M['steel_dark'], rot_z=a)
    for (x, y) in [(-34, -108), (34, -108), (-62, -82), (62, -82), (-96, -50), (96, -50),
                   (-112, 10), (112, 10)]:
        base.box((x, y, 8.04), (4.6, 2.8, 0.10), M['steel'], rot_z=math.atan2(y, x))
        for t in range(4):
            base.box((x + (t - 1.5) * 0.9 * math.cos(math.atan2(y, x) + 1.5708),
                      y + (t - 1.5) * 0.9 * math.sin(math.atan2(y, x) + 1.5708), 8.10),
                     (0.25, 2.3, 0.05), M['water_dark'], rot_z=math.atan2(y, x))
    # E bay approach hazard ring around the old platform radius
    base.flat_ring((0.0, -55.0), 26.2, 27.4, 8.025, M['paint_yellow'], segments=56)
    for (px, py, sx, sy, ang) in ((-36.0, -98.0, 16.0, 4.0, 0.4), (36.0, -99.0, 14.0, 4.0, -0.35),
                                  (-22.0, -118.0, 10.0, 3.0, 0.0), (24.0, -119.0, 12.0, 3.6, 0.0),
                                  (-44.0, -52.0, 12.0, 4.0, 0.5), (44.0, -52.0, 11.0, 3.5, -0.5)):
        base.box((px, py, 8.09), (sx, sy, 0.24), M['snow_cap'], rot_z=ang)
    obj_from_builder(base, 'WEE_Engine_BaseSaucer', engine)

    # ---------------------------------------------------------------- 2. saucer slope petals (3 solid petals)
    petals = Builder()
    # outer->inner stations (r, z_top)
    p_stations = [(124.0, 9.5), (114.0, 18.3), (103.0, 26.8), (92.0, 35.2),
                  (81.0, 43.6), (70.0, 51.5), (60.0, 58.0)]

    def petal_z(r):
        for i in range(len(p_stations) - 1):
            r0, z0 = p_stations[i]
            r1, z1 = p_stations[i + 1]
            if r1 <= r <= r0:
                t = (r0 - r) / (r0 - r1)
                return z0 + (z1 - z0) * t
        return p_stations[-1][1]

    for center_deg in (0.0, 90.0, 180.0):
        ac = math.radians(center_deg)
        half = math.radians(30.0)
        _add_sector_shell(petals, ac, half, p_stations, 8.0, M['concrete'], M['concrete_dark'],
                          nseg=12)
        # radial armor panel seams and ribs
        for k in range(-2, 3):
            a = ac + k * math.radians(11.5)
            for i in range(len(p_stations) - 1):
                r0, z0 = p_stations[i]
                r1, z1 = p_stations[i + 1]
                dr, dz = r1 - r0, z1 - z0
                length = math.hypot(dr, dz)
                alpha = math.atan2(-dz, dr)
                _slope_box(petals, a, (r0 + r1) * 0.5, (z0 + z1) * 0.5, length * 0.96, 0.55, 0.55,
                           M['steel_dark'] if k % 2 == 0 else M['steel'], alpha, offset=0.08)
        # band trim rings on the slope (circumferential ribs)
        for bi in (1, 3, 5):
            r_b = 0.5 * (p_stations[bi][0] + p_stations[bi + 1][0])
            z_b = 0.5 * (p_stations[bi][1] + p_stations[bi + 1][1])
            r_a, z_a = p_stations[bi]
            r_c, z_c = p_stations[bi + 1]
            alpha = math.atan2(-(z_c - z_a), (r_c - r_a))
            for k in range(-5, 6):
                a = ac + k * math.radians(5.4)
                _slope_box(petals, a, r_b, z_b, 1.35, 11.4, 0.55, M['steel_light'], alpha,
                           offset=0.12)
        # large armor plates / vent doors / snow / lights on each band
        for i in range(len(p_stations) - 1):
            r0, z0 = p_stations[i]
            r1, z1 = p_stations[i + 1]
            dr, dz = r1 - r0, z1 - z0
            length = math.hypot(dr, dz)
            alpha = math.atan2(-dz, dr)
            rm, zm = (r0 + r1) * 0.5, (z0 + z1) * 0.5
            for k in (-1, 1):
                a = ac + k * math.radians(17.0)
                # alternate plate material, dark vent grille, snow patch
                if (i + k) % 3 == 0:
                    _slope_box(petals, a, rm, zm, length * 0.72, 12.0, 0.35, M['steel_dark'],
                               alpha, offset=0.25)
                    _slope_box(petals, a, rm, zm, length * 0.46, 8.6, 0.16, M['water_dark'],
                               alpha, offset=0.48)
                    for q in (-2.5, 0.0, 2.5):
                        aa = a + q / rm
                        _slope_box(petals, aa, rm, zm, length * 0.5, 0.28, 0.2, M['steel'],
                                   alpha, offset=0.58)
                elif (i * 2 + k) % 3 == 0:
                    _slope_box(petals, a, rm, zm, length * 0.66, 11.0, 0.28, M['steel'],
                               alpha, offset=0.22)
                    _slope_box(petals, a, rm, zm, length * 0.36, 6.4, 0.18, M['snow_cap'],
                               alpha, offset=0.42)
                else:
                    _slope_box(petals, a, rm, zm, length * 0.7, 11.5, 0.25, M['rust']
                               if (i + center_deg) % 2 else M['steel'], alpha, offset=0.2)
                # amber marker at mid slope
                if i in (2, 4) and k == 1:
                    petals.sphere(_radial(a + 0.12, rm, zm + 1.1), 0.42,
                                  M['lamp_amber'], segments=7, rings=4)
        # outer rim lip trim along the saucer edge
        for k in range(11):
            a = ac - half + 2 * half * (k + 0.5) / 11
            _slope_box(petals, a, 123.0, 10.0, 2.2, 11.5, 0.7, M['steel_dark'], 0.0, offset=0.45)
    obj_from_builder(petals, 'WEE_Engine_SaucerPetals', engine)

    # ---------------------------------------------------------------- 3. radial arms / buttresses
    arms = Builder()
    main_stations = [
        (54.0, 8.0, 64.0, 9.0),
        (68.0, 8.0, 60.0, 13.0),
        (84.0, 8.0, 49.0, 16.5),
        (103.0, 8.0, 36.5, 18.5),
        (124.0, 8.0, 23.0, 19.5),
        (146.0, 3.0, 12.0, 18.0),
        (166.0, 0.0, 4.5, 13.0),
    ]
    for deg in (45, 135, 225, 315):
        _radial_arm(arms, M, deg, main_stations, main=True)
    sec_stations = [
        (52.0, 8.0, 58.0, 6.0),
        (70.0, 8.0, 52.0, 9.0),
        (90.0, 8.0, 40.0, 11.0),
        (114.0, 8.0, 25.0, 11.0),
        (140.0, 3.0, 11.5, 9.0),
        (160.0, 0.0, 4.0, 6.0),
    ]
    for deg in (0, 90, 180):
        _radial_arm(arms, M, deg, sec_stations, main=False, top_mat=M['steel_dark'],
                    side_mat=M['concrete_dark'])
    # south bay framing pylons at both sides of the E canyon
    for deg in (241.0, 299.0):
        a = math.radians(deg)
        arms.box(_radial(a, 69.0, 31.0), (7.0, 5.0, 46.0), M['concrete_dark'], rot_z=a)
        arms.box(_radial(a, 71.5, 31.0), (1.0, 3.0, 38.0), M['steel'], rot_z=a)
        for zz in (14.0, 28.0, 42.0):
            arms.box(_radial(a, 72.5, zz), (3.2, 5.6, 1.2), M['steel_dark'], rot_z=a)
            arms.sphere(_radial(a, 74.0, zz + 2.0), 0.5, M['lamp_amber'], segments=7, rings=4)
        arms.box(_radial(a, 74.0, 55.0), (11.0, 7.0, 3.0), M['steel_dark'], rot_z=a)
    obj_from_builder(arms, 'WEE_Engine_RadialArms', engine)

    # ---------------------------------------------------------------- 4. lower crown / drum (ref 12-13)
    crown = Builder()
    # stepped lower drum rings
    crown.cylinder((0, 0, 63.0), 64.0, 10.0, M['concrete_dark'], segments=64)
    crown.cylinder((0, 0, 69.0), 68.0, 5.0, M['steel_dark'], segments=64)
    crown.cylinder((0, 0, 76.0), 60.5, 14.0, M['steel_dark'], segments=64)
    # trapezoid louver blocks around the foot
    _louver_ring(crown, M, 64.0, 67.5, 30, radial=5.2, tang=8.6, height=11.0,
                 frame_mat=M['steel'])
    # glowing band under foot
    for k in range(36):
        a = math.radians(k * 10.0)
        _arc_box(crown, a, 68.8, 72.3, 0.4, 5.4, 0.55, M['lamp_amber'] if k % 3 == 0 else M['steel_dark'])
    # neck flange rings
    crown.cylinder((0, 0, 88.0), 65.5, 6.0, M['steel'], segments=64)
    crown.cylinder((0, 0, 93.5), 68.5, 5.0, M['steel_dark'], segments=64)
    # vertical ribs around neck
    for k in range(36):
        a = math.radians(k * 10.0 + 5.0)
        _arc_box(crown, a, 60.8, 82.0, 2.0, 2.6, 12.0, M['steel'] if k % 3 else M['steel_light'])
    # wide brim / slotted vent ring (ref13)
    crown.cylinder((0, 0, 97.5), 72.0, 7.0, M['steel_dark'], segments=72)
    crown.cylinder((0, 0, 104.0), 73.5, 6.0, M['steel'], segments=72)
    crown.cylinder((0, 0, 108.0), 71.0, 2.6, M['steel_dark'], segments=72)
    for k in range(72):
        a = math.radians(k * 5.0 + 2.5)
        _arc_box(crown, a, 73.25, 99.8, 0.7, 3.6, 2.4, M['water_dark'] if k % 4 else M['rust'])
        _arc_box(crown, a, 73.5, 103.0, 0.45, 3.8, 0.45, M['steel_light'])
    # upper flared cup wall
    crown.cylinder((0, 0, 137.0), 56.0, 56.0, M['steel_dark'], segments=72, top_radius=65.5)
    # cup armor ribs
    for k in range(40):
        a = math.radians(k * 9.0 + 4.5)
        z0, z1 = 109.0, 164.0
        r0, r1 = 56.4, 65.9
        # slanted rib cylinders following cone surface
        p0 = _radial(a, r0 + 0.6, z0)
        p1 = _radial(a, r1 + 0.6, z1)
        crown.cylinder_between(p0, p1, 0.55 if k % 2 == 0 else 0.38,
                               M['steel'] if k % 4 else M['steel_light'], segments=6)
        _arc_box(crown, a, r0 + 1.0, 112.0, 2.2, 3.0, 6.0, M['steel_dark'])
        if k % 3 == 0:
            _arc_box(crown, a, 60.2, 126.0, 1.2, 2.0, 12.0, M['rust'])
    # X-braced lattice bays around lower-mid cup
    _x_brace_ring(crown, M, 112.0, 142.0, 57.6, 61.5, 24, radius=0.22, mat=M['steel_light'])
    _x_brace_ring(crown, M, 142.0, 160.0, 61.5, 65.2, 24, radius=0.18, mat=M['steel'])
    # row of vents / dark slots on the upper cup
    for k in range(32):
        a = math.radians(k * 11.25 + 5.6)
        _arc_box(crown, a, 62.2, 150.5, 1.0, 3.4, 6.5, M['glass_dark'])
        _arc_box(crown, a, 62.4, 150.5, 0.35, 0.6, 6.5, M['steel'])
    # top rim deck + crenellation
    crown.flat_ring((0, 0), 45.6, 62.5, 164.0, M['steel_dark'], segments=64)
    crown.flat_ring((0, 0), 48.0, 60.0, 164.15, M['floor_dark'], segments=64)
    _crenellation_ring(crown, M, 65.8, 168.5, 36, height=9.0, radial=2.6, skip_every=7,
                       alt_mats=(M['steel_dark'], M['steel']))
    # top deck details: hatches, pipes, lamps, snow
    for k in range(12):
        a = math.radians(k * 30.0 + 8.0)
        _arc_box(crown, a, 54.0, 164.6, 6.0, 6.0, 0.45, M['steel'] if k % 2 else M['steel_dark'])
        if k % 3 == 0:
            _arc_box(crown, a, 54.0, 164.9, 4.2, 4.2, 0.25, M['snow_cap'])
        crown.box(_radial(a, 50.5, 167.0), (0.6, 0.6, 3.6), M['rust'])
        crown.sphere(_radial(a, 50.5, 169.0), 0.35, M['lamp_cyan'] if k % 2 else M['lamp_amber'],
                     segments=7, rings=4)
    # dark under-crown shadow recess / supports between crown and petals
    for deg in (15, 30, 60, 75, 105, 120, 150, 165, 195, 210, 240, 300, 330, 345):
        a = math.radians(deg)
        crown.box(_radial(a, 63.0, 61.0), (6.0, 4.0, 8.0), M['steel_dark'], rot_z=a)
        crown.cylinder_between(_radial(a, 64.0, 58.0), _radial(a, 58.0, 66.0), 0.32,
                               M['steel_light'], segments=6)
    obj_from_builder(crown, 'WEE_Engine_LowerCrown', engine)

    # machinery arms / stabilizer pods around the brim (ref 13)
    carms = Builder()
    for deg in (30, 90, 150, 210, 270, 330):
        _machinery_arm(carms, M, math.radians(deg), 103.5, 62.0, 76.0, 87.0,
                       pod_size=(8.5, 7.6, 6.4), boom_h=2.8, boom_w=3.2)
    obj_from_builder(carms, 'WEE_Engine_CrownArms', engine)

    # ---------------------------------------------------------------- 5. tower shaft (z=164..470)
    shaft = Builder()
    shaft.cylinder((0, 0, 252.0), 45.5, 176.0, M['steel'], segments=64)
    shaft.cylinder((0, 0, 367.0), 44.8, 54.0, M['steel_dark'], segments=64)
    shaft.cylinder((0, 0, 434.0), 45.0, 82.0, M['steel'], segments=64)
    # 24 vertical ribs
    for i in range(24):
        a = math.radians(i * 15.0 + 3.75)
        mat = [M['steel_light'], M['steel'], M['steel_dark'], M['rust']][i % 4]
        z0, z1 = 170.0, 468.0
        shaft.box(_radial(a, 46.3, (z0 + z1) * 0.5), (2.2, 2.7, z1 - z0), mat, rot_z=a)
    # 8 external pipe bundles with clamps
    for i in range(8):
        a = math.radians(i * 45.0 + 22.5)
        mat = [M['rust'], M['steel_dark'], M['paint_blue'], M['steel']][i % 4]
        shaft.cylinder(_radial(a, 49.0, 318.0), 2.1, 300.0, mat, segments=12)
        for z in range(190, 470, 46):
            shaft.box(_radial(a, 48.7, float(z)), (5.0, 5.6, 1.5), M['steel_dark'], rot_z=a)
    # heavy collar rings / catwalks
    ring_levels = [196.0, 252.0, 310.0, 366.0, 420.0, 458.0]
    for j, z in enumerate(ring_levels):
        shaft.cylinder((0, 0, z), 50.5, 7.0, M['steel_dark'], segments=64)
        shaft.flat_ring((0, 0), 49.0, 54.0, z + 3.6, M['steel'], segments=48)
        shaft.flat_ring((0, 0), 53.4, 54.0, z + 3.6, M['steel_dark'], segments=48, thickness=1.2)
        for k in range(6):
            aa = math.radians(k * 60.0 + 30.0 + j * 15.0)
            shaft.sphere(_radial(aa, 52.5, z + 5.0), 0.62,
                         M['lamp_amber'] if k % 2 == 0 else M['lamp_cyan'], segments=7, rings=4)
        if j in (1, 3, 5):
            for k in range(4):
                aa = math.radians(k * 90.0 + 35.0 + j * 10.0)
                shaft.box(_radial(aa, 52.0, z + 3.95), (4.0, 5.0, 0.3), M['snow_cap'], rot_z=aa)
    # 4 cardinal truss spines / elevator shafts
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        shaft.box(_radial(a, 50.0, 318.0), (7.0, 4.0, 300.0), M['steel_dark'], rot_z=a)
        shaft.box(_radial(a, 53.3, 318.0), (1.0, 2.2, 292.0), M['steel_light'], rot_z=a)
        for z in range(190, 470, 34):
            shaft.box(_radial(a, 55.6, float(z)), (10.0, 1.0, 1.0), M['steel'], rot_z=a)
        for z in (210.0, 306.0, 412.0, 462.0):
            shaft.sphere(_radial(a, 52.5, z), 0.8, M['beacon_red'], segments=8, rings=5)
    # vertical ladders
    for deg in (60, 240):
        a = math.radians(deg)
        shaft.box(_radial(a, 50.6, 320.0), (0.25, 1.8, 290.0), M['steel_light'], rot_z=a)
        for z in range(180, 470, 12):
            shaft.box(_radial(a, 51.0, float(z)), (0.12, 1.5, 0.12), M['steel_dark'], rot_z=a)
    # south sign panel on the shaft (clear of pipes)
    shaft.box((0.0, -50.0, 230.0), (3.0, 8.0, 12.0), M['steel_dark'])
    shaft.box((0.0, -54.2, 230.0), (38.0, 0.8, 18.0), M['steel_dark'])
    shaft.box((0.0, -54.65, 230.0), (37.0, 0.12, 17.0), M['concrete_dark'])
    obj_from_builder(shaft, 'WEE_Engine_TowerShaft', engine)
    add_text('WEE_Engine_Sign_ENGINE07', 'ENGINE 07', (0.0, -54.9, 233.2), normal=(0, -1, 0),
             size=8.2, material=M['sign_white'], collection=engine, font='cn_bold', extrude=0.04)
    add_text('WEE_Engine_Sign_CN', '行星发动机 07 · UEG 联合政府', (0.0, -54.9, 224.6),
             normal=(0, -1, 0), size=2.7, material=M['sign_amber'], collection=engine,
             font='cn', extrude=0.03)

    # ---------------------------------------------------------------- 6. top injector head (ref 13 cup)
    head = Builder()
    head.cylinder((0, 0, 473.0), 50.0, 10.0, M['steel_dark'], segments=64, top_radius=56.0)
    head.cylinder((0, 0, 486.0), 58.0, 14.0, M['steel_dark'], segments=64)
    _louver_ring(head, M, 57.0, 487.0, 24, radial=4.6, tang=8.6, height=10.0,
                 frame_mat=M['steel'])
    # wide brim with vent slots
    head.cylinder((0, 0, 500.0), 65.0, 6.0, M['steel_dark'], segments=72)
    head.cylinder((0, 0, 506.0), 70.0, 6.0, M['steel'], segments=72)
    head.cylinder((0, 0, 510.5), 67.0, 2.6, M['steel_dark'], segments=72)
    for k in range(60):
        a = math.radians(k * 6.0 + 3.0)
        _arc_box(head, a, 70.2, 503.6, 0.65, 3.8, 2.4, M['water_dark'] if k % 3 else M['rust'])
        _arc_box(head, a, 70.4, 509.5, 0.4, 3.8, 0.42, M['steel_light'])
    # upper flared cup
    head.cylinder((0, 0, 548.0), 58.0, 74.0, M['steel_dark'], segments=72, top_radius=68.0)
    for k in range(40):
        a = math.radians(k * 9.0 + 4.5)
        z0, z1 = 512.0, 584.0
        r0, r1 = 58.2, 68.2
        head.cylinder_between(_radial(a, r0 + 0.4, z0), _radial(a, r1 + 0.4, z1), 0.5,
                              M['steel'] if k % 4 else M['steel_light'], segments=6)
        _arc_box(head, a, r0 + 0.8, 514.5, 2.4, 3.2, 6.0, M['steel_dark'])
        if k % 3 == 0:
            _arc_box(head, a, 62.5, 534.0, 1.2, 2.2, 14.0, M['rust'])
    _x_brace_ring(head, M, 516.0, 548.0, 59.0, 62.0, 24, radius=0.20, mat=M['steel_light'])
    _x_brace_ring(head, M, 548.0, 576.0, 62.0, 66.5, 24, radius=0.17, mat=M['steel'])
    # dark ventilation slots around upper cup
    for k in range(32):
        a = math.radians(k * 11.25 + 5.6)
        _arc_box(head, a, 64.8, 566.0, 0.9, 3.4, 6.0, M['glass_dark'])
        _arc_box(head, a, 65.0, 566.0, 0.3, 0.55, 6.0, M['steel'])
    # top deck and crenellated rim
    head.flat_ring((0, 0), 42.0, 66.5, 584.0, M['steel_dark'], segments=64)
    head.flat_ring((0, 0), 44.0, 64.0, 584.15, M['floor_dark'], segments=64)
    _crenellation_ring(head, M, 68.6, 588.5, 36, height=9.0, radial=2.5, skip_every=7,
                       alt_mats=(M['steel_dark'], M['steel']))
    for k in range(12):
        a = math.radians(k * 30.0 + 7.0)
        _arc_box(head, a, 54.0, 584.6, 5.6, 5.6, 0.4, M['steel'] if k % 2 else M['steel_dark'])
        if k % 3 == 1:
            _arc_box(head, a, 54.0, 584.9, 4.0, 4.0, 0.24, M['snow_cap'])
        head.sphere(_radial(a, 47.0, 587.0), 0.35, M['lamp_cyan'] if k % 2 else M['lamp_amber'],
                    segments=7, rings=4)
    # nozzle stack / cap up to 624
    head.cylinder((0, 0, 592.0), 52.0, 12.0, M['steel'], segments=64)
    head.cylinder((0, 0, 603.0), 47.0, 12.0, M['steel_dark'], segments=64)
    head.cylinder((0, 0, 613.5), 42.0, 11.0, M['steel_light'], segments=64)
    head.cylinder((0, 0, 620.5), 37.0, 4.0, M['steel_dark'], segments=64, top_radius=33.0)
    for k in range(24):
        a = math.radians(k * 15.0)
        _arc_box(head, a, 47.0, 603.0, 2.2, 3.0, 13.0, M['steel_dark'] if k % 2 else M['steel'])
        _arc_box(head, a, 41.6, 614.0, 1.8, 2.8, 8.0, M['steel_light'] if k % 3 else M['rust'])
    # glowing muzzle ring
    head.flat_ring((0, 0), 24.0, 32.6, 623.0, M['heat_metal'], segments=48)
    for k in range(32):
        a = math.radians(k * 11.25)
        head.box(_radial(a, 28.5, 622.6), (7.0, 1.6, 0.9), M['lamp_cyan'] if k % 4 == 0 else M['steel_dark'],
                 rot_z=a)
    # antennas and beacon tripods on top rim
    for deg in (20, 140, 260):
        a = math.radians(deg)
        head.cylinder(_radial(a, 57.0, 592.0), 0.45, 30.0, M['steel_light'], segments=8)
        head.sphere(_radial(a, 57.0, 607.5), 0.7, M['beacon_red'], segments=8, rings=5)
    obj_from_builder(head, 'WEE_Engine_Head', engine)

    # machinery arms on the top head (ref 13)
    harms = Builder()
    for deg in (45, 135, 225, 315):
        _machinery_arm(harms, M, math.radians(deg), 535.0, 62.0, 75.0, 85.0,
                       pod_size=(7.4, 6.8, 5.6), boom_h=2.5, boom_w=2.9)
    obj_from_builder(harms, 'WEE_Engine_HeadArms', engine)

    # ---------------------------------------------------------------- 7. plasma beam
    beam_start = 624.0
    top_z = 2450.0
    depth = top_z - beam_start
    outer_b = Builder()
    outer_b.cylinder((0, 0, 0), 30.0, depth, M['beam_outer'], segments=32, top_radius=48.0)
    obj_from_builder(outer_b, 'WEE_FX_BeamOuter', vfx, location=(0.0, 0.0, beam_start + depth * 0.5))
    core_b = Builder()
    core_b.cylinder((0, 0, 0), 11.0, depth, M['beam_core'], segments=24, top_radius=17.0)
    obj_from_builder(core_b, 'WEE_FX_BeamCore', vfx, location=(0.0, 0.0, beam_start + depth * 0.5))

    # ---------------------------------------------------------------- 8. E injector control ring (ref 14)
    build_injector_ring(M, C, engine)


def build_injector_ring(M, C, engine):
    e = Builder()
    cx, cy = 0.0, -55.0
    # main circular platform (R26) + concentric low walls
    e.cylinder((cx, cy, 8.2), 26.0, 0.4, M['steel_dark'], segments=64)
    e.cylinder((cx, cy, 8.43), 26.15, 0.06, M['steel'], segments=64)
    e.flat_ring((cx, cy), 24.4, 26.0, 8.47, M['paint_yellow'], segments=56)
    e.flat_ring((cx, cy), 22.0, 22.4, 8.47, M['steel_light'], segments=56)
    # outer ring wall R24.0..24.6
    e.flat_ring((cx, cy), 23.8, 24.5, 8.46, M['steel_dark'], segments=56, thickness=1.45)
    for k in range(36):
        a = math.radians(k * 10.0)
        p = (cx + 24.5 * math.cos(a), cy + 24.5 * math.sin(a), 9.25)
        e.box(p, (0.9, 2.2, 1.7), M['steel'] if k % 3 else M['rust'], rot_z=a)
        if k % 4 == 0:
            e.sphere((cx + 24.9 * math.cos(a), cy + 24.9 * math.sin(a), 10.25), 0.26,
                     M['lamp_amber'] if k % 8 == 0 else M['lamp_cyan'], segments=6, rings=4)
    # middle stepped ring wall R14.5..16.0
    e.flat_ring((cx, cy), 14.4, 16.0, 8.46, M['concrete_dark'], segments=56, thickness=3.2)
    e.flat_ring((cx, cy), 14.2, 16.2, 11.7, M['steel'], segments=56)
    for k in range(24):
        a = math.radians(k * 15.0 + 7.5)
        p = (cx + 15.2 * math.cos(a), cy + 15.2 * math.sin(a), 10.2)
        e.box(p, (1.6, 2.5, 3.4), M['steel_dark'] if k % 2 else M['concrete'], rot_z=a)
        if k % 3 == 0:
            e.box((cx + 15.25 * math.cos(a), cy + 15.25 * math.sin(a), 9.7),
                  (0.3, 1.5, 1.1), M['glass_dark'], rot_z=a)
    # inner ring wall R9.4..11.0
    e.flat_ring((cx, cy), 9.3, 11.0, 8.46, M['steel_dark'], segments=48, thickness=4.4)
    e.flat_ring((cx, cy), 9.0, 11.3, 12.9, M['steel_light'], segments=48)
    e.flat_ring((cx, cy), 9.35, 10.0, 12.95, M['paint_yellow'], segments=48)
    # pit floor, glowing annular grate, radial ribs
    e.cylinder((cx, cy, 8.52), 14.4, 0.16, M['heat_metal'], segments=48)
    e.flat_ring((cx, cy), 4.2, 9.0, 8.63, M['warm_core_out'], segments=40)
    e.flat_ring((cx, cy), 5.2, 8.2, 8.85, M['warm_core'], segments=40)
    for k in range(12):
        a = math.radians(k * 30.0 + 15.0)
        e.box((cx + 5.8 * math.cos(a), cy + 5.8 * math.sin(a), 9.05),
              (7.2, 0.42, 0.85), M['steel_dark'], rot_z=a)
        e.box((cx + 12.7 * math.cos(a), cy + 12.7 * math.sin(a), 9.4),
              (3.0, 0.5, 1.2), M['rust'] if k % 2 else M['steel'], rot_z=a)
    # central injector column with flanges and glowing bands
    e.cylinder((cx, cy, 17.4), 2.45, 18.0, M['heat_metal'], segments=28)
    for zf in (11.5, 16.5, 21.5, 25.5):
        e.cylinder((cx, cy, zf), 3.35, 0.9, M['steel_dark'] if zf % 5 != 0 else M['steel'], segments=24)
        e.flat_ring((cx, cy), 2.7, 3.35, zf + 0.5, M['paint_yellow'] if zf == 21.5 else M['steel_light'],
                    segments=24)
    for zg in (13.5, 18.8, 23.5):
        e.cylinder((cx, cy, zg), 2.58, 1.5, M['warm_core'], segments=28)
        for k in range(8):
            a = math.radians(k * 45.0)
            e.box((cx + 2.95 * math.cos(a), cy + 2.95 * math.sin(a), zg), (0.5, 0.45, 1.5),
                  M['steel_dark'], rot_z=a)
    e.cylinder((cx, cy, 27.4), 3.9, 1.8, M['steel_dark'], segments=28, top_radius=2.9)
    e.cylinder((cx, cy, 28.35), 2.5, 0.25, M['warm_core'], segments=24)
    # service ladders on column
    e.box((cx - 2.7, cy + 0.4, 17.5), (0.25, 1.6, 16.0), M['steel_light'])
    # radial service pipes from column to middle ring
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        p0 = (cx + 3.2 * math.cos(a), cy + 3.2 * math.sin(a), 10.4)
        p1 = (cx + 14.3 * math.cos(a), cy + 14.3 * math.sin(a), 10.4)
        e.cylinder_between(p0, p1, 0.5, [M['rust'], M['paint_orange'], M['steel'], M['paint_blue']][k % 4],
                           segments=10)
        e.cylinder_between((p0[0], p0[1], 10.4), (p0[0], p0[1], 12.4), 0.68, M['steel_dark'], segments=10)
    # bridge across the shaft (ref 14): two spans + central ring around column
    dz_bridge = 20.4
    deck_top = 21.2
    for (x0, x1) in ((-25.6, -4.6), (4.6, 25.6)):
        xm = (x0 + x1) * 0.5
        ln = x1 - x0
        e.box((xm, cy, dz_bridge + 0.35), (ln, 5.2, 0.45), M['steel_dark'])
        e.box((xm, cy, dz_bridge + 0.62), (ln - 0.5, 4.2, 0.10), M['steel'])
        # side trusses + railings
        for sy in (-2.65, 2.65):
            y = cy + sy
            e.cylinder_between((x0, y, dz_bridge + 1.05), (x1, y, dz_bridge + 1.05), 0.11,
                               M['paint_yellow'], segments=6)
            e.cylinder_between((x0, y, dz_bridge + 0.62), (x1, y, dz_bridge + 0.62), 0.07,
                               M['steel'], segments=6)
            n = max(2, int(ln / 2.6))
            for i in range(n + 1):
                x = x0 + ln * i / n
                e.box((x, y, dz_bridge + 0.85), (0.12, 0.12, 1.5), M['paint_yellow'])
            # bottom chord + diagonal truss below deck
            yb = cy + sy * 0.86
            e.cylinder_between((x0, yb, dz_bridge - 1.3), (x1, yb, dz_bridge - 1.3), 0.10,
                               M['steel_dark'], segments=6)
            n2 = max(2, int(ln / 3.4))
            for i in range(n2):
                xa = x0 + ln * i / n2
                xb = x0 + ln * (i + 1) / n2
                if i % 2 == 0:
                    e.cylinder_between((xa, yb, dz_bridge - 1.3), (xb, yb, dz_bridge + 0.2), 0.08,
                                       M['steel_light'], segments=5)
                else:
                    e.cylinder_between((xa, yb, dz_bridge + 0.2), (xb, yb, dz_bridge - 1.3), 0.08,
                                       M['steel_light'], segments=5)
        # end support columns down to platform
        for sx in (x0, x1):
            if abs(sx) > 20.0:
                e.box((sx, cy, 14.6), (1.0, 1.0, 12.4), M['steel_dark'])
                e.box((sx, cy, 8.9), (2.0, 2.0, 0.9), M['concrete_dark'])
                for sy in (-2.7, 2.7):
                    e.cylinder_between((sx, cy + sy, 12.0), (sx + (1.8 if sx > 0 else -1.8), cy + sy * 0.6, 19.8),
                                       0.10, M['steel_light'], segments=5)
    # central bridge ring around column
    e.flat_ring((cx, cy), 3.6, 6.6, dz_bridge, M['steel_dark'], segments=36, thickness=0.55)
    e.flat_ring((cx, cy), 6.2, 6.6, dz_bridge + 0.55, M['paint_yellow'], segments=36, thickness=0.9)
    for k in range(10):
        a = math.radians(k * 36.0)
        e.box((cx + 6.4 * math.cos(a), cy + 6.4 * math.sin(a), dz_bridge + 1.05),
              (0.12, 0.12, 1.2), M['paint_yellow'])
    # control cabinets (kept clear of the south-east camera sightline)
    for (ang_deg, colmat) in ((190, 'paint_orange'), (218, 'paint_blue'), (248, 'paint_orange'),
                              (32, 'paint_blue')):
        aa = math.radians(ang_deg)
        r = 20.6
        x, y = cx + r * math.cos(aa), cy + r * math.sin(aa)
        e.box((x, y, 9.85), (2.6, 4.2, 2.9), M[colmat], rot_z=aa + math.pi / 2)
        e.box((x, y, 11.42), (2.3, 3.6, 0.12), M['steel_dark'], rot_z=aa + math.pi / 2)
        e.box((x + 1.28 * math.cos(aa), y + 1.28 * math.sin(aa), 10.3),
              (0.08, 2.2, 1.25), M['screen_cyan'], rot_z=aa + math.pi / 2)
        e.box((x - 1.28 * math.cos(aa), y - 1.28 * math.sin(aa), 10.3),
              (0.08, 2.0, 1.0), M['screen_amber'], rot_z=aa + math.pi / 2)
        for zz in (9.1, 11.0):
            e.box((x + 1.32 * math.cos(aa), y + 1.32 * math.sin(aa), zz),
                  (0.05, 1.6, 0.08), M['steel_dark'], rot_z=aa + math.pi / 2)
    # overhead E sign on a light frame above the bridge
    for sx in (-7.2, 7.2):
        e.box((sx, cy - 2.6, 23.1), (0.35, 0.35, 4.0), M['steel_dark'])
    e.box((0.0, cy - 2.6, 24.8), (15.8, 0.35, 2.0), M['steel_dark'])
    e.box((0.0, cy - 2.82, 24.8), (14.8, 0.12, 1.5), M['concrete_dark'])
    obj_from_builder(e, 'WEE_Engine_InjectorRing', engine)
    add_text('WEE_E_Sign', 'E 喷射控制环 / INJECTOR CONTROL', (0.0, cy - 2.94, 24.8),
             normal=(0, -1, 0), size=0.92, material=M['sign_white'], collection=engine,
             font='cn', extrude=0.02)
