"""Props, containers, barriers, human-scale figures, lamp posts and vehicles."""

import math

import bpy

from wee_common import Builder, obj_from_builder, add_text


def add_container(B, M, x, y, z, rot, mat_key, snow=True, label=None):
    mat = M[mat_key]
    c = math.cos(rot)
    s = math.sin(rot)

    def L(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z + lz)

    B.box(L(0, 0, 1.295), (6.06, 2.44, 2.59), mat, rot_z=rot)
    # frame rails / corner posts
    for lx in (-3.0, 3.0):
        for ly in (-1.19, 1.19):
            B.box(L(lx, ly, 1.3), (0.16, 0.16, 2.56), M['steel_dark'], rot_z=rot)
    for lz in (0.12, 2.47):
        for ly in (-1.21, 1.21):
            B.box(L(0, ly, lz), (6.06, 0.10, 0.18), M['steel_dark'], rot_z=rot)
        for lx in (-3.03, 3.03):
            B.box(L(lx, 0, lz), (0.10, 2.44, 0.18), M['steel_dark'], rot_z=rot)
    # corrugation ribs on long sides
    for lx in (-2.5 + i * 0.45 for i in range(12)):
        for ly in (-1.235, 1.235):
            B.box(L(lx, ly, 1.32), (0.09, 0.05, 2.0), mat, rot_z=rot)
    # door bars on +X end
    for ly in (-0.45, 0.45):
        B.box(L(3.06, ly, 1.3), (0.06, 0.10, 2.1), M['steel_dark'], rot_z=rot)
    if snow:
        B.box(L(0, 0, 2.72), (6.0, 2.4, 0.26), M['snow_cap'], rot_z=rot)
        B.box(L(-0.7, 0.2, 2.86), (3.6, 1.8, 0.16), M['snow_cap'], rot_z=rot + 0.08)


def add_barrel(B, M, x, y, z, mat_key='paint_orange', snow=False):
    B.cylinder((x, y, z + 0.55), 0.47, 1.1, M[mat_key], segments=14)
    B.cylinder((x, y, z + 0.82), 0.485, 0.10, M['steel_dark'], segments=14)
    B.cylinder((x, y, z + 0.28), 0.485, 0.10, M['steel_dark'], segments=14)
    if snow:
        B.cylinder((x, y, z + 1.14), 0.44, 0.10, M['snow_cap'], segments=12)


def add_crate(B, M, x, y, z, sx, sy, sz, rot=0.0, mat_key='steel_dark', snow=True):
    B.box((x, y, z + sz * 0.5), (sx, sy, sz), M[mat_key], rot_z=rot)
    for dz in (0.08, sz - 0.08):
        B.box((x, y, z + dz), (sx + 0.05, sy + 0.05, 0.09), M['steel'], rot_z=rot)
    if snow:
        B.box((x, y, z + sz + 0.09), (sx * 0.94, sy * 0.94, 0.16), M['snow_cap'], rot_z=rot)


def add_barrier(B, M, x, y, z, rot=0.0, mat_key='concrete_dark'):
    B.box((x, y, z + 0.55), (2.5, 0.65, 0.85), M[mat_key], rot_z=rot)
    B.box((x, y, z + 0.95), (2.5, 0.45, 0.25), M['concrete'], rot_z=rot)
    B.box((x, y, z + 0.42), (2.0, 0.67, 0.22), M['paint_yellow'], rot_z=rot)
    B.box((x, y, z + 1.13), (2.35, 0.52, 0.12), M['snow_cap'], rot_z=rot)


def add_person(B, M, x, y, z, rot=0.0, coat='paint_orange', helmet='paint_white'):
    # 1.78 m tall simple worker silhouette
    B.box((x, y, z + 0.45), (0.42, 0.26, 0.88), M['rubber'], rot_z=rot)
    B.box((x, y, z + 1.15), (0.52, 0.32, 0.62), M[coat], rot_z=rot)
    B.box((x, y, z + 1.17), (0.56, 0.36, 0.10), M['paint_white'], rot_z=rot)
    B.sphere((x, y, z + 1.63), 0.16, M[helmet], segments=10, rings=6)
    for side in (-1, 1):
        B.box((x + side * 0.35 * math.cos(rot), y + side * 0.35 * math.sin(rot), z + 1.12),
              (0.14, 0.16, 0.58), M[coat], rot_z=rot)
        B.box((x + side * 0.19 * math.cos(rot + 1.5708),
               y + side * 0.19 * math.sin(rot + 1.5708), z + 0.25),
              (0.20, 0.24, 0.50), M['rubber'], rot_z=rot)


