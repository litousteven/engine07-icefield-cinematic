"""Base structures, checkpoint, pump hall, control bunker, hangar, evac shaft, outpost A."""

import math

import bpy

from wee_common import Builder, obj_from_builder, add_text


# ------------------------------------------------------------------ helpers
def wall_x(B, x0, x1, y, th, z0, z1, mat, openings=()):
    opens = sorted(openings, key=lambda o: o[0])
    cur = x0
    for (u0, u1, v0, v1) in opens:
        if u0 > cur:
            B.box(((cur + u0) * 0.5, y, (z0 + z1) * 0.5), (u0 - cur, th, z1 - z0), mat)
        if v0 > z0:
            B.box(((u0 + u1) * 0.5, y, (z0 + v0) * 0.5), (u1 - u0, th, v0 - z0), mat)
        if v1 < z1:
            B.box(((u0 + u1) * 0.5, y, (v1 + z1) * 0.5), (u1 - u0, th, z1 - v1), mat)
        cur = max(cur, u1)
    if cur < x1:
        B.box(((cur + x1) * 0.5, y, (z0 + z1) * 0.5), (x1 - cur, th, z1 - z0), mat)


def wall_y(B, x, y0, y1, th, z0, z1, mat, openings=()):
    opens = sorted(openings, key=lambda o: o[0])
    cur = y0
    for (u0, u1, v0, v1) in opens:
        if u0 > cur:
            B.box((x, (cur + u0) * 0.5, (z0 + z1) * 0.5), (th, u0 - cur, z1 - z0), mat)
        if v0 > z0:
            B.box((x, (u0 + u1) * 0.5, (z0 + v0) * 0.5), (th, u1 - u0, v0 - z0), mat)
        if v1 < z1:
            B.box((x, (u0 + u1) * 0.5, (v1 + z1) * 0.5), (th, u1 - u0, z1 - v1), mat)
        cur = max(cur, u1)
    if cur < y1:
        B.box((x, (cur + y1) * 0.5, (z0 + z1) * 0.5), (th, y1 - cur, z1 - z0), mat)


def rail_segment(B, p0, p1, mat, spacing=3.0, height=1.1):
    p0 = (p0[0], p0[1], p0[2])
    p1 = (p1[0], p1[1], p1[2])
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    n = max(1, int(L / spacing))
    for i in range(n + 1):
        t = i / n
        x = p0[0] + dx * t
        y = p0[1] + dy * t
        z = p0[2] + (p1[2] - p0[2]) * t
        B.box((x, y, z + height * 0.5), (0.10, 0.10, height), mat)
    for h in (height, height * 0.52):
        B.cylinder_between((p0[0], p0[1], p0[2] + h), (p1[0], p1[1], p1[2] + h), 0.055, mat, segments=6)


def stairs(B, start, end, width, mat, steps=None):
    dx, dy = end[0] - start[0], end[1] - start[1]
    dz = end[2] - start[2]
    L = math.hypot(dx, dy)
    if L < 1e-4:
        return
    if steps is None:
        steps = max(3, int(round(abs(dz) / 0.19)))
    ang = math.atan2(dy, dx)
    td = L / steps
    for i in range(steps):
        x = start[0] + dx * (i + 0.5) / steps
        y = start[1] + dy * (i + 0.5) / steps
        ztop = start[2] + dz * (i + 1) / steps
        B.box((x, y, ztop - 0.09), (td * 1.06, width, 0.18), mat, rot_z=ang)
    # stringers
    for s in (-1, 1):
        ox = -math.sin(ang) * width * 0.5 * s
        oy = math.cos(ang) * width * 0.5 * s
        p0 = (start[0] + ox, start[1] + oy, start[2] - 0.1)
        p1 = (end[0] + ox, end[1] + oy, end[2] - 0.1)
        B.cylinder_between(p0, p1, 0.10, mat, segments=6)


def pipe_rack(B, pts, z, radii_mats, support_mat, spacing=11.0):
    """Run thick pipes at height z over an XY polyline, with supports."""
    offsets = [(-0.65, 0.0), (0.65, 0.0), (0.0, 0.55)]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-5:
            continue
        nx, ny = -dy / L, dx / L
        for j, (rad, mat) in enumerate(radii_mats):
            ox, oy = offsets[j % len(offsets)]
            p0 = (x0 + nx * ox, y0 + ny * ox, z + oy)
            p1 = (x1 + nx * ox, y1 + ny * ox, z + oy)
            B.cylinder_between(p0, p1, rad, mat, segments=10)
        # supports
        n = max(1, int(L / spacing))
        for k in range(n + 1):
            if k == 0 and i > 0:
                continue
            t = k / n
            sx, sy = x0 + dx * t, y0 + dy * t
            B.box((sx, sy, z * 0.5), (0.45, 0.45, z), support_mat)
            B.box((sx, sy, z - 0.25), (2.4, 0.35, 0.25), support_mat, rot_z=math.atan2(dy, dx) + math.pi / 2)


def exhaust_vent(B, center, mat, height=8.0, radius=0.8):
    x, y, z = center
    B.cylinder((x, y, z + height * 0.5), radius, height, mat, segments=16)
    B.cylinder((x, y, z + height + 0.1), radius * 1.25, 0.35, M_DARK_PLACEHOLDER if False else mat, segments=16)
    B.cylinder((x, y, z + height * 0.65), radius * 1.18, 0.25, mat, segments=16)


