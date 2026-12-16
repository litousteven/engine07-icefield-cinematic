"""Hero planetary engine: base, buttresses, collar, tower, head, beam, E injector ring."""

import math

import bpy

from wee_common import Builder, obj_from_builder, add_text, add_point_light


def _radial(angle, r, z=0.0, lateral=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    return (r * ca - lateral * sa, r * sa + lateral * ca, z)


def build_engine(M, C):
    engine = C['WEE_10_Engine']
    vfx = C['WEE_70_VFX']

    # ================================================================ base plinth + buttresses
    b = Builder()
    # plinth R130, top exactly at +8.0 m
    b.cylinder((0, 0, 3.6), 130.0, 7.2, M['concrete'], segments=72)
    b.cylinder((0, 0, 7.6), 130.15, 0.8, M['concrete_dark'], segments=72)
    # deck edge hazard ring
    b.flat_ring((0, 0), 126.0, 127.2, 8.015, M['paint_yellow'], segments=72)
    # radial deck seams / expansion lines
    for k in range(16):
        a = math.radians(k * 22.5)
        if k % 4 == 0:
            # keep the four ramp approaches (south, east, west) clean-ish
            if k in (0, 8, 12):
                continue
        p = _radial(a, 105.0, 8.02)
        b.box(p, (44.0, 0.35, 0.03), M['steel_dark'], rot_z=a)
    # drain grates / deck boxes around south service bay
    for (x, y) in [(-28, -112), (28, -112), (-55, -92), (55, -92), (-88, -70), (88, -70),
                   (-102, -20), (102, -20), (-92, 52), (92, 52)]:
        b.box((x, y, 8.03), (4.2, 2.6, 0.08), M['steel'], rot_z=math.atan2(y, x))
        for t in range(4):
            b.box((x + (t - 1.5) * 0.85 * math.cos(math.atan2(y, x) + 1.5708),
                   y + (t - 1.5) * 0.85 * math.sin(math.atan2(y, x) + 1.5708), 8.08),
                  (0.25, 2.2, 0.05), M['water_dark'],
                  rot_z=math.atan2(y, x))
    # ejector bay approach plating, hazard ring, deck snow and repair kit
    b.flat_ring((0.0, -55.0), 25.2, 26.6, 8.025, M['paint_yellow'], segments=56)
    for (px, py, sx, sy, ang) in ((22.0, -76.0, 10.0, 6.0, -0.5), (-26.0, -64.0, 8.0, 5.0, 0.6),
                                  (0.0, -106.0, 12.0, 5.0, 0.0)):
        b.box((px, py, 8.04), (sx, sy, 0.06), M['steel_dark'], rot_z=ang)
        for k in range(3):
            b.box((px + (k - 1) * sx * 0.3 * math.cos(ang),
                   py + (k - 1) * sx * 0.3 * math.sin(ang), 8.075),
                  (0.25, sy * 0.86, 0.03), M['steel'], rot_z=ang)
    for (px, py, sx, sy, ang) in ((-36.0, -98.0, 16.0, 4.0, 0.4), (36.0, -99.0, 14.0, 4.0, -0.35),
                                  (-22.0, -118.0, 10.0, 3.0, 0.0), (24.0, -119.0, 12.0, 3.6, 0.0),
                                  (-44.0, -52.0, 12.0, 4.0, 0.5), (44.0, -52.0, 11.0, 3.5, -0.5)):
        b.box((px, py, 8.09), (sx, sy, 0.26), M['snow_cap'], rot_z=ang)

    # four massive radial buttresses (45/135/225/315 degrees)
    stations = [
        (54.0, 8.0, 64.0, 12.0),
        (68.0, 8.0, 58.0, 16.0),
        (86.0, 8.0, 46.0, 19.0),
        (108.0, 8.0, 32.0, 20.0),
        (130.0, 0.0, 18.0, 20.0),
        (154.0, 0.0, 8.0, 16.0),
        (174.0, 0.0, 4.0, 11.0),
    ]
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        b.prism(stations, a, M['concrete'])
        # steel spine pipes / rails on top of the buttress
        spine = [(62, 64.5), (70, 58.5), (86, 47.0), (108, 33.0), (130, 19.0), (154, 9.0), (174, 5.0)]
        for lat in (-6.0, 0.0, 6.0):
            for i in range(len(spine) - 1):
                r0, z0 = spine[i]
                r1, z1 = spine[i + 1]
                p0 = _radial(a, r0, z0 + 1.2, lat)
                p1 = _radial(a, r1, z1 + 1.2, lat)
                mat = M['steel_dark'] if lat == 0.0 else M['steel']
                b.cylinder_between(p0, p1, 1.15 if lat == 0 else 0.85, mat,
                                   segments=10)
        # cross ribs / vent boxes along buttress
        for r, ztop, hw in ((82, 48.5, 19.0), (106, 34.0, 20.0), (128, 19.0, 20.0)):
            p = _radial(a, r, ztop + 0.9)
            b.box(p, (4.0, hw * 1.8, 1.8), M['steel_dark'], rot_z=a)
            if r == 82:
                p2 = _radial(a, r, ztop + 4.0, -10.0 * 0.7)
                b.box(p2, (7.0, 5.0, 3.2), M['heat_metal'], rot_z=a)
                p3 = _radial(a, r, ztop + 4.0, 10.0 * 0.7)
                b.box(p3, (7.0, 5.0, 3.2), M['steel_dark'], rot_z=a)
        # inspection door at toe
        p = _radial(a, 172.5, 2.8)
        b.box(p, (1.2, 9.0, 4.8), M['steel_dark'], rot_z=a)
        b.box(_radial(a, 173.2, 5.35), (0.3, 10.0, 0.5), M['paint_yellow'], rot_z=a)
        b.box(_radial(a, 173.2, 0.45), (0.3, 10.0, 0.6), M['paint_yellow'], rot_z=a)
        # anchor blocks
        p = _radial(a, 166.0, 2.0)
        b.box(p, (12.0, 30.0, 4.0), M['concrete_dark'], rot_z=a)
        b.box(_radial(a, 166.0, 4.25), (6.0, 24.0, 0.5), M['steel_dark'], rot_z=a)
        # amber inspection lamps on the slope
        for r, zz, lat in ((96.0, 40.5, -13.0), (120.0, 26.5, 13.0), (146.0, 12.5, -10.0)):
            b.sphere(_radial(a, r, zz, lat), 0.85, M['lamp_amber'], segments=8, rings=5)
        # red beacon at outer edge
        b.sphere(_radial(a, 154.0, 11.0, 0.0), 1.0, M['beacon_red'], segments=8, rings=5)
    # two side bays / vents at N and S-NE/S-NW around collar gap sides
    obj_from_builder(b, 'WEE_Engine_BaseButtresses', engine)

    # ================================================================ collar ring (gap at south for E bay)
    c = Builder()
    gap_start, gap_end = 238.0, 302.0
    seg_step = 4.0
    nseg = int(round(360.0 / seg_step))
    for i in range(nseg):
        a0 = i * seg_step
        mid = a0 + seg_step * 0.5
        if gap_start <= mid <= gap_end:
            continue
        a = math.radians(mid)
        arc = math.radians(seg_step) * 74.5 + 0.4
        # main body of collar 8..34
        c.box(_radial(a, 74.0, 21.0), (20.0, arc, 26.0), M['steel_dark'], rot_z=a)
        # outer cladding panels (alternating)
        if i % 3 == 0:
            c.box(_radial(a, 84.2, 22.0), (1.0, arc * 0.86, 19.0), M['steel'], rot_z=a)
        elif i % 7 == 1:
            c.box(_radial(a, 84.2, 20.0), (1.0, arc * 0.7, 15.0), M['rust'], rot_z=a)
        # top ring plate
        c.box(_radial(a, 74.0, 34.6), (21.0, arc, 1.2), M['steel'], rot_z=a)
        # every ~12 degrees: rib + vent + amber lamp
        if i % 3 == 0:
            c.box(_radial(a, 85.0, 22.0), (3.0, 2.4, 25.0), M['steel'], rot_z=a)
            c.box(_radial(a, 69.0, 18.0), (1.2, 2.8, 12.0), M['heat_metal'], rot_z=a)
            c.sphere(_radial(a, 86.0, 31.2), 0.75, M['lamp_amber'], segments=8, rings=5)
        if i % 9 == 2:
            c.box(_radial(a, 74.0, 35.5), (14.0, arc * 0.6, 0.45), M['snow_cap'], rot_z=a)
    # heavy end pylons framing the south E bay
    for deg in (gap_start, gap_end):
        a = math.radians(deg)
        c.box(_radial(a, 77.0, 23.0), (19.0, 8.0, 30.0), M['concrete_dark'], rot_z=a)
        c.box(_radial(a, 86.0, 24.0), (2.2, 9.5, 24.0), M['steel'], rot_z=a)
        c.box(_radial(a, 86.5, 36.5), (3.2, 10.0, 1.0), M['paint_yellow'], rot_z=a)
        c.sphere(_radial(a, 87.0, 33.0), 0.9, M['beacon_red'], segments=8, rings=5)
    # outer radial modules around collar every 15 degrees (outside gap)
    for k in range(24):
        deg = k * 15.0 + 7.5
        if gap_start - 8 <= deg <= gap_end + 8:
            continue
        a = math.radians(deg)
        c.box(_radial(a, 89.0, 18.0), (8.0, 4.4, 14.0), M['steel_dark'], rot_z=a)
        c.box(_radial(a, 93.2, 19.0), (0.5, 3.2, 8.0), M['glass_dark'], rot_z=a)
        c.box(_radial(a, 89.0, 25.4), (8.5, 4.8, 0.5), M['steel'], rot_z=a)
        c.box(_radial(a, 89.0, 25.95), (6.5, 3.5, 0.35), M['snow_cap'], rot_z=a)
    obj_from_builder(c, 'WEE_Engine_Collar', engine)

    # ================================================================ tower shaft + rings + pipe bundles
    t = Builder()
    # segmented main shaft (R~45) from deck +8 to head 420
    t.cylinder((0, 0, 68.0), 45.5, 120.0, M['steel'], segments=64)
    t.cylinder((0, 0, 232.0), 44.6, 208.0, M['steel_dark'], segments=64)
    t.cylinder((0, 0, 372.0), 45.0, 72.0, M['steel'], segments=64)
    # 24 vertical ribs
    for i in range(24):
        a = math.radians(i * 15.0 + 3.75)
        mat = [M['steel_light'], M['steel'], M['steel_dark'], M['rust']][i % 4]
        z0, z1 = 12.0, 420.0
        if i % 5 == 0:
            # leave some gaps for service platforms
            z1 = 405.0
        p = _radial(a, 46.2, (z0 + z1) * 0.5)
        t.box(p, (2.2, 2.6, z1 - z0), mat, rot_z=a)
    # 8 external pipe bundles
    for i in range(8):
        a = math.radians(i * 45.0 + 22.5)
        p = _radial(a, 48.6, 215.0)
        mat = [M['rust'], M['steel_dark'], M['paint_blue'], M['steel']][i % 4]
        t.cylinder(p, 2.2, 375.0, mat, segments=12)
        # clamps every 48m
        for z in range(50, 410, 48):
            pc = _radial(a, 48.2, z)
            t.box(pc, (5.2, 5.6, 1.4), M['steel_dark'], rot_z=a)
    # horizontal rings / flanges and maintenance platforms
    ring_levels = [90.0, 156.0, 232.0, 308.0, 378.0, 424.0]
    for j, z in enumerate(ring_levels):
        t.cylinder((0, 0, z), 49.0, 5.5, M['steel_dark'], segments=64)
        t.flat_ring((0, 0), 49.0, 53.0, z + 2.8, M['steel'], segments=48)
        t.flat_ring((0, 0), 52.4, 53.0, z + 2.8, M['steel_dark'], segments=48, thickness=1.15)
        # deck lamps and snow patches
        for k in range(6):
            aa = math.radians(k * 60.0 + 30.0 + j * 15.0)
            p = _radial(aa, 51.5, z + 4.2)
            t.sphere(p, 0.7, M['lamp_amber'] if k % 2 == 0 else M['lamp_cyan'],
                     segments=8, rings=5)
        if j in (1, 3, 5):
            for k in range(4):
                aa = math.radians(k * 90.0 + 35.0 + j * 10.0)
                t.box(_radial(aa, 51.0, z + 3.15), (4.0, 5.0, 0.35), M['snow_cap'], rot_z=aa)
    # 4 cardinal truss towers / elevator spines
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        t.box(_radial(a, 49.5, 214.0), (7.0, 4.0, 412.0), M['steel_dark'], rot_z=a)
        t.box(_radial(a, 52.8, 214.0), (1.0, 2.4, 400.0), M['steel_light'], rot_z=a)
        # horizontal outriggers
        for z in range(36, 420, 36):
            t.box(_radial(a, 55.2, z), (10.0, 1.0, 1.0), M['steel'], rot_z=a)
        # red beacons and warning heads
        for z in (110.0, 208.0, 330.0, 418.0):
            t.sphere(_radial(a, 52.0, z + 5.0), 0.85, M['beacon_red'], segments=8, rings=5)
    # vertical service ladders (thin rails) on two sides
    for deg in (60, 240):
        a = math.radians(deg)
        t.box(_radial(a, 50.6, 150.0), (0.25, 1.8, 280.0), M['steel_light'], rot_z=a)
        for z in range(20, 300, 12):
            t.box(_radial(a, 51.0, z), (0.12, 1.5, 0.12), M['steel_dark'], rot_z=a)
    # tower sign panel (south face, above collar)
    t.box((0.0, -48.6, 152.0), (2.0, 5.0, 12.0), M['steel_dark'])
    t.box((0.0, -53.4, 152.0), (38.0, 0.8, 18.0), M['steel_dark'])
    t.box((0.0, -53.85, 152.0), (37.0, 0.12, 17.0), M['concrete_dark'])
    obj_from_builder(t, 'WEE_Engine_TowerShaft', engine)
    add_text('WEE_Engine_Sign_ENGINE07', 'ENGINE 07', (0.0, -54.1, 155.2), normal=(0, -1, 0),
             size=8.2, material=M['sign_white'], collection=engine, font='cn_bold', extrude=0.04)
    add_text('WEE_Engine_Sign_CN', '行星发动机 07 · UEG 联合政府', (0.0, -54.1, 146.6),
             normal=(0, -1, 0), size=2.7, material=M['sign_amber'], collection=engine,
             font='cn', extrude=0.03)

    # ================================================================ tower head / injector crown
    h = Builder()
    tiers = [
        (420.0, 446.0, 54.0, M['steel_dark']),
        (446.0, 484.0, 61.0, M['steel']),
        (484.0, 493.0, 72.0, M['steel_dark']),
        (493.0, 548.0, 70.0, M['steel_dark']),
        (548.0, 557.0, 76.0, M['steel_light']),
        (557.0, 585.0, 64.0, M['steel']),
        (585.0, 607.0, 53.0, M['steel_dark']),
        (607.0, 615.0, 46.0, M['steel_light']),
        (615.0, 624.0, 42.0, M['steel_dark']),
    ]
    for z0, z1, rad, mat in tiers:
        h.cylinder((0, 0, (z0 + z1) * 0.5), rad, z1 - z0, mat, segments=72)
    # 48 radial ribs around the main head
    for i in range(48):
        deg = i * 7.5
        a = math.radians(deg)
        mat = M['steel_light'] if i % 3 == 0 else (M['steel'] if i % 3 == 1 else M['steel_dark'])
        h.box(_radial(a, 70.5, 520.5), (4.2, 5.0, 54.0), mat, rot_z=a)
        if i % 2 == 0:
            h.box(_radial(a, 70.6, 466.0), (3.4, 4.2, 36.0), M['steel'], rot_z=a)
        if i % 6 == 1:
            h.box(_radial(a, 70.0, 522.0), (1.2, 2.6, 23.0), M['glass_dark'], rot_z=a)
    # 4 heavy maintenance arms on the head
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        h.box(_radial(a, 80.0, 520.0), (20.0, 11.0, 12.0), M['steel'], rot_z=a)
        h.box(_radial(a, 89.0, 524.0), (4.0, 5.0, 18.0), M['steel_dark'], rot_z=a)
        h.box(_radial(a, 86.0, 507.0), (16.0, 1.4, 1.4), M['steel_dark'], rot_z=a)
        h.sphere(_radial(a, 91.0, 532.0), 1.2, M['lamp_amber'], segments=8, rings=5)
    # ring of indicator lamps around head tiers
    for z, rad, count in ((493.0, 72.6, 36), (558.0, 77.0, 40), (616.0, 47.0, 24), (440.0, 55.0, 24)):
        for k in range(count):
            aa = math.radians(k * 360.0 / count)
            mat = M['lamp_amber'] if k % 5 == 0 else (M['lamp_cyan'] if k % 5 == 2 else None)
            if mat is None:
                continue
            h.sphere(_radial(aa, rad, z), 0.72 if z < 600 else 0.55, mat, segments=8, rings=5)
    # top crown / nozzle glow
    h.cylinder((0, 0, 623.0), 38.0, 1.2, M['heat_metal'], segments=64, top_radius=33.0)
    for k in range(16):
        aa = math.radians(k * 22.5)
        h.box(_radial(aa, 36.0, 623.8), (7.0, 2.0, 1.0), M['steel_dark'], rot_z=aa)
    # antennas on head top rim
    for deg in (20, 140, 260):
        a = math.radians(deg)
        h.cylinder(_radial(a, 58.0, 590.0), 0.45, 34.0, M['steel_light'], segments=8)
        h.sphere(_radial(a, 58.0, 607.5), 0.7, M['beacon_red'], segments=8, rings=5)
    obj_from_builder(h, 'WEE_Engine_Head', engine)

    # ================================================================ plasma beam
    outer_b = Builder()
    depth = 2450.0 - 620.0
    outer_b.cylinder((0, 0, 0), 30.0, depth, M['beam_outer'], segments=32, top_radius=48.0)
    obj_from_builder(outer_b, 'WEE_FX_BeamOuter', vfx, location=(0.0, 0.0, 620.0 + depth * 0.5))
    core_b = Builder()
    core_b.cylinder((0, 0, 0), 11.0, depth, M['beam_core'], segments=24, top_radius=17.0)
    obj_from_builder(core_b, 'WEE_FX_BeamCore', vfx, location=(0.0, 0.0, 620.0 + depth * 0.5))

    # ================================================================ E injector control ring
    build_injector_ring(M, C, engine)


def build_injector_ring(M, C, engine):
    e = Builder()
    cx, cy = 0.0, -55.0
    # circular service platform R24 on the deck
    e.cylinder((cx, cy, 8.25), 24.0, 0.5, M['steel_dark'], segments=64)
    e.cylinder((cx, cy, 8.52), 24.2, 0.08, M['steel'], segments=64)
    e.flat_ring((cx, cy), 22.3, 24.0, 8.57, M['paint_yellow'], segments=48)
    e.flat_ring((cx, cy), 17.5, 17.8, 8.57, M['steel_light'], segments=48)
    # central injector well
    e.cylinder((cx, cy, 9.55), 7.6, 2.4, M['concrete_dark'], segments=40)
    e.flat_ring((cx, cy), 5.4, 7.6, 10.78, M['steel'], segments=40)
    e.flat_ring((cx, cy), 7.6, 8.15, 10.78, M['paint_yellow'], segments=40)
    e.cylinder((cx, cy, 9.75), 5.0, 2.8, M['warm_core'], segments=40)
    e.cylinder((cx, cy, 9.35), 6.0, 1.9, M['warm_core_out'], segments=40)
    # heat fins / injector ring segments around the well
    for k in range(16):
        aa = math.radians(k * 22.5)
        e.box((cx + 8.8 * math.cos(aa), cy + 8.8 * math.sin(aa), 10.2),
              (1.8, 1.4, 3.4), M['heat_metal'] if k % 2 == 0 else M['steel_dark'],
              rot_z=aa)
        e.sphere((cx + 6.4 * math.cos(aa), cy + 6.4 * math.sin(aa), 11.0), 0.25,
                 M['lamp_amber'], segments=6, rings=4)
    # 6 radial pipe runs from the well to the tower / surrounding modules
    for k in range(8):
        aa = math.radians(k * 45.0 + 22.5)
        p0 = (cx + 8.4 * math.cos(aa), cy + 8.4 * math.sin(aa), 9.7)
        p1 = (cx + 19.0 * math.cos(aa), cy + 19.0 * math.sin(aa), 9.7)
        mat = [M['rust'], M['paint_orange'], M['steel'], M['paint_blue']][k % 4]
        e.cylinder_between(p0, p1, 0.85, mat, segments=12)
        e.cylinder_between((p0[0], p0[1], 9.7), (p0[0], p0[1], 12.22), 1.05, M['steel_dark'], segments=12)
        # little support feet
        e.box(((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, 8.85),
              (2.4, 1.0, 1.5), M['steel_dark'], rot_z=aa)
        if k % 2 == 0:
            # valve handwheel
            vp = (cx + 14.0 * math.cos(aa), cy + 14.0 * math.sin(aa), 11.3)
            e.cylinder(vp, 1.25, 0.25, M['paint_red'], segments=16, axis='Z')
            e.cylinder((vp[0], vp[1], 11.45), 0.22, 0.55, M['steel_light'], segments=8)
    # control cabinets around the ring (leave south camera-side open)
    for (ang_deg, colmat) in ((195, 'paint_orange'), (220, 'paint_blue'), (250, 'paint_orange'), (35, 'paint_blue')):
        aa = math.radians(ang_deg)
        r = 19.5
        x, y = cx + r * math.cos(aa), cy + r * math.sin(aa)
        e.box((x, y, 9.9), (2.6, 4.2, 3.1), M[colmat], rot_z=aa + math.pi / 2)
        e.box((x, y, 11.52), (2.2, 3.4, 0.08), M['steel_dark'], rot_z=aa + math.pi / 2)
        # screen panel on cabinet face (toward outside)
        e.box((x + 1.28 * math.cos(aa), y + 1.28 * math.sin(aa), 10.4),
              (0.08, 2.2, 1.3), M['screen_cyan'], rot_z=aa + math.pi / 2)
    # gantry arch / hoist over the injector well
    for sx in (-1.0, 1.0):
        e.box((sx * 11.5, cy, 14.5), (1.2, 1.6, 12.0), M['steel_dark'])
        e.box((sx * 11.5, cy, 8.9), (2.2, 2.6, 1.0), M['concrete_dark'])
        e.box((sx * 11.5, cy, 20.0), (1.4, 1.6, 0.7), M['paint_yellow'])
    e.box((0.0, cy, 20.5), (25.0, 1.8, 1.5), M['steel_dark'])
    e.box((0.0, cy, 21.35), (25.0, 1.8, 0.25), M['paint_yellow'])
    # trolley + cable + hook
    e.box((3.5, cy, 19.3), (2.8, 2.3, 1.6), M['paint_orange'])
    e.cylinder((3.5, cy, 16.7), 0.12, 3.8, M['steel_dark'], segments=6)
    e.box((3.5, cy, 14.5), (0.9, 0.6, 0.9), M['steel'])
    # guard rails around southern half of platform
    for k in range(13):
        aa = math.radians(200.0 + k * 11.5)
        px, py = cx + 23.3 * math.cos(aa), cy + 23.3 * math.sin(aa)
        e.box((px, py, 9.2), (0.14, 0.14, 1.3), M['paint_yellow'])
        if k < 12:
            aa2 = math.radians(200.0 + (k + 0.5) * 11.5)
            rmid = 23.3
            seg_len = math.radians(11.5) * 23.3
            e.box((cx + rmid * math.cos(aa2), cy + rmid * math.sin(aa2), 9.85),
                  (0.1, seg_len, 0.1), M['paint_yellow'], rot_z=aa2 + math.pi / 2)
            e.box((cx + rmid * math.cos(aa2), cy + rmid * math.sin(aa2), 9.45),
                  (0.08, seg_len, 0.08), M['steel'], rot_z=aa2 + math.pi / 2)
    # signs
    e.box((0.0, cy - 1.02, 20.5), (18.0, 0.12, 2.0), M['steel_dark'])
    obj_from_builder(e, 'WEE_Engine_InjectorRing', engine)
    add_text('WEE_E_Sign', 'E 喷射控制环 / INJECTOR CONTROL', (0.0, cy - 1.12, 20.5),
             normal=(0, -1, 0), size=1.05, material=M['sign_white'], collection=engine,
             font='cn', extrude=0.02)