def add_lamp_post(B, M, x, y, z, height=9.5, arm_dir=(0, -1), lamp_mat='lamp_white'):
    ax, ay = arm_dir
    B.cylinder((x, y, z + height * 0.5), 0.17, height, M['steel_dark'], segments=10)
    B.box((x, y, z + 0.35), (0.9, 0.9, 0.7), M['concrete_dark'])
    B.box((x + ax * 0.8, y + ay * 0.8, z + height), (abs(ax) * 1.8 + 0.2, abs(ay) * 1.8 + 0.2, 0.16),
          M['steel_dark'])
    B.box((x + ax * 1.5, y + ay * 1.5, z + height - 0.2),
          (0.9 if ax else 0.35, 0.35 if ax else 0.9, 0.28), M[lamp_mat])
    B.box((x + ax * 1.5, y + ay * 1.5, z + height - 0.02),
          (1.0 if ax else 0.45, 0.45 if ax else 1.0, 0.10), M['steel_dark'])


def build_snow_transport(M, body_key='paint_orange', container_key='paint_blue'):
    b = Builder()
    body = M[body_key]
    # wheels: 6 big wheels
    for sx in (-1.78, 1.78):
        for wy in (-3.66, -0.55, 3.55):
            b.cylinder((sx, wy, 1.02), 0.98, 0.78, M['rubber'], segments=20, axis='X')
            b.cylinder((sx + (0.42 if sx > 0 else -0.42), wy, 1.02), 0.46, 0.12, M['steel'], segments=14, axis='X')
            b.cylinder((sx + (0.50 if sx > 0 else -0.50), wy, 1.02), 0.18, 0.16, M['steel_light'], segments=10, axis='X')
    # chassis + bumpers
    b.box((0.0, 0.0, 1.55), (2.9, 11.2, 0.55), M['steel_dark'])
    b.box((0.0, 5.72, 1.35), (3.2, 0.35, 0.55), M['steel_dark'])
    b.box((0.0, 5.82, 2.55), (2.5, 0.12, 0.45), M['steel'])
    # cab
    b.box((0.0, 4.05, 3.15), (3.1, 3.0, 2.55), body)
    b.box((0.0, 5.58, 3.45), (2.5, 0.08, 1.0), M['glass_dark'])
    for sx in (-1.56, 1.56):
        b.box((sx, 4.3, 3.45), (0.06, 1.6, 0.95), M['glass_dark'])
    b.box((0.0, 4.05, 2.02), (3.2, 3.1, 0.35), M['steel_dark'])
    b.box((0.0, 3.2, 4.55), (3.0, 2.4, 0.26), M['snow_cap'])
    # headlights + beacon + rear lights
    for sx in (-1.05, 1.05):
        b.box((sx, 5.80, 2.3), (0.45, 0.10, 0.28), M['lamp_white'])
        b.box((sx, -5.68, 1.7), (0.35, 0.08, 0.22), M['beacon_red'])
    b.sphere((0.0, 4.0, 4.9), 0.22, M['lamp_amber'], segments=8, rings=5)
    b.cylinder((1.5, 2.4, 3.9), 0.13, 3.6, M['steel_dark'], segments=8)
    # cargo bed + container
    b.box((0.0, -1.75, 1.95), (3.1, 7.5, 0.35), M['steel_dark'])
    c = ContainerHelper(BuilderProxy(b), M, 0.0, -1.9, 2.15, container_key)
    b.box((0.0, -1.75, 2.1), (2.8, 7.0, 0.2), M['steel_dark'])
    # snow on container roof
    b.box((0.0, -1.9, 4.86), (2.5, 5.9, 0.22), M['snow_cap'])
    # side fuel tanks
    for sx in (-1.62, 1.62):
        b.cylinder((sx, 1.9, 1.55), 0.36, 1.6, M['steel'], segments=12, axis='Y')
    return b


class BuilderProxy:
    """Lets add_container draw into an existing Builder at an offset."""
    def __init__(self, B):
        self.B = B
    def box(self, center, size, mat, rot_z=0.0):
        self.B.box(center, size, mat, rot_z=rot_z)