# ------------------------------------------------------------------ base structures
def build_base_structures(M, C):
    coll = C['WEE_20_BaseStructures']
    b = Builder()

    # south main ramp: y=-150 ground -> y=-130 deck +8
    theta = math.atan2(8.0, 20.0)
    length = math.hypot(20.0, 8.0)
    b.box((0.0, -140.0, 3.65), (11.0, length, 0.8), M['concrete_dark'], rot=(theta, 0.0, 0.0))
    b.box((0.0, -140.0 + 0.16, 4.42), (10.4, length + 0.1, 0.08), M['ice_road'], rot=(theta, 0.0, 0.0))
    for sx in (-5.4, 5.4):
        b.box((sx, -140.0, 4.25), (0.55, length + 0.2, 1.0), M['concrete'], rot=(theta, 0.0, 0.0))
        rail_segment(b, (sx * 0.93, -150.0, 0.08), (sx * 0.93, -130.0, 8.08), M['paint_yellow'],
                     spacing=3.2, height=1.12)
    for sx in (-4.75, 4.75):
        b.box((sx * 0.93, -140.0 + 0.02, 4.48), (0.28, length, 0.06), M['paint_yellow'],
              rot=(theta, 0.0, 0.0))
    # side landings
    for sx in (-7.8, 7.8):
        b.box((sx, -139.0, 0.45), (4.6, 10.0, 0.9), M['concrete_dark'])
    # ramp support abutments
    for y in (-145.0, -139.0, -134.0):
        h = 8.0 * (y + 150.0) / 20.0 - 0.55
        if h > 0.4:
            b.box((0.0, y, h * 0.5), (10.2, 1.2, h), M['concrete_dark'])

    # east / west maintenance ramps
    te = math.atan2(8.0, 40.0)
    le = math.hypot(40.0, 8.0)
    for sx, sign in ((1.0, 1.0), (-1.0, -1.0)):
        cx = sx * 150.0
        rot = (0.0, sign * te, 0.0)
        b.box((cx - sx * 0.08, -30.0, 3.61), (le, 10.0, 0.8), M['concrete_dark'], rot=rot)
        b.box((cx, -30.0, 4.05), (le + 0.1, 9.4, 0.08), M['ice_road'], rot=rot)
        for sy in (-5.4, 5.4):
            b.box((cx, -30.0 + sy, 4.25), (le + 0.2, 0.55, 1.0), M['concrete'], rot=rot)
            rail_segment(b, (sx * 170.0, -30.0 + sy * 0.93, 0.08),
                         (sx * 130.0, -30.0 + sy * 0.93, 8.08), M['paint_yellow'],
                         spacing=3.4, height=1.12)
        for sy in (-4.75, 4.75):
            b.box((cx, -30.0 + sy * 0.93, 4.48), (le, 0.28, 0.06), M['paint_yellow'], rot=rot)
        # abutment pillars under ramp
        for r in (138.0, 148.0, 158.0):
            hh = 8.0 * (170.0 - r) / 40.0 - 0.2
            if hh > 0.5:
                b.box((sx * r, -30.0, hh * 0.5), (1.2, 9.6, hh), M['concrete_dark'])

    # south deck gantry sign / entrance portal
    for sx in (-20.0, 20.0):
        b.box((sx, -123.5, 17.2), (1.8, 1.8, 18.4), M['steel_dark'])
        b.box((sx, -123.5, 8.9), (3.0, 3.0, 1.0), M['concrete_dark'])
        b.box((sx, -124.4, 13.5), (2.2, 0.12, 5.4), M['paint_yellow'])
        b.sphere((sx, -124.5, 26.7), 0.7, M['beacon_red'], segments=8, rings=5)
    b.box((0.0, -123.5, 18.3), (41.8, 1.4, 2.4), M['steel_dark'])
    b.box((0.0, -123.5, 27.0), (42.0, 1.2, 0.8), M['steel'])
    b.box((0.0, -122.7, 22.3), (34.0, 0.55, 7.0), M['steel_dark'])
    b.box((0.0, -122.38, 22.3), (33.0, 0.12, 6.1), M['concrete_dark'])
    b.box((0.0, -123.5, 22.1), (1.2, 1.0, 9.0), M['steel'])
    for sx in (-11.0, 11.0):
        b.sphere((sx, -124.8, 18.3), 0.45, M['lamp_amber'], segments=8, rings=5)
    # pipes running alongside the central approach
    for sx in (-6.9, 6.9):
        b.cylinder_between((sx, -342.0, 0.9), (sx, -151.5, 0.9), 0.36,
                           M['paint_orange'] if sx > 0 else M['steel'], segments=10)
        b.box((sx, -247.0, 1.2), (1.1, 190.0, 0.18), M['steel_dark'])
        for y in range(-335, -155, 16):
            b.box((sx, float(y), 0.55), (0.35, 0.35, 1.1), M['steel_dark'])
    # central road guard rails / edge lights
    for sx in (-5.7, 5.7):
        for y in range(-340, -156, 18):
            b.box((sx, float(y), 0.75), (0.16, 0.16, 1.4), M['steel_dark'])
            b.sphere((sx, float(y), 1.5), 0.22, M['lamp_cyan'] if (y // 18) % 2 == 0 else M['lamp_amber'],
                     segments=6, rings=4)
    # pipe racks from C and F/D routes to base ramps
    pipe_rack(b, [(-138.0, -86.0), (-124.0, -56.0), (-140.0, -38.0), (-168.0, -30.0)], 3.6,
              [(0.42, M['rust']), (0.30, M['paint_orange']), (0.22, M['steel_dark'])], M['steel_dark'])
    pipe_rack(b, [(146.0, -102.0), (146.0, -72.0), (150.0, -36.0), (168.0, -30.0)], 3.6,
              [(0.42, M['steel']), (0.30, M['paint_blue']), (0.22, M['steel_dark'])], M['steel_dark'])
    pipe_rack(b, [(-167.0, -104.5), (-167.0, -112.0), (-124.0, -112.0)], 3.4,
              [(0.38, M['paint_orange']), (0.28, M['steel_dark'])], M['steel_dark'])
    obj_from_builder(b, 'WEE_Base_RampsGantryPipes', coll)
    add_text('WEE_Base_Sign_CN', '行星发动机 07', (0.0, -122.55, 24.1), normal=(0, -1, 0),
             size=2.6, material=M['sign_white'], collection=coll, font='cn_bold', extrude=0.03)
    add_text('WEE_Base_Sign_EN', 'ENGINE 07  ·  UEG 联合政府', (0.0, -122.55, 20.55),
             normal=(0, -1, 0), size=1.35, material=M['sign_amber'], collection=coll,
             font='cn', extrude=0.03)
    # side railings on deck edge around south ramp mouth
    rb = Builder()
    for sx in (-8.0, 8.0):
        for sign in (-1.0, 1.0):
            rail_segment(rb, (sx, -128.7 * 1.0, 8.0), (sx * 1.0, -128.7, 8.0), M['paint_yellow'], 1.0, 0.0)
    # use curved-ish rail points on circle R128 around south opening
    for side in (-1, 1):
        for k in range(4):
            a0 = math.radians(270.0 + side * (12.0 + k * 10.0))
            a1 = math.radians(270.0 + side * (12.0 + (k + 1) * 10.0))
            p0 = (128.8 * math.cos(a0), 128.8 * math.sin(a0), 8.0)
            p1 = (128.8 * math.cos(a1), 128.8 * math.sin(a1), 8.0)
            rail_segment(rb, p0, p1, M['paint_yellow'], spacing=4.0, height=1.1)
    obj_from_builder(rb, 'WEE_Base_DeckRailings', coll)


# ------------------------------------------------------------------ B checkpoint
def build_checkpoint(M, C):
    coll = C['WEE_20_BaseStructures']
    b = Builder()
    y0 = -165.0
    # canopy columns
    for sx in (-6.4, 6.4):
        for sy in (-171.0, -159.0):
            b.box((sx, sy, 3.25), (0.65, 0.65, 6.5), M['steel_dark'])
            b.box((sx, sy, 0.5), (1.1, 1.1, 1.0), M['concrete_dark'])
            b.box((sx, sy, 2.4), (0.72, 0.12, 1.6), M['paint_yellow'])
    for sx in (-6.4, 6.4):
        b.box((sx, y0, 6.45), (0.45, 12.6, 0.45), M['steel_dark'])
    for sy in (-171.0, -159.0):
        b.box((0.0, sy, 6.45), (13.2, 0.45, 0.45), M['steel_dark'])
    # roof
    b.box((0.0, y0, 6.8), (16.6, 16.2, 0.55), M['steel_dark'])
    b.box((0.0, y0, 7.22), (16.0, 15.6, 0.30), M['snow_cap'])
    b.box((0.0, -173.0, 6.95), (16.8, 0.28, 1.55), M['steel_dark'])
    b.box((0.0, -172.5, 6.25), (16.8, 0.22, 0.5), M['paint_yellow'])
    # ceiling strip lights
    for sx in (-3.0, 3.0):
        b.box((sx, y0, 6.44), (0.22, 9.0, 0.12), M['lamp_white'])
    # two guard booths (2.9 x 3.4 x 3.3, enterable)
    for sx in (-9.8, 9.8):
        bx, by = sx, -167.3
        b.box((bx, by, 1.55), (2.9, 3.4, 2.9), M['concrete'])
        b.box((bx, by, 3.18), (3.3, 3.8, 0.28), M['steel_dark'])
        b.box((bx, by, 3.45), (3.1, 3.6, 0.22), M['snow_cap'])
        b.box((bx, by, 0.3), (3.1, 3.6, 0.6), M['concrete_dark'])
        # windows (south + side) with frames
        for (wx, wy, ww, wd) in ((bx, by - 1.72, 1.9, 0.08),
                                 (bx + (1.46 if sx > 0 else -1.46), by, 0.08, 2.1)):
            b.box((wx, wy, 2.35), (ww, wd, 1.05), M['glass_dark'])
            b.box((wx, wy, 2.35 + 0.58), (ww + 0.16, wd + 0.16, 0.12), M['steel_light'])
            b.box((wx, wy, 2.35 - 0.58), (ww + 0.16, wd + 0.16, 0.12), M['steel_light'])
        # door on inner side
        b.box((bx - (1.0 if sx > 0 else -1.0), by + 1.72, 1.35), (0.95, 0.08, 2.2), M['paint_blue'])
        b.sphere((bx, by - 1.82, 3.35), 0.25, M['lamp_amber'], segments=6, rings=4)
        b.box((bx, by - 1.7, 4.05), (2.4, 0.16, 0.55), M['steel_dark'])
        # roof snow
    # barrier arms / gate hardware
    for sx, ybar in (( -4.9, -175.0), (4.9, -156.5)):
        b.box((sx, ybar, 0.85), (0.55, 0.55, 1.5), M['paint_yellow'])
        for k in range(6):
            b.box((sx, ybar + 0.2, 2.3 + k * 0.55), (0.16, 0.16, 0.55),
                  M['paint_red'] if k % 2 == 0 else M['paint_white'])
    # bollards along the road edge
    for sx in (-6.0, 6.0):
        for y in (-176.5, -171.0, -153.5):
            b.cylinder((sx, y, 0.55), 0.28, 1.1, M['steel_dark'], segments=12)
            b.cylinder((sx, y, 0.95), 0.31, 0.28, M['paint_yellow'], segments=12)
    # floodlight masts
    for (mx, my, lx, ly, lens, col) in [
        (-12.5, -184.0, 4.0, -1.0, 1.0, 'lamp_white'),
        (12.5, -184.0, -4.0, -1.0, 1.0, 'lamp_white'),
        (-12.0, -149.5, 3.0, 1.0, 1.0, 'lamp_amber'),
        (12.0, -149.5, -3.0, 1.0, 1.0, 'lamp_amber'),
    ]:
        b.cylinder((mx, my, 5.2), 0.20, 10.4, M['steel_dark'], segments=10)
        b.box((mx, my, 0.4), (1.0, 1.0, 0.8), M['concrete_dark'])
        b.box((mx + lx * 0.5, my + ly * 0.5, 10.2), (abs(lx) + 0.6, abs(ly) + 0.6, 0.7), M['steel_dark'])
        b.box((mx + lx * 0.9, my + ly * 0.9, 10.0), (1.2, 0.9, 0.5), M[col])
    # equipment cabinet by the road
    b.box((13.5, -171.0, 1.2), (2.0, 1.2, 2.2), M['paint_orange'])
    b.box((13.5, -170.38, 1.4), (1.4, 0.08, 1.0), M['screen_cyan'])
    b.box((13.5, -171.0, 2.35), (2.2, 1.4, 0.12), M['snow_cap'])
    obj_from_builder(b, 'WEE_Checkpoint_CanopyBooths', coll)

    add_text('WEE_Checkpoint_Sign', '南侧检查站  ·  SOUTH CHECKPOINT  ·  ENGINE 07',
             (0.0, -173.16, 6.95), normal=(0, -1, 0), size=0.78,
             material=M['sign_white'], collection=coll, font='cn_bold', extrude=0.025)
    add_text('WEE_Checkpoint_GateSign', 'UEG 联合政府  /  CHECKPOINT 07-B',
             (0.0, -173.16, 6.35), normal=(0, -1, 0), size=0.34,
             material=M['sign_amber'], collection=coll, font='cn', extrude=0.02)


# ------------------------------------------------------------------ C pump hall
def build_pump_hall(M, C):
    coll = C['WEE_30_Interiors']
    x0, x1, y0, y1, h = -192.5, -137.5, -104.0, -66.0, 18.0
    b = Builder()
    # floor
    b.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, 0.0), (56.0, 39.0, 0.4), M['floor_dark'])
    # walls with openings (door south/east/west, high windows)
    wall_x(b, x0, x1, y0, 0.6, 0.2, h, M['concrete_dark'],
           [(-167.5, -162.5, 0.2, 5.2), (-186.0, -178.0, 10.0, 13.5), (-152.0, -144.0, 10.0, 13.5)])
    wall_x(b, x0, x1, y1, 0.6, 0.2, h, M['concrete_dark'],
           [(-180.0, -172.0, 11.0, 14.0), (-150.0, -142.0, 11.0, 14.0)])
    wall_y(b, x0, y0, y1, 0.6, 0.2, h, M['concrete_dark'],
           [(-92.0, -87.0, 0.2, 4.8), (-96.0, -89.0, 10.0, 13.5)])
    wall_y(b, x1, y0, y1, 0.6, 0.2, h, M['concrete_dark'],
           [(-92.0, -87.0, 0.2, 4.8), (-80.0, -73.0, 10.0, 13.5)])
    # high window panes + mullions
    for (wx, wy, sx, sz, normal_axis) in [
        (-182.0, y0 - 0.02, 8.0, 3.5, 'x'), (-148.0, y0 - 0.02, 8.0, 3.5, 'x'),
        (-176.0, y1 + 0.02, 8.0, 3.0, 'x'), (-146.0, y1 + 0.02, 8.0, 3.0, 'x'),
        (x0 - 0.02, -92.5, 7.0, 3.5, 'y'), (x1 + 0.02, -76.5, 7.0, 3.5, 'y'),
    ]:
        if normal_axis == 'x':
            b.box((wx, wy, 11.75), (sx, 0.08, sz), M['window_glow'])
            for k in range(4):
                b.box((wx - sx * 0.375 + k * sx * 0.25, wy, 11.75), (0.12, 0.12, sz), M['steel_dark'])
        else:
            b.box((wx, wy, 11.75), (0.08, sx, sz), M['window_glow'])
            for k in range(4):
                b.box((wx, wy - sx * 0.375 + k * sx * 0.25, 11.75), (0.12, 0.12, sz), M['steel_dark'])
    # exterior pilasters
    for px in range(int(x0) + 5, int(x1), 10):
        for py, off in ((y0, -0.35), (y1, 0.35)):
            b.box((float(px), py + off, 9.2), (0.9, 0.45, 18.0), M['concrete_dark'])
    for py in range(int(y0) + 6, int(y1), 10):
        for px, off in ((x0, -0.35), (x1, 0.35)):
            b.box((px + off, float(py), 9.2), (0.45, 0.9, 18.0), M['concrete_dark'])
    # door frames / hazard trims
    for (fx, fy, fw, fz, axis) in [(-165.0, y0 - 0.35, 6.2, 5.8, 'x'),
                                   (x0 - 0.35, -89.5, 6.2, 5.4, 'y'),
                                   (x1 + 0.35, -89.5, 6.2, 5.4, 'y')]:
        if axis == 'x':
            b.box((fx, fy, 2.85), (fw, 0.45, 0.45), M['steel_dark'])
            b.box((fx - fw * 0.48, fy, 2.8), (0.4, 0.45, 5.3), M['paint_yellow'])
            b.box((fx + fw * 0.48, fy, 2.8), (0.4, 0.45, 5.3), M['paint_yellow'])
        else:
            b.box((fx, fy, 2.75), (0.45, fw, 0.45), M['steel_dark'])
            b.box((fx, fy - fw * 0.48, 2.7), (0.45, 0.4, 5.0), M['paint_yellow'])
            b.box((fx, fy + fw * 0.48, 2.7), (0.45, 0.4, 5.0), M['paint_yellow'])
    # interior wainscot band + wall-mounted pipes/cable trays
    for (cx, cy, sx, sy) in [((x0 + x1) * 0.5, y0 + 0.42, 52.0, 0.12),
                             ((x0 + x1) * 0.5, y1 - 0.42, 52.0, 0.12),
                             (x0 + 0.42, (y0 + y1) * 0.5, 0.12, 36.0),
                             (x1 - 0.42, (y0 + y1) * 0.5, 0.12, 36.0)]:
        b.box((cx, cy, 1.0), (sx, sy, 1.6), M['steel_dark'])
    b.box((x0 + 1.1, (y0 + y1) * 0.5, 5.2), (0.45, 35.0, 0.35), M['steel_dark'])
    b.box((x0 + 1.25, (y0 + y1) * 0.5, 5.75), (0.22, 34.0, 0.14), M['lamp_amber'])
    b.box(((x0 + x1) * 0.5, y1 - 1.2, 7.7), (50.0, 0.35, 0.35), M['steel_dark'])
    b.box(((x0 + x1) * 0.5, y1 - 1.35, 8.2), (48.0, 0.18, 0.12), M['lamp_amber'])
    # interior ceiling trusses
    for tx in (-187.0, -176.0, -165.0, -154.0, -143.0):
        b.box((tx, (y0 + y1) * 0.5, 16.8), (0.38, 36.5, 0.42), M['steel_dark'])
        b.box((tx, (y0 + y1) * 0.5, 17.5), (0.28, 36.5, 0.26), M['steel'])
        for ty in (-96.0, -84.0, -74.0):
            b.box((tx, ty, 17.15), (0.26, 0.26, 0.8), M['steel_dark'])
        # hanging lamps
        for ty in (-95.0, -85.0, -74.0):
            b.box((tx + 2.8, ty, 14.4), (0.18, 2.2, 0.16), M['lamp_white'])
            b.cylinder((tx + 2.8, ty, 15.6), 0.04, 2.4, M['steel_dark'], segments=6)
    # pump units (static bodies) and flywheel objects
    for idx, cx in enumerate((-182.0, -165.0, -148.0), start=1):
        cy = -86.0
        b.box((cx, cy, 0.7), (9.6, 5.4, 1.0), M['concrete_dark'])
        b.box((cx, cy, 1.24), (9.0, 4.8, 0.12), M['steel_dark'])
        # pump volute/body along X
        b.cylinder((cx - 0.2, cy, 3.55), 1.75, 6.6, M['steel_dark'], segments=24, axis='X')
        b.cylinder((cx - 0.2, cy, 3.55), 1.88, 0.5, M['steel'], segments=24, axis='X')
        for ox in (-2.1, 0.0, 2.1):
            b.cylinder((cx + ox, cy, 3.55), 1.9, 0.28, M['steel_light'], segments=24, axis='X')
        # motor at west end
        b.cylinder((cx - 4.45, cy, 3.35), 1.25, 1.9, M['paint_blue'], segments=20, axis='X')
        b.cylinder((cx - 5.45, cy, 3.35), 0.55, 0.3, M['steel_light'], segments=16, axis='X')
        # inlet/outlet pipe riser
        b.cylinder((cx + 1.5, cy - 1.25, 8.0), 0.58, 12.6, M['paint_orange'] if idx == 2 else M['paint_blue'],
                   segments=14)
        for zz in (6.5, 9.5, 12.5):
            b.cylinder((cx + 1.5, cy - 1.25, zz), 0.72, 0.22, M['steel_dark'], segments=14)
        # pump feet
        for ox in (-2.6, 2.6):
            b.box((cx + ox, cy, 1.8), (0.7, 4.6, 1.4), M['steel_dark'])
        # front label plate
        b.box((cx, cy - 2.78, 4.9), (3.2, 0.12, 0.8), M['steel_dark'])
        # flywheel (separate animated object)
        fb = Builder()
        fb.cylinder((0.0, 0.0, 0.0), 2.05, 0.48, M['paint_orange'] if idx != 2 else M['steel_light'],
                    segments=28, axis='X')
        fb.cylinder((0.0, 0.0, 0.0), 0.55, 0.9, M['steel_dark'], segments=16, axis='X')
        for k in range(6):
            aa = math.radians(k * 60.0)
            fb.box((0.0, -1.05 * math.sin(aa), 1.05 * math.cos(aa)), (0.42, 0.26, 1.75),
                   M['steel_light'], rot=(aa, 0.0, 0.0))
        for k in range(6):
            aa = math.radians(k * 60.0 + 30.0)
            fb.sphere((0.0, 1.55 * math.sin(aa), 1.55 * math.cos(aa)), 0.16, M['water_dark'],
                      segments=6, rings=4)
        fw = obj_from_builder(fb, f'WEE_Anim_C_Pump_Flywheel_{idx:02d}', coll,
                              location=(cx + 4.25, cy, 3.55))
        fw['wee_asset'] = 'animated_flywheel'
    # header pipes along north wall and ceiling
    b.cylinder_between((-187.0, -84.75, 13.7), (-143.0, -84.75, 13.7), 0.65, M['paint_blue'], segments=14)
    for cx in (-182.0, -165.0, -148.0):
        b.cylinder_between((cx + 1.5, -84.75, 12.5), (cx + 1.5, -84.75, 13.7), 0.58, M['paint_blue'], segments=14)
    b.cylinder_between((-190.0, -68.5, 12.5), (-140.0, -68.5, 12.5), 0.72, M['rust'], segments=14)
    b.cylinder_between((-190.0, -70.0, 10.0), (-140.0, -70.0, 10.0), 0.42, M['steel_dark'], segments=12)
    # valves / gauges on header
    for cx in (-180.0, -164.0, -147.0):
        b.cylinder((cx, -84.75, 14.6), 0.8, 0.25, M['paint_red'], segments=14)
        b.cylinder((cx, -84.75, 14.9), 0.16, 0.45, M['steel_light'], segments=8)
        b.sphere((cx - 1.4, -84.1, 13.9), 0.18, M['lamp_cyan'], segments=6, rings=4)
    # south wall interior services: cable tray, conduits, coolant pipes, electrical panels
    b.box((-165.0, -103.35, 5.2), (46.0, 0.22, 0.30), M['steel_dark'])
    for px in range(-188, -142, 8):
        b.cylinder((float(px), -103.45, 2.7), 0.09, 4.8, M['steel_light'], segments=6)
    b.cylinder_between((-190.5, -103.1, 1.8), (-169.0, -103.1, 1.8), 0.32, M['paint_orange'], segments=10)
    b.cylinder_between((-160.0, -103.1, 1.8), (-140.0, -103.1, 1.8), 0.32, M['paint_blue'], segments=10)
    b.cylinder_between((-190.5, -102.9, 8.0), (-140.0, -102.9, 8.0), 0.44, M['rust'], segments=12)
    for px in (-188.0, -184.5):
        b.box((px, -103.2, 2.3), (1.5, 0.6, 2.0), M['steel_dark'])
        b.box((px, -102.88, 2.6), (1.0, 0.06, 0.7), M['screen_cyan'])
    b.box((-165.0, -103.58, 0.95), (50.0, 0.08, 0.32), M['paint_yellow'])
    # hanging light fixtures / ducts
    b.box((-165.0, -102.2, 12.2), (44.0, 1.0, 0.8), M['steel_dark'])
    b.box((-165.0, -102.2, 11.75), (40.0, 0.5, 0.12), M['lamp_white'])
    obj_from_builder(b, 'WEE_C_PumpHall_ShellPumps', coll)
    # mezzanine along north wall (wee_level=1)
    mb = Builder()
    mb.box((-165.0, -69.8, 6.25), (51.0, 7.0, 0.35), M['steel_dark'])
    mb.box((-165.0, -69.8, 6.45), (50.0, 6.4, 0.05), M['floor_dark'])
    for cx in (-189.0, -175.0, -161.0, -147.0):
        mb.box((cx, -73.0, 3.2), (0.55, 0.55, 6.0), M['steel_dark'])
        mb.box((cx, -67.0, 3.2), (0.55, 0.55, 6.0), M['steel_dark'])
    rail_segment(mb, (-190.0, -73.3, 6.45), (-140.0, -73.3, 6.45), M['paint_yellow'], spacing=3.5, height=1.1)
    stairs(mb, (-187.0, -102.0, 0.4), (-187.0, -73.6, 6.45), 3.4, M['steel_dark'])
    rail_segment(mb, (-185.3, -102.0, 0.4), (-185.3, -73.6, 6.45), M['paint_yellow'], spacing=3.0, height=1.0)
    # cabinets on mezzanine
    for cx in (-185.0, -180.5, -176.0):
        mb.box((cx, -67.6, 7.75), (2.2, 1.0, 2.4), M['steel_dark'])
        mb.box((cx, -68.14, 8.15), (1.7, 0.06, 1.0), M['screen_cyan'])
    mm = obj_from_builder(mb, 'WEE_C_PumpHall_Mezzanine', coll)
    mm['wee_level'] = 1
    # floor control cabinets along east wall
    cb = Builder()
    for i, cy in enumerate((-100.5, -98.0, -95.5, -93.0)):
        cb.box((-140.4, cy, 1.4), (1.3, 1.9, 2.4), M['steel_dark'])
        cb.box((-141.08, cy, 1.75), (0.06, 1.4, 0.9), M['screen_cyan'] if i % 2 == 0 else M['screen_amber'])
        cb.box((-140.4, cy, 2.66), (1.5, 2.1, 0.12), M['steel'])
        cb.box((-141.0, cy + 0.55, 2.2), (0.05, 0.12, 0.12), M['lamp_amber'])
    # floor hazard markings + drain grates
    for y in (-95.5, -96.2):
        cb.box((-165.0, y, 0.215), (48.0, 0.18, 0.02), M['paint_yellow'])
    cb.box((-165.0, -91.0, 0.21), (48.0, 0.7, 0.04), M['water_dark'])
    for i in range(24):
        cb.box((-188.5 + i * 2.0, -91.0, 0.24), (0.12, 0.8, 0.05), M['steel'])
    obj_from_builder(cb, 'WEE_C_PumpHall_CabinetsFloor', coll)

    # roof slab + snow + vents (wee_level=1)
    rb = Builder()
    rb.box((-165.0, -85.0, h + 0.4), (56.4, 39.4, 0.8), M['concrete_dark'])
    rb.box((-165.0, -85.0, h + 0.95), (55.4, 38.4, 0.35), M['snow_cap'])
    for (vx, vy) in ((-184.0, -94.0), (-165.0, -78.0), (-146.0, -94.0), (-178.0, -70.0)):
        rb.box((vx, vy, h + 1.55), (3.2, 3.2, 1.0), M['steel'])
        rb.cylinder((vx, vy, h + 2.3), 1.0, 0.7, M['steel_dark'], segments=12)
        rb.box((vx, vy, h + 2.75), (2.4, 2.4, 0.25), M['snow_cap'])
    # exterior high pipe / vent
    rb.cylinder((-184.0, -64.0, 10.5), 1.0, 15.0, M['rust'], segments=14)
    rb.cylinder((-184.0, -64.0, 18.2), 1.35, 0.5, M['steel_dark'], segments=14)
    roof = obj_from_builder(rb, 'WEE_C_PumpHall_Roof', coll)
    roof['wee_level'] = 1

    # exterior coolant tanks
    tb = Builder()
    for (tx, ty) in ((-202.0, -96.0), (-203.0, -82.0)):
        tb.cylinder((tx, ty, 4.8), 3.2, 9.2, M['paint_white'], segments=28)
        tb.cylinder((tx, ty, 9.45), 3.3, 0.3, M['snow_cap'], segments=28)
        tb.cylinder((tx, ty, 6.3), 3.24, 0.55, M['paint_orange'], segments=28)
        tb.cylinder((tx, ty, 0.5), 3.6, 1.0, M['concrete_dark'], segments=20)
        tb.cylinder_between((tx + 3.0, ty, 7.5), (x0 - 0.1, ty, 7.5), 0.35, M['rust'], segments=10)
        tb.box((tx, ty - 3.3, 5.5), (2.2, 0.2, 0.5), M['paint_yellow'])
    obj_from_builder(tb, 'WEE_C_PumpHall_Tanks', C['WEE_20_BaseStructures'])

    add_text('WEE_C_Sign_Ext', '冷却泵站  ·  COOLANT PUMP HALL  ·  07-C',
             (-165.0, y0 - 0.7, 6.65), normal=(0, -1, 0), size=0.80,
             material=M['sign_white'], collection=coll, font='cn_bold', extrude=0.025)
    add_text('WEE_C_Sign_Int', '冷却泵站  COOLANT PUMP HALL  ·  07-C',
             (x0 + 0.45, -86.0, 7.0), normal=(1, 0, 0), size=0.75,
             material=M['sign_white'], collection=coll, font='cn_bold', extrude=0.025)
    for idx, cx in enumerate((-182.0, -165.0, -148.0), start=1):
        add_text(f'WEE_C_PumpLabel_{idx}', f'P-0{idx}', (cx, -88.86, 4.9),
                 normal=(0, -1, 0), size=0.5, material=M['sign_white'],
                 collection=coll, font='cn_bold', extrude=0.02)