class ContainerHelper:
    """Small wrapper to place the transport cargo container with add_container-like ribs."""
    def __init__(self, proxy, M, x, y, z, mat_key):
        b = proxy.B
        mat = M[mat_key]
        b.box((x, y, z + 1.05), (2.35, 5.8, 2.1), mat)
        for lx in (-1.15, 1.15):
            for ly in (-2.86, 2.86):
                b.box((x + lx, y + ly, z + 1.05), (0.12, 0.12, 2.05), M['steel_dark'])
        for lx in (-0.95, 0.95):
            for ly in (-2.92, 2.92):
                b.box((x + lx, y + ly, z + 1.05), (0.09, 0.05, 1.8), mat)
        b.box((x, y, z + 2.13), (2.4, 5.85, 0.12), M['steel_dark'])


def build_tracked_vehicle(M):
    b = Builder()
    yellow = M['paint_yellow']
    steel = M['steel_dark']
    # tracks (two assemblies)
    for sy in (-1.62, 1.62):
        b.box((0.0, sy, 0.95), (8.8, 0.7, 1.35), M['rubber'])
        b.box((0.0, sy, 1.68), (8.2, 0.66, 0.22), steel)
        for tx in (-3.6, -1.8, 0.0, 1.8, 3.6):
            b.cylinder((tx, sy, 1.0), 0.56, 0.72, steel, segments=14, axis='Y')
            b.cylinder((tx, sy + (0.39 if sy > 0 else -0.39), 1.0), 0.22, 0.12,
                       M['steel_light'], segments=10, axis='Y')
        # tread pads around bottom
        for k in range(16):
            b.box((-4.1 + k * 0.55, sy, 0.34), (0.38, 0.72, 0.14), steel)
    # hull
    b.box((0.0, 0.0, 2.2), (7.8, 3.1, 1.9), yellow)
    b.box((0.0, 0.0, 1.24), (8.1, 3.3, 0.4), steel)
    # cab toward -X
    b.box((-2.4, 0.0, 3.65), (2.3, 2.8, 1.8), yellow)
    b.box((-3.57, 0.0, 3.85), (0.08, 2.3, 0.95), M['glass_dark'])
    for sy in (-1.42, 1.42):
        b.box((-2.4, sy, 3.85), (1.4, 0.06, 0.9), M['glass_dark'])
    b.box((-2.4, 0.0, 4.62), (2.2, 2.6, 0.22), M['snow_cap'])
    # engine deck / exhaust
    b.box((1.4, 0.0, 3.4), (3.4, 2.7, 0.9), steel)
    b.cylinder((2.3, 1.1, 4.35), 0.16, 1.7, steel, segments=8)
    b.cylinder((2.3, 1.1, 5.25), 0.25, 0.25, M['rust'], segments=8)
    b.sphere((0.8, 0.0, 3.95), 0.22, M['lamp_amber'], segments=8, rings=5)
    # front plow/crane arm
    b.box((-4.45, 0.0, 2.1), (1.3, 2.4, 0.9), steel)
    b.cylinder_between((-4.5, 0.0, 2.3), (-6.5, 0.0, 1.15), 0.3, M['rust'], segments=12)
    b.box((-6.65, 0.0, 1.0), (0.35, 4.0, 1.15), yellow, rot=(0.0, 0.25, 0.0))
    b.box((-6.75, 0.0, 0.38), (0.45, 4.1, 0.18), steel)
    # headlights / beacon / hazard
    for sy in (-0.95, 0.95):
        b.box((-4.1, sy, 2.85), (0.12, 0.42, 0.28), M['lamp_white'])
        b.box((-3.75, sy * 1.65, 1.45), (3.5, 0.12, 0.35), M['paint_yellow'])
    b.sphere((-2.4, 0.0, 4.95), 0.25, M['lamp_amber'], segments=8, rings=5)
    # rear equipment / spare
    b.box((3.9, 0.0, 2.5), (1.0, 2.6, 1.8), steel)
    b.cylinder((4.3, -0.6, 2.7), 0.55, 0.55, M['rubber'], segments=14, axis='Y')
    return b


def build_props_vehicles(M, C):
    props = C['WEE_40_Props']
    vehicles = C['WEE_50_Vehicles']
    base = C['WEE_20_BaseStructures']
    interior = C['WEE_30_Interiors']
    p = Builder()

    # ---------------------------------------------------------------- containers
    containers = [
        # A outpost
        (-25.0, -293.0, 0.0, 0.08, 'paint_orange'),
        (-31.5, -285.0, 0.0, -0.12, 'paint_blue'),
        (-25.5, -293.0, 2.86, 0.05, 'paint_red'),
        (28.0, -295.0, 0.0, 0.22, 'paint_red'),
        (33.0, -287.5, 0.0, -0.05, 'paint_orange'),
        (27.5, -278.0, 0.0, 0.3, 'paint_white'),
        # checkpoint / B
        (-15.5, -177.5, 0.0, 0.02, 'paint_blue'),
        (16.5, -177.0, 0.0, -0.06, 'paint_orange'),
        (23.5, -183.0, 0.0, 0.15, 'paint_white'),
        # west / east routes
        (-108.0, -204.0, 0.0, -0.18, 'paint_white'),
        (-112.0, -196.0, 0.0, 0.05, 'paint_orange'),
        (102.0, -204.0, 0.0, 0.15, 'paint_blue'),
        (108.0, -196.0, 0.0, -0.05, 'paint_red'),
        (214.0, -129.0, 0.0, 0.04, 'paint_orange'),
        # outside C / D
        (206.0, 15.0, 0.0, 0.06, 'paint_white'),
        (-198.0, -59.0, 0.0, 0.08, 'paint_blue'),
        # on the deck
        (-56.0, -111.0, 8.03, -0.35, 'paint_blue'),
        (56.0, -111.0, 8.03, 0.35, 'paint_orange'),
    ]
    for (x, y, z, rot, key) in containers:
        add_container(p, M, x, y, z, rot, key)
    # one container as a checkpoint guard post annex? (small, off road)
    # crates / pallets
    crate_specs = [
        (-34, -292.5, 0.0, 1.4, 1.2, 1.2, 0.2, 'steel_dark'),
        (-34.5, -292.0, 1.25, 1.0, 1.0, 0.9, -0.1, 'paint_orange'),
        (-20.0, -283.0, 0.0, 1.6, 1.4, 1.1, 0.3, 'paint_blue'),
        (-18.0, -284.0, 0.0, 1.2, 1.0, 0.9, 0.0, 'steel_dark'),
        (20.0, -287.0, 0.0, 1.8, 1.3, 1.2, -0.2, 'steel_dark'),
        (22.0, -288.5, 0.0, 1.2, 1.2, 1.0, 0.4, 'paint_orange'),
        (-12.0, -180.5, 0.0, 1.5, 1.2, 1.1, 0.1, 'steel_dark'),
        (18.0, -173.5, 0.0, 1.7, 1.3, 1.2, -0.2, 'steel_dark'),
        (19.5, -175.2, 0.0, 1.0, 1.0, 0.9, 0.3, 'paint_orange'),
        (12.0, -181.0, 0.0, 1.4, 1.2, 1.2, 0.0, 'paint_blue'),
        (206.0, -86.0, 0.2, 1.8, 1.4, 1.3, 0.1, 'paint_orange'),
        (207.8, -83.0, 0.2, 1.4, 1.2, 1.1, -0.3, 'steel_dark'),
        (200.5, -74.0, 0.0, 1.8, 1.4, 1.2, 0.2, 'paint_blue'),
        (-196.0, -60.0, 0.0, 1.6, 1.4, 1.1, 0.1, 'steel_dark'),
        (30.0, -300.0, 0.0, 1.6, 1.2, 1.0, 0.4, 'paint_red'),
        (-45.0, -113.0, 8.05, 1.3, 1.1, 1.0, 0.2, 'steel_dark'),
        (32.0, -118.0, 8.05, 1.4, 1.2, 1.0, -0.2, 'paint_blue'),
        (22.0, -74.0, 8.05, 1.4, 1.2, 1.0, 0.2, 'paint_orange'),
        (-18.0, -78.0, 8.05, 1.2, 1.2, 1.0, -0.3, 'steel_dark'),
    ]
    for (x, y, z, sx, sy, sz, rot, key) in crate_specs:
        add_crate(p, M, x, y, z, sx, sy, sz, rot, key)
    # barrels
    barrel_specs = [
        (-38, -290, 0.0, 'paint_orange', True), (-39, -288.5, 0.0, 'paint_blue', True),
        (-37.5, -287.5, 0.0, 'paint_orange', True), (-18.5, -286.5, 0.0, 'paint_red', True),
        (18.5, -283.0, 0.0, 'paint_blue', True), (19.5, -281.5, 0.0, 'paint_orange', True),
        (-13.0, -178.5, 0.0, 'paint_blue', True), (14.5, -180.0, 0.0, 'paint_orange', True),
        (15.5, -179.0, 0.0, 'paint_orange', True), (200.5, -92.0, 0.2, 'paint_blue', True),
        (201.5, -91.0, 0.2, 'paint_orange', True), (206.5, -76.0, 0.0, 'paint_red', True),
        (-196.5, -96.5, 0.0, 'paint_blue', True), (-196.5, -95.0, 0.0, 'paint_orange', True),
        (-60.0, -109.0, 8.05, 'paint_orange', False), (-58.5, -108.0, 8.05, 'paint_blue', False),
        (34.0, -117.0, 8.05, 'paint_red', False),
        (-20.0, -80.5, 8.05, 'paint_blue', False), (24.0, -75.5, 8.05, 'paint_orange', False),
    ]
    for (x, y, z, key, snow) in barrel_specs:
        add_barrel(p, M, x, y, z, key, snow)
    # concrete barriers
    barrier_specs = [
        (-7.8, -188.0, 0.0, 0.0), (7.8, -188.0, 0.0, 0.0),
        (-9.5, -154.0, 0.0, 0.0), (9.5, -154.0, 0.0, 0.0),
        (-50, -258, 0.0, 0.15), (-43, -256, 0.0, 0.2),
        (52, -263, 0.0, -0.12), (59, -260, 0.0, 0.1),
        (-92, -152, 0.0, 0.9), (-88, -145, 0.0, 0.8),
        (95, -160, 0.0, -0.8), (92, -153, 0.0, -0.7),
        (142, -122, 0.0, 1.5708), (142, -78, 0.0, 1.5708),
        (-20, 151.0, 1.1, 0.0), (-15, 150.8, 1.1, 0.0),
    ]
    for (x, y, z, rot) in barrier_specs:
        add_barrier(p, M, x, y, z, rot)
    # human figures
    humans = [
        (-6.3, -170.0, 0.08, 0.5, 'paint_orange', 'paint_white'),
        (9.9, -171.0, 0.08, -0.6, 'paint_orange', 'paint_white'),
        (-17.0, -66.0, 8.05, 0.4, 'paint_orange', 'paint_white'),
        (-8.0, -78.0, 8.05, -0.3, 'paint_blue', 'paint_white'),
        (-176.0, -99.5, 0.22, 0.8, 'paint_orange', 'paint_yellow'),
        (176.0, -98.5, 0.2, -0.7, 'paint_blue', 'paint_yellow'),
        (-27.0, -281.5, 0.08, 0.4, 'paint_orange', 'paint_white'),
        (-11.0, 152.0, 1.1, 0.3, 'paint_orange', 'paint_white'),
        (14.0, -64.0, 8.05, 0.5, 'paint_orange', 'paint_white'),
        (-4.0, -76.0, 8.05, -0.4, 'paint_blue', 'paint_yellow'),
    ]
    for (x, y, z, rot, coat, helm) in humans:
        add_person(p, M, x, y, z, rot, coat, helm)
    # lamp posts
    lamp_specs = [
        (-18.0, -259.0, 0.0, 9.5, (0.0, -1.0), 'lamp_white'),
        (18.0, -259.0, 0.0, 9.5, (0.0, -1.0), 'lamp_white'),
        (43.0, -292.0, 0.0, 11.0, (-1.0, 0.0), 'lamp_white'),
        (-133.5, -96.0, 0.0, 9.0, (-1.0, 0.0), 'lamp_amber'),
        (-190.0, -108.5, 0.0, 8.0, (0.0, 1.0), 'lamp_amber'),
        (146.0, -127.0, 0.0, 11.0, (1.0, 0.0), 'lamp_white'),
        (146.0, -73.0, 0.0, 11.0, (1.0, 0.0), 'lamp_white'),
        (150.0, 14.0, 0.0, 9.0, (1.0, 0.0), 'lamp_amber'),
        (203.0, 55.0, 0.0, 9.0, (-1.0, 0.0), 'lamp_white'),
        (-17.0, 148.0, 1.1, 8.0, (1.0, 0.0), 'lamp_amber'),
        (32.0, -117.0, 8.05, 8.5, (0.0, 1.0), 'lamp_amber'),
        (-32.0, -117.0, 8.05, 8.5, (0.0, 1.0), 'lamp_amber'),
        (104.0, -18.0, 8.05, 8.0, (-1.0, 0.0), 'lamp_white'),
        (-104.0, -18.0, 8.05, 8.0, (1.0, 0.0), 'lamp_white'),
    ]
    for (x, y, z, h, arm, mat) in lamp_specs:
        add_lamp_post(p, M, x, y, z, height=h, arm_dir=arm, lamp_mat=mat)
    obj_from_builder(p, 'WEE_Props_ContainersCratesBarriersPeopleLamps', props)

    # ---------------------------------------------------------------- snow transport parked at checkpoint
    tb = build_snow_transport(M, 'paint_orange', 'paint_blue')
    parked = obj_from_builder(tb, 'WEE_Veh_SnowTransport_Parked', vehicles, location=(17.0, -193.0, 0.12))
    parked.rotation_euler = (0.0, 0.0, -0.35)
    # ---------------------------------------------------------------- convoy truck (animated)
    cb = build_snow_transport(M, 'paint_orange', 'paint_blue')
    convoy = obj_from_builder(cb, 'WEE_Anim_Veh_Convoy', vehicles, location=(-1.2, -334.0, 0.10))
    convoy['wee_asset'] = 'animated_convoy'
    convoy['wee_anim_route'] = 'central_south_to_checkpoint'
    # ---------------------------------------------------------------- tracked maintenance vehicle inside hangar
    vb = build_tracked_vehicle(M)
    mv = obj_from_builder(vb, 'WEE_Veh_TrackedMaintenance', vehicles, location=(176.0, -107.5, 0.2))
    mv.rotation_euler = (0.0, 0.0, 0.0)
    # small snowmobile / cargo sled near A
    sb = Builder()
    sb.box((0.0, 0.0, 0.75), (1.6, 3.0, 0.5), M['steel_dark'])
    sb.box((0.0, 0.6, 1.05), (1.3, 1.2, 0.55), M['paint_orange'])
    for sx in (-0.85, 0.85):
        sb.box((sx, 0.3, 0.35), (0.28, 2.4, 0.28), M['rubber'])
    for sx in (-0.5, 0.5):
        sb.cylinder_between((sx, -3.6, 0.55), (sx, -1.4, 0.55), 0.06, M['rust'], segments=6)
    sb.box((0.0, -2.6, 0.8), (1.5, 2.0, 0.4), M['snow_cap'])
    sb.box((0.0, -2.6, 1.1), (1.2, 1.7, 0.35), M['paint_blue'])
    sled = obj_from_builder(sb, 'WEE_Veh_CargoSled_A', vehicles, location=(14.0, -283.0, 0.12))
    sled.rotation_euler = (0.0, 0.0, 0.35)

    # ---------------------------------------------------------------- interior-only small props (tools etc.)
    ip = Builder()
    # pump hall: buckets, tool cart, floor pipes
    ip.box((-144.0, -99.0, 0.85), (1.8, 2.8, 1.3), M['paint_orange'])
    ip.box((-144.0, -99.0, 1.55), (1.9, 2.9, 0.12), M['steel'])
    for (bx, by) in ((-184.0, -98.5), (-183.0, -97.0), (-149.0, -92.0)):
        ip.cylinder((bx, by, 0.68), 0.36, 0.9, M['paint_blue'], segments=12)
    ip.box((-151.0, -98.0, 1.0), (2.4, 0.9, 0.8), M['steel_dark'])
    ip.box((-151.0, -98.0, 1.45), (2.2, 0.8, 0.1), M['steel'])
    obj_from_builder(ip, 'WEE_C_PumpHall_SmallProps', interior)
    dh = Builder()
    # hangar: tool chest, cones, spare track, pallet
    dh.box((193.0, -116.5, 0.85), (2.6, 1.2, 1.2), M['steel_dark'])
    for k in range(3):
        dh.box((193.0, -115.88, 0.5 + k * 0.32), (2.2, 0.06, 0.18), M['paint_orange'] if k == 1 else M['steel'])
    for (cx, cy) in ((188.0, -99.0), (190.5, -99.0), (193.0, -99.0)):
        dh.cylinder((cx, cy, 0.5), 0.28, 1.0, M['paint_orange'], segments=12, top_radius=0.06)
        dh.cylinder((cx, cy, 0.08), 0.34, 0.12, M['steel_dark'], segments=12)
    dh.box((162.0, -94.0, 0.85), (3.0, 2.0, 1.3), M['paint_blue'])
    dh.box((162.0, -94.0, 1.55), (2.8, 1.8, 0.1), M['snow_cap'])
    obj_from_builder(dh, 'WEE_F_Hangar_SmallProps', interior)

    # ---------------------------------------------------------------- signs on props (self-built markings)
    add_text('WEE_Props_Sign_UEG', 'UEG 联合政府', (-20.0, -281.5, 4.3), normal=(0, -1, 0),
             size=0.55, material=M['sign_amber'], collection=props, font='cn_bold', extrude=0.02)
    add_text('WEE_Props_Sign_A_CN', '冰原前哨  A', (-36.0, -289.3, 3.75),
             normal=(0, -1, 0), size=0.58, material=M['sign_white'], collection=props,
             font='cn_bold', extrude=0.02)
    add_text('WEE_Props_Sign_Hazard', '高压危险  HIGH VOLTAGE', (-165.0, -104.85, 5.95),
             normal=(0, -1, 0), size=0.45, material=M['sign_amber'], collection=props,
             font='cn_bold', extrude=0.02)
    add_text('WEE_Props_Sign_Restricted', '禁止入内  RESTRICTED', (174.0, 18.4, 4.9),
             normal=(0, -1, 0), size=0.38, material=M['sign_amber'], collection=props,
             font='cn_bold', extrude=0.02)
    build_settlements(M, C)