# ------------------------------------------------------------------ D control bunker
def build_control_bunker(M, C):
    coll = C['WEE_30_Interiors']
    x0, x1, y0, y1, h = 152.5, 197.5, 19.0, 51.0, 12.0
    b = Builder()
    b.box((175.0, 35.0, 0.0), (46.0, 33.0, 0.4), M['floor_dark'])
    # west wall with big observation window y 27..43, z 4.8..8.2
    wall_y(b, x0, y0, y1, 0.7, 0.2, h, M['concrete_dark'],
           [(24.0, 44.0, 3.8, 9.0)])
    # south wall with entrance (x 172..176)
    wall_x(b, x0, x1, y0, 0.7, 0.2, h, M['concrete_dark'],
           [(172.0, 176.0, 0.2, 4.8)])
    # north wall solid + high slit windows
    wall_x(b, x0, x1, y1, 0.7, 0.2, h, M['concrete_dark'],
           [(160.0, 168.0, 7.5, 9.5), (182.0, 190.0, 7.5, 9.5)])
    # east wall with service door (y 33..37)
    wall_y(b, x1, y0, y1, 0.7, 0.2, h, M['concrete_dark'],
           [(33.0, 37.0, 0.2, 4.2)])
    # window frame / mullions
    for wy in (24.0, 28.0, 32.0, 36.0, 40.0, 44.0):
        b.box((x0, wy, 6.4), (0.9, 0.35, 5.2), M['steel_dark'])
    for wz in (3.8, 9.0):
        b.box((x0, 34.0, wz), (0.95, 20.6, 0.36), M['steel_dark'])
    b.box((x0 - 0.2, 34.0, 3.55), (0.9, 20.0, 0.45), M['concrete_dark'])
    # entrances frames / blast door accents
    for (fx, fy, fw, axis, up) in [(174.0, y0 - 0.4, 4.6, 'x', 5.1),
                                   (x1 + 0.4, 35.0, 4.6, 'y', 4.5)]:
        if axis == 'x':
            b.box((fx, fy, up), (fw, 0.5, 0.55), M['steel_dark'])
            b.box((fx - 2.0, fy, up * 0.5), (0.45, 0.5, up - 0.3), M['paint_yellow'])
            b.box((fx + 2.0, fy, up * 0.5), (0.45, 0.5, up - 0.3), M['paint_yellow'])
            b.box((fx, fy + 0.3, 2.4), (4.0, 0.25, 4.4), M['steel_dark'])
            b.box((fx, fy + 0.14, 2.4), (3.2, 0.06, 3.0), M['paint_blue'])
        else:
            b.box((fx, fy, up), (0.5, fw, 0.55), M['steel_dark'])
            b.box((fx, fy, 2.2), (0.25, 3.8, 4.0), M['steel_dark'])
    # exterior buttress / blast walls
    for sx in (-1.0, 1.0):
        b.box((172.0 + sx * 6.0, y0 - 2.2, 2.3), (3.0, 4.0, 4.6), M['concrete_dark'], rot_z=sx * 0.16)
        b.box((172.0 + sx * 6.0, y0 - 2.2, 4.75), (3.1, 4.1, 0.45), M['snow_cap'], rot_z=sx * 0.16)
    # roof slab + snow + equipment (wee_level=1)
    rb = Builder()
    rb.box((175.0, 35.0, h + 0.4), (46.4, 33.4, 0.8), M['concrete_dark'])
    rb.box((175.0, 35.0, h + 0.95), (45.4, 32.4, 0.35), M['snow_cap'])
    for (vx, vy) in ((162.0, 24.0), (190.0, 46.0), (160.0, 46.0), (192.0, 24.0)):
        rb.box((vx, vy, h + 1.5), (3.0, 2.4, 1.0), M['steel'])
        rb.box((vx, vy, h + 2.15), (2.8, 2.2, 0.3), M['snow_cap'])
    rb.box((184.0, 30.0, h + 1.35), (6.0, 4.0, 1.6), M['steel_dark'])
    roof = obj_from_builder(rb, 'WEE_D_Bunker_Roof', coll)
    roof['wee_level'] = 1
    # fixed antenna mast on roof
    tb = Builder()
    tb.cylinder((189.0, 44.5, h + 10.5), 0.35, 21.0, M['steel_dark'], segments=10)
    tb.cylinder((189.0, 44.5, h + 1.6), 1.1, 1.2, M['concrete_dark'], segments=12)
    for zz in (h + 6.0, h + 11.0, h + 16.0):
        tb.box((189.0, 44.5, zz), (5.2, 0.22, 0.22), M['steel_light'])
        tb.box((189.0, 44.5, zz), (0.22, 5.2, 0.22), M['steel_light'])
    tb.sphere((189.0, 44.5, h + 21.3), 0.55, M['beacon_red'], segments=8, rings=5)
    # small dish
    tb.cylinder((186.0, 42.0, h + 8.5), 2.0, 0.4, M['paint_white'], segments=18, axis='X')
    tb.cylinder((186.2, 42.0, h + 8.5), 0.35, 0.8, M['steel_dark'], segments=8, axis='X')
    obj_from_builder(tb, 'WEE_D_AntennaMast', coll)
    # rotating radar (animated)
    rad = Builder()
    rad.cylinder((0.0, 0.0, 0.9), 0.25, 1.8, M['steel_dark'], segments=10)
    rad.box((0.0, 0.0, 1.9), (5.6, 0.38, 0.38), M['steel_light'])
    rad.box((0.0, 0.1, 2.75), (3.8, 0.22, 1.5), M['paint_white'])
    rad.box((0.0, 0.24, 2.75), (3.2, 0.08, 1.1), M['steel_dark'])
    rad.sphere((0.0, 0.0, 3.6), 0.28, M['beacon_red'], segments=8, rings=5)
    radar = obj_from_builder(rad, 'WEE_Anim_D_Radar', coll, location=(175.0, 35.0, h + 1.1))
    radar['wee_asset'] = 'animated_radar'

    # interior consoles / desks / screens / racks
    ib = Builder()
    # main console along west window (facing east)
    ib.box((158.8, 35.0, 0.85), (1.2, 14.0, 1.3), M['steel_dark'])
    ib.box((158.8, 35.0, 1.53), (1.3, 14.2, 0.12), M['steel'])
    for cy in (29.2, 31.8, 34.4, 37.0, 39.6, 42.2, 28.0, 43.4):
        ib.box((159.5, cy, 2.25), (0.12, 1.95, 1.15), M['screen_cyan'] if int(cy) % 2 else M['screen_amber'],
               rot=(0.0, 0.12, 0.0))
        ib.box((159.45, cy, 2.25), (0.18, 2.15, 1.35), M['steel_dark'])
        ib.box((160.05, cy, 1.68), (0.7, 1.7, 0.08), M['screen_cyan'])
    # console along north wall
    ib.box((168.5, 49.5, 0.85), (10.0, 1.0, 1.3), M['steel_dark'])
    ib.box((168.5, 49.5, 1.53), (10.2, 1.1, 0.1), M['steel'])
    for cx in (164.5, 167.0, 169.5, 172.0):
        ib.box((cx, 49.2, 2.2), (1.9, 0.1, 1.1), M['screen_cyan'])
    # plotting table moved to the south side so the window sightline stays clear
    ib.box((169.5, 25.2, 0.82), (2.8, 4.4, 0.95), M['steel_dark'])
    ib.box((169.5, 25.2, 1.32), (2.4, 4.0, 0.08), M['screen_cyan'])
    for sx in (-1.4, 1.4):
        for sy in (-1.7, 1.7):
            ib.box((169.5 + sx * 0.9, 25.2 + sy, 0.5), (0.25, 0.25, 0.8), M['steel'])
    # auxiliary workstation near the south wall
    ib.box((176.2, 22.6, 0.85), (3.2, 0.9, 1.2), M['steel_dark'])
    for cx in (175.0, 176.2, 177.4):
        ib.box((cx, 22.2, 1.9), (1.0, 0.1, 0.75), M['screen_amber'] if cx != 176.2 else M['screen_cyan'])
    # floor cable ducts / hazard mats
    ib.box((171.0, 34.0, 0.22), (20.0, 0.5, 0.04), M['water_dark'])
    ib.box((165.0, 35.0, 0.22), (0.5, 14.0, 0.04), M['water_dark'])
    # operator chairs
    for (cx, cy) in ((161.7, 31.0), (161.7, 35.0), (161.7, 39.0), (167.0, 46.8), (170.5, 46.8)):
        ib.box((cx, cy, 0.75), (0.7, 0.7, 0.5), M['water_dark'])
        ib.box((cx, cy, 0.25), (0.16, 0.16, 0.5), M['steel_dark'])
        ib.box((cx + 0.36, cy, 1.25), (0.14, 0.7, 0.9), M['water_dark'])
    # server racks along south wall / east bay
    for i, cx in enumerate((182.0, 184.2, 186.4, 188.6, 190.8, 193.0)):
        ib.box((cx, 21.2, 1.55), (2.0, 1.0, 2.7), M['steel_dark'])
        ib.box((cx, 21.73, 1.6), (1.6, 0.06, 0.5), M['screen_cyan'] if i % 2 == 0 else M['screen_amber'])
        for zz in (1.0, 1.5, 2.0, 2.5):
            ib.box((cx, 21.74, zz), (0.35, 0.05, 0.07),
                   M['lamp_cyan'] if i % 2 == 0 else M['lamp_amber'])
    # interior partition / wall screens
    ib.box((166.5, 50.2, 5.3), (9.4, 0.25, 3.2), M['steel_dark'])
    ib.box((166.5, 50.05, 5.3), (8.6, 0.06, 2.5), M['screen_cyan'])
    ib.box((172.0, 25.0, 11.2), (26.0, 0.9, 0.6), M['steel_dark'])
    ib.box((168.0, 21.0, 11.5), (22.0, 0.5, 0.5), M['steel_dark'])
    # hazard stripe floor at entrances
    ib.box((174.0, 20.2, 0.215), (4.2, 0.6, 0.03), M['paint_yellow'])
    ib.box((196.4, 35.0, 0.215), (0.6, 4.2, 0.03), M['paint_yellow'])
    # ceiling light strips
    for (cx, cy) in ((162.0, 30.0), (162.0, 41.0), (172.0, 27.0), (172.0, 44.0), (186.0, 35.0), (184.0, 26.0)):
        ib.box((cx, cy, h - 0.35), (0.5, 4.2, 0.14), M['lamp_white'])
    obj_from_builder(ib, 'WEE_D_Bunker_Interior', coll)
    obj_from_builder(b, 'WEE_D_Bunker_Shell', coll)

    add_text('WEE_D_Sign_Ext', '控制地堡  ·  CONTROL BUNKER  ·  07-D',
             (174.0, y0 - 0.78, 5.65), normal=(0, -1, 0), size=0.72,
             material=M['sign_white'], collection=coll, font='cn_bold', extrude=0.025)
    add_text('WEE_D_Sign_Int', '指挥室  COMMAND  ·  07-D', (171.0, y1 - 0.45, 4.3),
             normal=(0, -1, 0), size=0.55, material=M['sign_white'], collection=coll,
             font='cn_bold', extrude=0.025)