def _prefab_module(B, M, x, y, w, d, h, rot, mat_key, style=0):
    ca, sa = math.cos(rot), math.sin(rot)

    def L(lx, ly, lz):
        return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, 0.08 + lz)

    B.box(L(0, 0, 0.35), (w + 0.5, d + 0.5, 0.7), M['concrete_dark'], rot_z=rot)
    B.box(L(0, 0, h * 0.5 + 0.2), (w, d, h), M[mat_key], rot_z=rot)
    B.box(L(0, 0, h + 0.4), (w * 0.96, d * 0.96, 0.28), M['snow_soft'], rot_z=rot)
    B.box(L(0.1, 0.05, h + 0.64), (w * 0.72, d * 0.62, 0.22), M['snow_soft'], rot_z=rot + 0.03)
    for side in (-1, 1):
        ly = side * (d / 2 + 0.035)
        n = max(1, int(w / 2.3))
        for i in range(n):
            lx = -w * 0.36 + (i + 0.5) * w * 0.72 / n
            key = 'window_warm' if (i + style) % 3 == 0 else ('window_glow' if (i + style) % 3 == 1 else 'glass_dark')
            B.box(L(lx, ly, h * 0.58 + 0.2), (0.9, 0.06, 0.55), M[key], rot_z=rot)
            B.box(L(lx, ly + side * 0.02, h * 0.58 + 0.52), (1.08, 0.08, 0.10), M['hull_dark'], rot_z=rot)
            B.box(L(lx, ly + side * 0.02, h * 0.58 - 0.12), (1.08, 0.08, 0.10), M['hull_dark'], rot_z=rot)
    # roof equipment / antenna / door
    B.box(L(w * 0.18, d * 0.12, h + 0.85), (1.5, 1.2, 0.55), M['hull_dark'], rot_z=rot)
    B.box(L(w * 0.18, d * 0.12, h + 1.2), (1.0, 0.8, 0.22), M['hull_light'], rot_z=rot)
    if style % 3 == 0:
        B.cylinder(L(-w * 0.26, d * 0.18, h + 1.7), 0.11, 2.4, M['hull_light'], segments=6)
        B.sphere(L(-w * 0.26, d * 0.18, h + 2.95), 0.16, M['beacon_red'], segments=6, rings=4)
    B.box(L(w * 0.27, -(d / 2 + 0.05), 1.15), (1.0, 0.08, 2.0), M['hull_dark'], rot_z=rot)
    B.box(L(w * 0.27, -(d / 2 + 0.11), 2.25), (1.3, 0.06, 0.16), M['lamp_amber'], rot_z=rot)