# ------------------------------------------------------------------ F service hangar
def build_hangar(M, C):
    coll = C['WEE_30_Interiors']
    x0, x1, y0, y1, h = 150.0, 210.0, -120.0, -80.0, 20.0
    b = Builder()
    b.box((180.0, -100.0, 0.0), (61.0, 41.0, 0.35), M['floor_dark'])
    # west wall with massive opening y -115..-87, z .15..14.5
    wall_y(b, x0, y0, y1, 0.6, 0.15, h, M['steel_dark'],
           [(-115.0, -82.0, 0.15, 15.5)])
    # east wall: high windows + personnel door
    wall_y(b, x1, y0, y1, 0.6, 0.15, h, M['steel_dark'],
           [(-104.0, -100.0, 0.15, 3.8), (-112.0, -88.0, 15.0, 17.4)])
    # north/south walls: high windows + personnel door on south
    wall_x(b, x0, x1, y1, 0.6, 0.15, h, M['steel_dark'],
           [(160.0, 178.0, 15.0, 17.4), (186.0, 202.0, 15.0, 17.4)])
    wall_x(b, x0, x1, y0, 0.6, 0.15, h, M['steel_dark'],
           [(160.0, 178.0, 15.0, 17.4), (186.0, 202.0, 15.0, 17.4), (196.0, 199.0, 0.15, 3.8)])
    # window glazing
    for (wx, wy, sx, axis) in [(210.0, -100.0, 24.0, 'y'), (170.0, -80.0, 18.0, 'x'),
                               (194.0, -80.0, 16.0, 'x'), (170.0, -120.0, 18.0, 'x'),
                               (194.0, -120.0, 16.0, 'x')]:
        if axis == 'y':
            b.box((wx, wy, 16.2), (0.08, sx, 2.4), M['window_glow'])
            for k in range(5):
                b.box((wx, wy - sx * 0.4 + k * sx * 0.2, 16.2), (0.12, 0.12, 2.4), M['steel_dark'])
        else:
            b.box((wx, wy, 16.2), (sx, 0.08, 2.4), M['window_glow'])
            for k in range(5):
                b.box((wx - sx * 0.4 + k * sx * 0.2, wy, 16.2), (0.12, 0.12, 2.4), M['steel_dark'])
    # structural columns along long walls
    for cx in (150.0, 165.0, 180.0, 195.0, 209.5):
        for cy in (y0, y1):
            if cy == y0 and cx < 160:
                continue
            b.box((cx, cy, 10.0), (0.75, 0.75, 20.0), M['steel_dark'])
            b.box((cx, cy, 0.5), (1.2, 1.2, 1.0), M['concrete_dark'])
    # wall ribs outside/inside (corrugation cue)
    for cx in range(154, 209, 4):
        for cy in (-120.6, -79.4):
            b.box((float(cx), cy, 9.5), (0.28, 0.28, 18.5), M['steel_dark'])
    for cy in range(-116, -81, 4):
        b.box((210.6, float(cy), 9.5), (0.28, 0.28, 18.5), M['steel_dark'])
        b.box((149.4, float(cy), 9.5), (0.28, 0.28, 18.5), M['steel_dark'])
    # big opening frame, rolled door housing, hazard stripes
    for (fy, hh) in ((-115.0, 15.5), (-82.0, 15.5)):
        b.box((150.0, fy, 7.85), (1.4, 1.2, 15.5), M['steel_dark'])
        for k in range(10):
            b.box((149.25, fy, 0.9 + k * 1.55), (0.12, 1.0, 0.78),
                  M['paint_yellow'] if k % 2 == 0 else M['water_dark'])
    b.box((150.0, -98.5, 15.75), (1.2, 33.0, 0.9), M['steel_dark'])
    b.box((150.5, -98.5, 15.55), (0.6, 31.0, 0.5), M['paint_yellow'])
    b.cylinder((151.2, -98.5, 17.05), 1.2, 32.5, M['steel_dark'], segments=14, axis='Y')
    # roof: gable slabs + snow + ridge; separate wee_level=1 object
    rb = Builder()
    ang = math.atan2(3.0, 20.0)
    slope_len = math.hypot(20.0, 3.0)
    # south slope (-120 eave z20 to -100 ridge z23)
    rb.box((180.0, -110.0, 21.38), (61.2, slope_len, 0.6), M['steel_dark'], rot=(ang, 0.0, 0.0))
    # north slope (-100 ridge z23 to -80 eave z20)
    rb.box((180.0, -90.0, 21.38), (61.2, slope_len, 0.6), M['steel_dark'], rot=(-ang, 0.0, 0.0))
    # snow layers
    rb.box((180.0, -110.0, 22.02), (60.6, slope_len, 0.36), M['snow_cap'], rot=(ang, 0.0, 0.0))
    rb.box((180.0, -90.0, 22.02), (60.6, slope_len, 0.36), M['snow_cap'], rot=(-ang, 0.0, 0.0))
    rb.box((180.0, -100.0, 23.25), (61.4, 1.4, 0.7), M['steel_dark'])
    rb.box((180.0, -100.0, 23.75), (60.8, 1.2, 0.3), M['snow_cap'])
    # roof vents
    for (vx, vy) in ((162.0, -108.0), (184.0, -92.0), (200.0, -108.0)):
        rb.box((vx, vy, 22.0), (2.8, 2.8, 1.0), M['steel'])
        rb.cylinder((vx, vy, 22.7), 0.9, 0.6, M['steel_dark'], segments=12)
    roof = obj_from_builder(rb, 'WEE_F_Hangar_Roof', coll)
    roof['wee_level'] = 1
    # interior roof trusses
    tr = Builder()
    for tx in (157.0, 169.0, 181.0, 193.0, 205.0):
        tr.box((tx, -100.0, 19.6), (0.35, 39.6, 0.4), M['steel_dark'])
        tr.box((tx, -100.0, 22.6), (0.28, 39.6, 0.28), M['steel'])
        for ty in (-112.0, -104.0, -100.0, -96.0, -88.0):
            tr.box((tx, ty, 21.1), (0.22, 0.22, 1.8), M['steel_dark'])
        tr.cylinder_between((tx, -119.5, 20.0), (tx, -100.0, 22.8), 0.12, M['steel'], segments=6)
        tr.cylinder_between((tx, -80.5, 20.0), (tx, -100.0, 22.8), 0.12, M['steel'], segments=6)
    # crane rails + bridge girder at x=181
    for ry in (-118.0, -82.0):
        tr.box((180.0, ry, 13.4), (59.0, 0.5, 0.75), M['steel_dark'])
    tr.box((181.0, -100.0, 14.15), (1.3, 37.4, 1.35), M['steel_dark'])
    tr.box((181.0, -100.0, 14.9), (1.5, 37.4, 0.16), M['paint_yellow'])
    for ry in (-116.0, -84.0):
        tr.box((181.0, ry, 13.75), (2.6, 2.2, 0.9), M['paint_orange'])
    obj_from_builder(tr, 'WEE_F_Hangar_TrussesCrane', coll)
    obj_from_builder(b, 'WEE_F_Hangar_Shell', coll)
    # moving crane trolley (local origin at bridge center height)
    tb = Builder()
    tb.box((0.0, 0.0, 0.0), (3.2, 4.2, 1.2), M['paint_orange'])
    tb.box((0.0, 0.0, 0.7), (2.8, 3.8, 0.12), M['steel_dark'])
    tb.cylinder((0.0, 0.0, -1.4), 0.11, 1.6, M['steel_dark'], segments=8)
    tb.cylinder((0.0, 0.0, -4.0), 0.08, 3.8, M['steel_dark'], segments=8)
    tb.box((0.0, 0.0, -6.0), (0.7, 0.55, 0.9), M['steel'])
    tb.cylinder((0.0, 0.0, -6.5), 0.28, 0.5, M['steel_light'], segments=10, axis='X')
    trolley = obj_from_builder(tb, 'WEE_Anim_F_Crane_Trolley', coll, location=(181.0, -108.0, 14.9))
    trolley['wee_asset'] = 'animated_trolley'
    # mezzanine along north wall + stair from east
    mb = Builder()
    mb.box((184.0, -83.2, 8.7), (46.0, 5.4, 0.35), M['steel_dark'])
    mb.box((184.0, -83.2, 8.9), (45.0, 4.8, 0.05), M['floor_dark'])
    for cx in (162.0, 174.0, 186.0, 198.0):
        mb.box((cx, -86.0, 4.4), (0.5, 0.5, 8.4), M['steel_dark'])
    rail_segment(mb, (161.0, -86.1, 8.9), (207.0, -86.1, 8.9), M['paint_yellow'], spacing=3.6, height=1.1)
    stairs(mb, (205.2, -117.0, 0.35), (205.2, -87.0, 8.9), 4.2, M['steel_dark'])
    rail_segment(mb, (203.2, -117.0, 0.35), (203.2, -87.0, 8.9), M['paint_yellow'], spacing=3.2, height=1.0)
    # storage cages / parts racks on floor
    for i, cx in enumerate((200.0, 204.0)):
        mb.box((cx, -92.0, 1.35), (3.0, 2.2, 2.4), M['steel_dark'])
        mb.box((cx, -90.88, 1.6), (2.6, 0.05, 1.0), M['screen_amber'] if i == 0 else M['screen_cyan'])
        mb.box((cx, -92.0, 2.65), (3.1, 2.3, 0.14), M['steel'])
    for i, cy in enumerate((-111.0, -107.5)):
        mb.box((207.0, cy, 1.15), (2.2, 3.0, 1.9), M['paint_blue'])
        mb.box((207.0, cy, 2.2), (2.3, 3.1, 0.15), M['snow_cap'])
    # workbench along south wall
    mb.box((186.0, -118.2, 1.0), (8.0, 1.3, 0.9), M['steel_dark'])
    mb.box((186.0, -118.2, 1.5), (8.2, 1.4, 0.1), M['steel'])
    for cx in (184.0, 188.0):
        mb.box((cx, -118.9, 1.95), (0.9, 0.12, 0.7), M['screen_cyan'])
    obj_from_builder(mb, 'WEE_F_Hangar_MezzanineStorage', coll)
    # moving mezzanine/crane labels
    add_text('WEE_F_Sign_Int', '维修机库  ·  SERVICE HANGAR  ·  07-F', (150.55, -100.0, 18.3),
             normal=(1, 0, 0), size=0.95, material=M['sign_white'], collection=coll,
             font='cn_bold', extrude=0.025)
    add_text('WEE_F_Sign_Ext', '维修机库  ·  SERVICE HANGAR  ·  07-F', (149.3, -100.0, 18.3),
             normal=(-1, 0, 0), size=0.95, material=M['sign_white'], collection=coll,
             font='cn_bold', extrude=0.025)
    add_text('WEE_F_FloorSign', 'F-07  HANGAR BAY', (180.0, -112.0, 0.22), normal=(0, 0, 1),
             up=(0, 1, 0), size=1.6, material=M['paint_yellow'], collection=coll,
             font='cn_bold', extrude=0.01)


# ------------------------------------------------------------------ G evacuation shaft
def build_evac_shaft(M, C):
    coll = C['WEE_20_BaseStructures']
    b = Builder()
    # concrete pad
    b.box((0.0, 160.0, 0.5), (30.0, 20.0, 1.0), M['concrete'])
    b.box((0.0, 160.0, 1.05), (29.0, 19.0, 0.1), M['concrete_dark'])
    # snow at pad edges
    for (sx, sy) in ((-15.5, 160.0), (15.5, 160.0), (0.0, 149.0), (0.0, 171.0)):
        b.box((sx, sy, 1.2), (3.0, 12.0 if sx != 0 else 4.0, 0.4), M['snow_cap'],
              rot_z=0.0 if sx != 0 else 1.5708)
    # wellhead shaft
    b.cylinder((3.0, 162.0, 3.4), 6.2, 4.6, M['concrete_dark'], segments=36)
    b.flat_ring((3.0, 162.0), 4.2, 6.6, 5.72, M['steel_dark'], segments=36)
    b.flat_ring((3.0, 162.0), 4.6, 6.2, 5.78, M['paint_yellow'], segments=36)
    b.cylinder((3.0, 162.0, 5.5), 4.1, 0.5, M['water_dark'], segments=32)
    # elevator lobby / blast bunker
    b.box((-7.5, 158.0, 3.6), (11.0, 8.0, 5.2), M['concrete'])
    b.box((-7.5, 158.0, 6.5), (11.6, 8.6, 0.5), M['steel_dark'])
    b.box((-7.5, 158.0, 6.95), (11.2, 8.2, 0.35), M['snow_cap'])
    # blast door on south face
    b.box((-7.5, 153.9, 3.4), (3.6, 0.28, 4.2), M['steel_dark'])
    b.box((-7.5, 153.72, 3.4), (2.8, 0.08, 3.4), M['paint_blue'])
    for k in range(5):
        b.box((-10.8 + k * 1.65, 153.68, 1.0), (0.8, 0.1, 0.45),
              M['paint_yellow'] if k % 2 == 0 else M['water_dark'])
    b.box((-7.5, 153.65, 5.85), (6.0, 0.25, 0.85), M['steel_dark'])
    # side vents / pipes
    b.cylinder((8.0, 166.0, 6.5), 1.05, 11.0, M['rust'], segments=14)
    b.cylinder((8.0, 166.0, 12.2), 1.4, 0.5, M['steel_dark'], segments=14)
    b.cylinder((8.0, 166.0, 9.5), 1.18, 0.25, M['steel_light'], segments=14)
    b.cylinder_between((8.0, 166.0, 6.5), (8.0, 164.0, 3.0), 0.65, M['rust'], segments=12)
    # antenna mast
    b.cylinder((10.5, 153.0, 11.5), 0.28, 21.0, M['steel_dark'], segments=10)
    b.box((10.5, 153.0, 20.0), (4.0, 0.2, 0.2), M['steel_light'])
    b.box((10.5, 153.0, 17.0), (0.2, 4.0, 0.2), M['steel_light'])
    b.sphere((10.5, 153.0, 22.2), 0.45, M['beacon_red'], segments=8, rings=5)
    b.box((10.5, 153.0, 22.0), (1.3, 1.3, 0.5), M['steel_dark'])
    # concrete barriers
    for k in range(4):
        b.box((-12.0 + k * 3.2, 150.0, 0.85), (2.4, 0.8, 1.3), M['concrete_dark'])
        b.box((-12.0 + k * 3.2, 150.0, 1.55), (2.4, 0.85, 0.18), M['paint_yellow'])
    obj_from_builder(b, 'WEE_G_EvacShaft', coll)
    add_text('WEE_G_Sign', 'G  撤离井  ·  EVAC SHAFT', (-7.5, 153.48, 5.85),
             normal=(0, -1, 0), size=0.62, material=M['sign_white'], collection=coll,
             font='cn_bold', extrude=0.025)