def build_settlements(M, C):
    props = C['WEE_40_Props']
    B = Builder()
    clusters = {
        'NW': [
            (-218, 30, 10, 6.5, 4.2, 0.08, 'hull_mid', 0), (-203, 32, 8, 6, 3.6, -0.05, 'hull_dark', 1),
            (-188, 27, 11, 6.5, 4.5, 0.10, 'hull', 2), (-219, 48, 7, 8, 3.4, 0.02, 'hull_dark', 2),
            (-202, 49, 9, 7, 3.8, -0.08, 'hull_mid', 0), (-186, 43, 8, 8, 4.8, 0.05, 'concrete', 1),
            (-216, 65, 12, 6, 4.0, -0.04, 'hull', 2), (-198, 64, 7, 6, 3.0, 0.06, 'hull_dark', 1),
            (-183, 59, 9, 6, 4.0, 0.02, 'hull_mid', 2),
        ],
        'NE': [
            (90, 90, 9, 6, 3.5, 0.05, 'hull_mid', 0), (104, 86, 8, 6, 4.0, -0.04, 'hull_dark', 1),
            (120, 88, 10, 6, 3.8, 0.06, 'hull', 2), (92, 104, 7, 7, 3.2, 0.0, 'concrete', 1),
            (108, 103, 9, 6, 4.2, -0.05, 'hull_mid', 0), (124, 102, 8, 6, 3.4, 0.08, 'hull_dark', 2),
            (100, 120, 11, 6, 4.0, 0.02, 'hull', 1), (116, 119, 8, 6, 3.5, -0.06, 'hull_mid', 2),
            (88, 119, 7, 5, 3.0, 0.05, 'hull_dark', 0),
        ],
        'SE': [
            (98, -236, 10, 6, 3.8, 0.10, 'hull_mid', 0), (114, -233, 8, 6, 3.4, -0.06, 'hull_dark', 1),
            (128, -242, 9, 6, 4.2, 0.04, 'hull', 2), (106, -252, 9, 6, 3.6, -0.03, 'concrete', 1),
            (122, -255, 8, 6, 4.0, 0.07, 'hull_mid', 0), (92, -253, 7, 6, 3.2, 0.01, 'hull_dark', 2),
        ],
    }
    for cname, mods in clusters.items():
        for (x, y, w, d, h, rot, matk, style) in mods:
            _prefab_module(B, M, x, y, w, d, h, rot, matk, style)
    # small tanks / pipe racks beside clusters
    for (tx, ty, tr, th, matk) in ((-224, 10, 2.4, 5.5, 'paint_white'), (-168, 22, 2.8, 6.0, 'hull_mid'),
                                    (80, 72, 2.4, 5.2, 'paint_white'), (134, 128, 2.6, 5.8, 'hull_mid'),
                                    (86, -236, 2.2, 5.0, 'paint_white'), (136, -252, 2.4, 5.5, 'hull_mid')):
        B.cylinder((tx, ty, th * 0.5 + 0.1), tr, th, M[matk], segments=18)
        B.cylinder((tx, ty, th + 0.35), tr * 0.8, 0.4, M['snow_soft'], segments=18)
        B.cylinder((tx, ty, th * 0.65), tr + 0.18, 0.35, M['hull_dark'], segments=18)
    # small street/area lamps for settlement clusters
    for (lx, ly) in ((-226, 42), (-176, 40), (-212, 74), (96, 100), (130, 94), (94, 132),
                     (102, -226), (130, -230), (112, -262)):
        B.cylinder((lx, ly, 2.6), 0.12, 5.2, M['hull_dark'], segments=8)
        B.box((lx, ly, 5.25), (0.45, 0.45, 0.25), M['lamp_white'])
        B.box((lx, ly, 5.48), (0.7, 0.7, 0.16), M['hull_dark'])
        B.sphere((lx + 0.25, ly, 5.65), 0.22, M['lamp_amber'] if int(abs(lx)) % 2 else M['lamp_cyan'],
                 segments=7, rings=4)
    obj_from_builder(B, 'WEE_Props_SettlementClusters', props)


def build_checks_vehicles(M, C):
    pass

    pass