# ------------------------------------------------------------------ A ice shelf outpost
def build_outpost_A(M, C):
    coll = C['WEE_20_BaseStructures']
    b = Builder()
    # low shelter at west side of A
    sx, sy = -36.0, -286.0
    b.box((sx, sy, 1.8), (11.0, 6.2, 3.2), M['paint_blue'])
    b.box((sx, sy, 0.45), (11.6, 6.8, 0.9), M['concrete_dark'])
    # shallow gable roof
    b.box((sx, sy - 1.7, 4.05), (11.6, 3.5, 0.38), M['steel_dark'], rot=(0.22, 0.0, 0.0))
    b.box((sx, sy + 1.7, 4.05), (11.6, 3.5, 0.38), M['steel_dark'], rot=(-0.22, 0.0, 0.0))
    b.box((sx, sy - 1.7, 4.38), (11.2, 3.3, 0.24), M['snow_cap'], rot=(0.22, 0.0, 0.0))
    b.box((sx, sy + 1.7, 4.38), (11.2, 3.3, 0.24), M['snow_cap'], rot=(-0.22, 0.0, 0.0))
    # door + windows south
    b.box((sx + 2.2, sy - 3.12, 1.55), (1.2, 0.1, 2.2), M['steel_dark'])
    b.box((sx - 2.2, sy - 3.12, 2.15), (2.2, 0.08, 1.0), M['window_warm'])
    b.box((sx + 0.6, sy - 3.12, 2.15), (1.2, 0.08, 1.0), M['window_warm'])
    b.box((sx, sy - 3.2, 3.05), (2.6, 0.2, 0.45), M['steel_dark'])
    # fuel tank / generator
    b.cylinder((sx - 7.2, sy + 1.0, 1.9), 1.5, 3.8, M['paint_white'], segments=18)
    b.cylinder((sx - 7.2, sy + 1.0, 3.9), 1.55, 0.25, M['snow_cap'], segments=18)
    b.cylinder((sx - 7.2, sy + 1.0, 2.6), 1.53, 0.35, M['paint_orange'], segments=18)
    b.cylinder_between((sx - 7.2, sy + 1.0, 2.2), (sx - 5.5, sy + 1.0, 2.2), 0.16, M['rust'], segments=8)
    # comms relay tower at east of A
    tx, ty = 37.0, -297.0
    b.box((tx, ty, 0.6), (5.0, 5.0, 1.2), M['concrete_dark'])
    for dx, dy in ((-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)):
        b.box((tx + dx, ty + dy, 14.0), (0.18, 0.18, 26.0), M['steel_dark'])
    for zz in range(2, 27, 3):
        for (a0, a1) in [((-0.85, -0.85), (0.85, -0.85)), ((0.85, -0.85), (0.85, 0.85)),
                         ((0.85, 0.85), (-0.85, 0.85)), ((-0.85, 0.85), (-0.85, -0.85))]:
            b.cylinder_between((tx + a0[0], ty + a0[1], float(zz)),
                               (tx + a1[0], ty + a1[1], float(zz)), 0.07, M['steel'], segments=6)
    b.cylinder_between((tx - 0.85, ty - 0.85, 2.0), (tx + 0.85, ty + 0.85, 26.0), 0.06,
                       M['steel'], segments=6)
    b.cylinder_between((tx + 0.85, ty - 0.85, 2.0), (tx - 0.85, ty + 0.85, 26.0), 0.06,
                       M['steel'], segments=6)
    # dish
    b.cylinder((tx - 0.8, ty, 20.5), 2.4, 0.5, M['paint_white'], segments=18, axis='X')
    b.cylinder((tx - 0.5, ty, 20.5), 0.45, 1.0, M['steel_dark'], segments=10, axis='X')
    b.sphere((tx, ty, 27.5), 0.5, M['beacon_red'], segments=8, rings=5)
    # small fuel/equipment dump east side
    b.box((tx + 3.8, ty - 1.0, 1.1), (2.6, 3.2, 2.2), M['paint_orange'])
    b.box((tx + 3.8, ty - 1.0, 2.35), (2.8, 3.4, 0.25), M['snow_cap'])
    b.box((tx + 3.8, ty - 2.62, 1.2), (2.0, 0.06, 1.2), M['screen_amber'])
    # A sign arch
    b.box((-9.0, -252.0, 3.6), (0.4, 0.4, 6.8), M['steel_dark'])
    b.box((9.0, -252.0, 3.6), (0.4, 0.4, 6.8), M['steel_dark'])
    b.box((0.0, -252.0, 7.0), (20.0, 0.5, 2.0), M['steel_dark'])
    b.box((0.0, -252.3, 6.45), (19.0, 0.15, 0.35), M['paint_yellow'])
    obj_from_builder(b, 'WEE_A_Outpost', coll)
    add_text('WEE_A_Sign', 'A  冰原前哨  ·  ICE SHELF OUTPOST', (0.0, -252.35, 7.0),
             normal=(0, -1, 0), size=0.86, material=M['sign_white'], collection=coll,
             font='cn_bold', extrude=0.025)


def build_structures(M, C):
    build_base_structures(M, C)
    build_checkpoint(M, C)
    build_pump_hall(M, C)
    build_control_bunker(M, C)
    build_hangar(M, C)
    build_evac_shaft(M, C)
    build_outpost_A(M, C)
