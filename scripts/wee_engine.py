"""Hero planetary engine v3 — target-effect board implementation.

Exterior shape strictly follows references 01 + 12 (user-confirmed exterior):
wide shallow saucer base, radial arms, open maintenance bays, central ring-crown
drum as the top with a circular glowing emitter grid.  13 is used only for the
crown surface structure; 11/14 are interior ignition-system references used on
the E injector ring only.  All geometry is original procedural bmesh.

Scene units: metres.  Engine centre (0, 0, 0).  Saucer outer radius 132 m.
"""

import math

import bmesh
import bpy
from mathutils import Vector

from wee_common import Builder, obj_from_builder, add_text


# ====================================================================== helpers
def _radial(angle, r, z=0.0, lateral=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    return (r * ca - lateral * sa, r * sa + lateral * ca, z)


def _arc_box(B, a, r, z, radial, tang, height, mat):
    B.box(_radial(a, r, z), (radial, tang, height), mat, rot_z=a)


def _revolve(B, profile, seg, mat, smooth=True):
    """Revolve a closed 2D (r,z) polygon around Z with crisp profile corners.

    Every profile edge uses its own vertex ring so that shading is smooth
    around the circumference but hard between machined profile faces.
    """
    bm = B.bm
    idx = B.mat(mat)
    n = len(profile)
    for p in range(n):
        r0, z0 = profile[p]
        r1, z1 = profile[(p + 1) % n]
        if abs(r0 - r1) < 1e-6 and abs(z0 - z1) < 1e-6:
            continue
        ring0, ring1 = [], []
        for j in range(seg):
            a = 2.0 * math.pi * j / seg
            ct, st = math.cos(a), math.sin(a)
            ring0.append(bm.verts.new((r0 * ct, r0 * st, z0)))
            ring1.append(bm.verts.new((r1 * ct, r1 * st, z1)))
        for j in range(seg):
            k = (j + 1) % seg
            f = bm.faces.new((ring0[j], ring0[k], ring1[k], ring1[j]))
            f.material_index = idx
            f.smooth = smooth


def _dome_z(r):
    """Saucer dome profile: inner r=56 -> z=56, outer r=124 -> z=9.5."""
    t = max(0.0, min(1.0, (124.0 - r) / 68.0))
    return 9.5 + 46.5 * (0.55 * t + 0.45 * t * t)


def _dome_patch(B, r0, r1, a0, a1, zfun, offset, thick, mat_top, mat_side,
                nr=5, na=4, bottom=True, smooth=True):
    """Curved solid shell patch following a radial height function."""
    bm = B.bm
    it, isd = B.mat(mat_top), B.mat(mat_side)
    top, bot = [], []
    for i in range(nr + 1):
        r = r0 + (r1 - r0) * i / nr
        z = zfun(r) + offset
        rowt, rowb = [], []
        for j in range(na + 1):
            a = a0 + (a1 - a0) * j / na
            x, y = r * math.cos(a), r * math.sin(a)
            rowt.append(bm.verts.new((x, y, z)))
            if bottom:
                rowb.append(bm.verts.new((x, y, z - thick)))
        top.append(rowt)
        if bottom:
            bot.append(rowb)

    def face(vs, mat, sm):
        f = bm.faces.new(vs)
        f.material_index = mat
        f.smooth = sm

    for i in range(nr):
        for j in range(na):
            face((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]), it, smooth)
            if bottom:
                face((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]), isd, False)
    if bottom:
        for j in range(na):
            face((top[nr][j], top[nr][j + 1], bot[nr][j + 1], bot[nr][j]), isd, False)
            face((top[0][j + 1], top[0][j], bot[0][j], bot[0][j + 1]), isd, False)
        for i in range(nr):
            face((top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0]), isd, False)
            face((top[i + 1][na], top[i][na], bot[i][na], bot[i + 1][na]), isd, False)


def _cone_patch(B, z0, z1, r0, r1, a0, a1, offset, thick, mat_top, mat_side,
                nz=3, na=4, smooth=True):
    """Curved patch on a vertical cone/frustum wall (radius linear in z)."""
    bm = B.bm
    it, isd = B.mat(mat_top), B.mat(mat_side)
    top, bot = [], []
    for i in range(nz + 1):
        t = i / nz
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t + offset
        rowt, rowb = [], []
        for j in range(na + 1):
            a = a0 + (a1 - a0) * j / na
            x, y = r * math.cos(a), r * math.sin(a)
            rowt.append(bm.verts.new((x, y, z)))
            rowb.append(bm.verts.new(((r - thick) * math.cos(a), (r - thick) * math.sin(a), z)))
        top.append(rowt)
        bot.append(rowb)

    def face(vs, mat, sm):
        f = bm.faces.new(vs)
        f.material_index = mat
        f.smooth = sm

    for i in range(nz):
        for j in range(na):
            face((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]), it, smooth)
            face((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]), isd, False)
        face((top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0]), isd, False)
        face((top[i + 1][na], top[i][na], bot[i][na], bot[i + 1][na]), isd, False)
    for j in range(na):
        face((top[0][j + 1], top[0][j], bot[0][j], bot[0][j + 1]), isd, False)
        face((top[nz][j], top[nz][j + 1], bot[nz][j + 1], bot[nz][j]), isd, False)


def _loft_arm(B, M, deg, stations, mat_main, mat_top):
    """Smooth rounded-top radial arm lofted through stations (r, z_top, hw_top, hw_bottom)."""
    bm = B.bm
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    it, im, iside = B.mat(mat_top), B.mat(mat_main), B.mat(M['hull_dark'])

    def P(r, lat, z):
        return (r * ca - lat * sa, r * sa + lat * ca, z)

    rings = []
    for (r, zt, wt, wb) in stations:
        zb = 8.0 if r <= 130.0 else 0.0
        h = max(1.0, zt - zb)
        sec = [(-wb, zb), (wb, zb), (wb, zb + 0.58 * h), (wt * 1.06, zt - 1.0),
               (wt * 0.80, zt - 0.15), (0.0, zt + 0.35), (-wt * 0.80, zt - 0.15),
               (-wt * 1.06, zt - 1.0), (-wb, zb + 0.58 * h)]
        rings.append([bm.verts.new(P(r, lat, z)) for (lat, z) in sec])
    nsec = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(nsec):
            k = (j + 1) % nsec
            f = bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
            if j in (3, 4, 5, 6):
                f.material_index = it
                f.smooth = True
            elif j in (2, 7):
                f.material_index = im
                f.smooth = True
            else:
                f.material_index = iside
                f.smooth = False
    f = bm.faces.new(tuple(reversed(rings[0])))
    f.material_index = im
    f = bm.faces.new(tuple(rings[-1]))
    f.material_index = iside


def _blade_fin(B, M, deg, pts, half_thick, mat):
    """Extruded fin polygon in the radial-vertical plane."""
    bm = B.bm
    a = math.radians(deg)
    va, vb = [], []
    for (r, z) in pts:
        va.append(bm.verts.new(_radial(a, r, z, -half_thick)))
        vb.append(bm.verts.new(_radial(a, r, z, half_thick)))
    idx = B.mat(mat)
    f = bm.faces.new(va)
    f.material_index = idx
    f = bm.faces.new(list(reversed(vb)))
    f.material_index = idx
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((va[i], va[j], vb[j], vb[i]))
        f.material_index = idx
        f.smooth = False


def _louver(B, M, a, r, z, depth, tang, height, frame_mat=None, recess_mat=None,
            radial_scale=1.0):
    frame_mat = frame_mat or M['hull_mid']
    recess_mat = recess_mat or M['grille']
    # outer frame
    _arc_box(B, a, r, z, depth, tang, height, frame_mat)
    # dark recessed face on the outboard side
    r_face = r + depth * 0.5 * radial_scale + 0.12
    _arc_box(B, a, r_face, z, 0.25, tang * 0.78, height * 0.72, recess_mat)
    # horizontal slats
    for k in range(3):
        zz = z + (k - 1) * height * 0.22
        _arc_box(B, a, r_face + 0.12, zz, 0.18, tang * 0.82, height * 0.075, M['hull_light'])
    # top/bottom lips
    _arc_box(B, a, r + 0.3, z + height * 0.5, depth * 1.05, tang * 1.04, height * 0.10, M['hull_light'])
    _arc_box(B, a, r + 0.3, z - height * 0.5, depth * 1.05, tang * 1.04, height * 0.10, M['hull_dark'])


# ====================================================================== saucer base
def _build_saucer(M, C, engine):
    base = Builder()
    # plinth / snow-level base disc with chamfered outer edge
    base.cylinder((0, 0, 4.0), 132.0, 8.0, M['hull_shadow'], segments=96)
    # outer rim skirt (machined bands, ribs, snow lip)
    _revolve(base, [(130.5, 0.0), (133.0, 0.0), (133.6, 1.4), (134.0, 6.6), (133.4, 8.2),
                    (131.6, 9.6), (130.8, 9.6), (130.5, 8.6)], 128, M['hull_dark'])
    _revolve(base, [(131.0, 7.0), (132.2, 7.0), (132.4, 9.2), (131.8, 10.8), (130.4, 11.6),
                    (129.0, 10.9), (129.0, 8.2)], 128, M['hull_mid'])
    # outer skirt ribs and recessed utility bays
    for k in range(96):
        a = math.radians(k * 3.75 + 1.875)
        if 260.0 <= (k * 3.75 + 1.875) <= 280.0:
            continue
        _arc_box(base, a, 133.9, 4.4, 0.8, 1.6, 6.0, M['hull_dark'] if k % 4 else M['hull'])
        if k % 6 == 2:
            _arc_box(base, a, 134.1, 4.7, 0.5, 4.2, 3.2, M['grille'])
            _arc_box(base, a, 134.35, 6.4, 0.3, 4.4, 0.35, M['hull_light'])
        if k % 8 == 3:
            base.sphere(_radial(a, 134.3, 3.0), 0.32, M['lamp_amber'], segments=7, rings=4)
    # rim lip ring (continuous, low chamfered machined ring) with gap for south ramp
    _revolve(base, [(125.2, 7.6), (128.2, 7.6), (130.2, 8.4), (130.6, 9.4), (129.8, 10.7),
                    (127.6, 11.4), (125.4, 10.8), (124.7, 9.4)], 128, M['hull_mid'])
    # deck floor visible in the south access bay (dark machined plating)
    base.flat_ring((0, 0), 56.0, 128.5, 8.03, M['floor_dark'], segments=96)
    for k in range(36):
        a = math.radians(k * 10.0 + 5.0)
        if 236.0 <= k * 10.0 + 5.0 <= 304.0 or k in (34, 35, 0, 1, 18, 19):
            pass
        _arc_box(base, a, 119.0, 8.07, 16.0, 0.22, 0.03, M['hull_shadow'])

    # ---- rim armor tiles (rings of curved solid plates) -------------------
    rim_bands = [(113.0, 118.3), (119.3, 124.5), (125.5, 130.2)]
    gates = [(263.0, 277.0), (345.0, 353.0), (187.0, 195.0)]  # south ramp, east/west ramps

    def _in_gate(deg):
        for g0, g1 in gates:
            if g0 <= deg <= g1:
                return True
        return False

    for bi, (r0, r1) in enumerate(rim_bands):
        count = 48 if bi < 2 else 60
        step = 360.0 / count
        for k in range(count):
            mid = (k + 0.5) * step
            if _in_gate(mid):
                continue
            a0 = math.radians(k * step + 0.35)
            a1 = math.radians((k + 1) * step - 0.35)
            mat = [M['hull_mid'], M['hull'], M['hull_dark'], M['hull']][(k + bi) % 4]
            off = 0.35 + (0.22 if (k * 3 + bi) % 5 == 0 else 0.0)
            _dome_patch(base, r0, r1, a0, a1, lambda r: 8.0 + (r - 120.0) * 0.02, off, 0.55,
                        mat, M['hull_dark'], nr=2, na=3)
            if bi >= 1 and (k * 7 + bi) % 5 in (0, 1):
                _dome_patch(base, r0 + 0.8, r1 - 0.8, a0 + math.radians(1.1), a1 - math.radians(1.1),
                            lambda r: 8.0 + (r - 120.0) * 0.02, off + 0.10, 0.24, M['snow_soft'],
                            M['snow_cap'], nr=2, na=3)
            if bi == 1 and k % 4 == 0:
                _dome_patch(base, r0 + 1.6, r1 - 1.6, a0 + math.radians(1.8), a1 - math.radians(1.8),
                            lambda r: 8.0 + (r - 120.0) * 0.02, off + 0.10, 0.18, M['grille'],
                            M['hull_dark'], nr=1, na=2)
    # outer rim equipment pods / modules
    for deg in (5, 22, 40, 58, 78, 98, 118, 138, 158, 178, 198, 218, 236, 308, 326, 344):
        a = math.radians(deg)
        _arc_box(base, a, 129.4, 10.4, 5.0, 11.5, 2.0, M['hull_mid'])
        _arc_box(base, a, 129.4, 11.55, 4.4, 10.0, 0.3, M['snow_cap'] if deg % 3 == 0 else M['hull_light'])
        if deg % 2 == 0:
            _arc_box(base, a, 131.2, 10.8, 1.0, 4.4, 1.8, M['grille'])
            base.sphere(_radial(a, 131.7, 11.8), 0.28, M['lamp_amber'], segments=7, rings=4)
    obj_from_builder(base, 'WEE_Engine_BaseSaucer', engine)
    return gates


def _build_dome_petals(M, C, engine):
    """Three armored petals (centres 30/150/330) and two open-bay caps (90/210)."""
    B = Builder()
    r_edges = [56.0, 63.0, 71.5, 80.5, 89.5, 98.5, 107.5, 116.0, 123.5]
    # ---------------- 3 solid armored petals --------------------------------
    for center in (30.0, 150.0, 330.0):
        ac = math.radians(center)
        half = math.radians(29.2)
        # dark continuous shell under the tile joints
        _dome_patch(B, 55.0, 124.6, ac - half - math.radians(1.5), ac + half + math.radians(1.5),
                    _dome_z, 0.05, 1.6, M['hull_shadow'], M['hull_shadow'], nr=10, na=10)
        # main armor plates
        for bi in range(len(r_edges) - 1):
            r0, r1 = r_edges[bi], r_edges[bi + 1]
            rm = 0.5 * (r0 + r1)
            arm_margin = math.degrees(math.asin(min(0.95, 11.5 / rm)))
            usable = 30.0 - arm_margin - 1.2
            ntiles = 3 if rm > 70 else 2
            tile_w = 2.0 * usable / ntiles
            for k in range(ntiles):
                c_deg = center - usable + tile_w * (k + 0.5)
                gap = 0.32
                a0 = math.radians(c_deg - tile_w * 0.5 + gap)
                a1 = math.radians(c_deg + tile_w * 0.5 - gap)
                rr0 = r0 + 0.28
                rr1 = r1 - 0.28
                mat_key = ['hull', 'hull_mid', 'hull', 'hull_light', 'hull_mid', 'hull_dark',
                           'hull', 'hull_mid'][(bi * 3 + k + int(center)) % 8]
                off = 0.55 + (0.20 if (bi + k) % 4 == 0 else 0.0) + (0.15 if bi >= 6 else 0.0)
                _dome_patch(B, rr0, rr1, a0, a1, _dome_z, off, 0.85, M[mat_key],
                            M['hull_dark'], nr=5, na=4)
                # snow accumulation on outer plates
                if (bi >= 6 and (k * 5 + bi + int(center)) % 4 == 0) or \
                        (bi in (2, 3) and (k + int(center)) % 9 == 0):
                    _dome_patch(B, rr0 + 1.5, rr1 - 1.3, a0 + math.radians(1.2), a1 - math.radians(1.2),
                                _dome_z, off + 0.10, 0.24, M['snow_soft'], M['snow_cap'],
                                nr=4, na=3)
                # dark vent / service hatch inlays
                if (bi + k * 2 + int(center // 30)) % 5 == 0 and rm > 70:
                    a0i = a0 + (a1 - a0) * 0.24
                    a1i = a1 - (a1 - a0) * 0.24
                    _dome_patch(B, rr0 + (rr1 - rr0) * 0.28, rr0 + (rr1 - rr0) * 0.72,
                                a0i, a1i, _dome_z, off + 0.10, 0.18, M['grille'], M['hull_dark'],
                                nr=2, na=3)
                    for q in range(3):
                        rq = rr0 + (rr1 - rr0) * (0.36 + 0.14 * q)
                        _dome_patch(B, rq, rq + 0.42, a0i, a1i, _dome_z, off + 0.22, 0.10,
                                    M['hull_mid'], M['hull_dark'], nr=1, na=3)
                # raised hatches on some plates
                if (bi + k) % 6 == 1 and rm < 100:
                    _dome_patch(B, rr0 + 1.2, rr1 - 1.4, a0 + (a1 - a0) * 0.2,
                                a0 + (a1 - a0) * 0.55, _dome_z, off + 0.14, 0.30,
                                M['hull_light'], M['hull_dark'], nr=2, na=2)
                # tiny amber marker at outer edge
                if bi in (4, 6) and k == ntiles - 1:
                    px, py = rr1 * math.cos(a1 + 0.01), rr1 * math.sin(a1 + 0.01)
                    B.sphere((px, py, _dome_z(rr1) + off + 0.4), 0.30, M['lamp_amber'],
                             segments=7, rings=4)
        # radial raised ribs along the plate seams (fine engineered look)
        for ri in range(len(r_edges) - 2):
            r0, r1 = r_edges[ri], r_edges[ri + 1]
            for k in range(1, 3):
                rm = 0.5 * (r0 + r1)
                arm_margin = math.degrees(math.asin(min(0.95, 11.5 / rm)))
                usable = 30.0 - arm_margin - 1.2
                deg = center - usable + (2.0 * usable / 3.0) * k
                a = math.radians(deg)
                _dome_patch(B, r0 + 0.5, r1 - 0.5, a - math.radians(0.18), a + math.radians(0.18),
                            _dome_z, 1.05 if ri % 2 == 0 else 0.95, 0.30, M['hull_light'],
                            M['hull_dark'], nr=3, na=1)
    # ---------------- 2 open-bay upper caps (centres 90 / 210) --------------
    cap_edges = [56.0, 62.5, 70.0, 78.0, 86.0, 91.5]
    for center in (90.0, 210.0):
        ac = math.radians(center)
        half = math.radians(29.4)
        _dome_patch(B, 55.0, 92.5, ac - half - math.radians(1.3), ac + half + math.radians(1.3),
                    _dome_z, 0.05, 1.8, M['hull_shadow'], M['hull_dark'], nr=7, na=10)
        for bi in range(len(cap_edges) - 1):
            r0, r1 = cap_edges[bi], cap_edges[bi + 1]
            rm = 0.5 * (r0 + r1)
            arm_margin = math.degrees(math.asin(min(0.95, 11.5 / rm)))
            usable = 30.0 - arm_margin - 1.4
            tile_w = 2.0 * usable / 3.0
            for k in range(3):
                c_deg = center - usable + tile_w * (k + 0.5)
                a0 = math.radians(c_deg - tile_w * 0.5 + 0.32)
                a1 = math.radians(c_deg + tile_w * 0.5 - 0.32)
                mat_key = ['hull_mid', 'hull', 'hull', 'hull_mid', 'hull_light'][(bi + k) % 5]
                off = 0.55 + (0.20 if (bi + k) % 3 == 0 else 0.0)
                _dome_patch(B, r0 + 0.28, r1 - 0.28, a0, a1, _dome_z, off, 0.85, M[mat_key],
                            M['hull_dark'], nr=4, na=4)
                if (bi + k) % 4 == 0:
                    _dome_patch(B, r0 + 1.0, r1 - 1.0, a0 + math.radians(1.0), a1 - math.radians(1.0),
                                _dome_z, off + 0.11, 0.25, M['snow_soft'], M['snow_cap'], nr=3, na=3)
                if k == 1 and bi % 2 == 0:
                    _dome_patch(B, r0 + (r1 - r0) * 0.3, r0 + (r1 - r0) * 0.7,
                                a0 + (a1 - a0) * 0.25, a1 - (a1 - a0) * 0.25, _dome_z,
                                off + 0.10, 0.16, M['grille'], M['hull_dark'], nr=1, na=2)
        # thick armor lip at the open edge r=91.5
        _dome_patch(B, 90.6, 93.0, ac - half, ac + half, _dome_z, 0.55, 1.8, M['hull_mid'],
                    M['hull_dark'], nr=2, na=10)
        # arch truss under the lip
        for k in range(7):
            a = ac - half + 2 * half * k / 6.0
            x0, y0, z0 = 91.0 * math.cos(a), 91.0 * math.sin(a), _dome_z(91.0) - 1.2
            x1, y1, z1 = 101.0 * math.cos(a), 101.0 * math.sin(a), 12.5
            B.cylinder_between((x0, y0, z0), (x1, y1, z1), 0.24, M['hull_light'], segments=6)
    obj_from_builder(B, 'WEE_Engine_DomePetals', engine)


def _build_open_bay(M, C, engine, center_deg):
    """Exposed interior machinery bay between saucer arms (ref 12 cutaways)."""
    B = Builder()
    ac = math.radians(center_deg)
    half = math.radians(23.5)
    # inlaid floor plates + warm hazard lane
    _dome_patch(B, 93.0, 119.0, ac - half, ac + half, lambda r: 8.0, 0.10, 0.14,
                M['floor_dark'], M['hull_shadow'], nr=2, na=8, smooth=False)
    for off in (-16.0, 16.0):
        a0 = math.radians(center_deg + off - 1.2)
        a1 = math.radians(center_deg + off + 1.2)
        _dome_patch(B, 95.0, 116.0, a0, a1, lambda r: 8.0, 0.22, 0.05, M['paint_yellow'],
                    M['hull_dark'], nr=1, na=4, smooth=False)
    # structural frame: columns + transverse beams + arched braces
    col_r = [98.0, 110.0, 121.0]
    col_offs = [-17.5, -6.0, 6.0, 17.5]
    for ri, r in enumerate(col_r):
        top_z = 25.5 - ri * 5.0
        for off in col_offs:
            a = ac + math.radians(off)
            x, y = r * math.cos(a), r * math.sin(a)
            B.cylinder((x, y, 8.0 + (top_z - 8.0) * 0.5), 1.05, top_z - 8.0, M['hull_dark'],
                       segments=12)
            B.cylinder((x, y, 8.6), 1.45, 1.2, M['hull_mid'], segments=12)
            B.cylinder((x, y, top_z - 0.5), 1.35, 0.9, M['hull_light'], segments=12)
            if (ri + int(off)) % 3 == 0:
                B.sphere((x, y, top_z - 2.0), 0.32, M['lamp_amber'], segments=7, rings=4)
        # connecting arc beams between adjacent columns
        for oi in range(len(col_offs) - 1):
            a0 = ac + math.radians(col_offs[oi])
            a1 = ac + math.radians(col_offs[oi + 1])
            p0 = (r * math.cos(a0), r * math.sin(a0), top_z - 1.6)
            p1 = (r * math.cos(a1), r * math.sin(a1), top_z - 1.6)
            B.cylinder_between(p0, p1, 0.34, M['hull_light'], segments=6)
            # X diagonal to lower chord
            q0 = (p0[0], p0[1], top_z - 5.4)
            q1 = (p1[0], p1[1], top_z - 5.4)
            B.cylinder_between(q0, q1, 0.24, M['hull_dark'], segments=6)
            B.cylinder_between(p0, q1, 0.20, M['hull_mid'], segments=6)
            B.cylinder_between(q0, p1, 0.20, M['hull_mid'], segments=6)
    # radial beams from the dome arch down to inner columns
    for off in (-17.5, -6.0, 6.0, 17.5):
        a = ac + math.radians(off)
        B.cylinder_between((91.0 * math.cos(a), 91.0 * math.sin(a), 27.5),
                           (109.0 * math.cos(a), 109.0 * math.sin(a), 21.6),
                           0.28, M['hull_mid'], segments=6)
    # catwalk ring segments (two levels)
    for (r, z, halfdeg) in ((103.0, 17.0, 20.0), (95.0, 25.0, 18.0)):
        segs = 8
        for s in range(segs):
            aa0 = ac - math.radians(halfdeg) + 2 * math.radians(halfdeg) * s / segs
            aa1 = ac - math.radians(halfdeg) + 2 * math.radians(halfdeg) * (s + 1) / segs
            _dome_patch(B, r, r + 3.0, aa0, aa1, lambda rr: z, 0.0, 0.35, M['hull_dark'],
                        M['hull_dark'], nr=1, na=2, smooth=False)
            # railing posts + top rail (outside edge)
            mid = 0.5 * (aa0 + aa1)
            x, y = (r + 2.95) * math.cos(mid), (r + 2.95) * math.sin(mid)
            B.box((x, y, z + 0.85), (0.12, 0.12, 1.5), M['paint_yellow'])
            p0 = ((r + 2.95) * math.cos(aa0), (r + 2.95) * math.sin(aa0), z + 1.55)
            p1 = ((r + 2.95) * math.cos(aa1), (r + 2.95) * math.sin(aa1), z + 1.55)
            B.cylinder_between(p0, p1, 0.075, M['paint_yellow'], segments=5)
    # big coolant tanks / machine blocks
    for (r, off, rad, h, matk) in ((111.0, -10.5, 2.6, 7.0, 'paint_blue'),
                                   (111.0, 10.5, 2.6, 7.0, 'paint_blue'),
                                   (117.0, 0.0, 2.0, 5.2, 'hull_mid'),
                                   (98.0, 12.0, 2.2, 4.5, 'warm_rust')):
        a = ac + math.radians(off)
        x, y = r * math.cos(a), r * math.sin(a)
        B.cylinder((x, y, 8.0 + h * 0.5), rad, h, M[matk], segments=18)
        B.cylinder((x, y, 8.0 + h + 0.25), rad * 0.86, 0.5, M['hull_light'], segments=18)
        for zz in (8.0 + h * 0.3, 8.0 + h * 0.72):
            B.cylinder((x, y, zz), rad + 0.16, 0.35, M['hull_dark'], segments=18)
    # pipe runs between arm-side manifolds and machines
    pipe_pts = [
        ((105.0, -19.0, 13.0), (105.0, 19.0, 13.0)),
        ((116.0, -19.0, 11.0), (116.0, 19.0, 11.0)),
        ((99.0, -18.0, 20.5), (112.0, -10.5, 20.5)),
        ((99.0, 18.0, 20.5), (112.0, 10.5, 20.5)),
        ((119.0, -8.0, 9.2), (119.0, 8.0, 9.2)),
    ]
    mats = [M['hull'], M['warm_rust'], M['paint_blue'], M['hull_mid'], M['hull_light']]
    for i, (p0, p1) in enumerate(pipe_pts):
        a0 = ac + math.radians(p0[1])
        a1 = ac + math.radians(p1[1])
        q0 = (p0[0] * math.cos(a0), p0[0] * math.sin(a0), p0[2])
        q1 = (p1[0] * math.cos(a1), p1[0] * math.sin(a1), p1[2])
        B.cylinder_between(q0, q1, 0.55 if i < 2 else 0.38, mats[i % len(mats)], segments=10)
        for tt in (0.0, 1.0):
            qq = (q0[0] + (q1[0] - q0[0]) * tt, q0[1] + (q1[1] - q0[1]) * tt,
                  q0[2] + (q1[2] - q0[2]) * tt)
            B.sphere(qq, 0.72, M['hull_dark'], segments=10, rings=6)
    # machinery crates / tooling / lights on the floor
    for (r, off, sx, sy, sz, matk) in ((106.0, -2.0, 4.0, 2.4, 2.2, 'hull_dark'),
                                       (114.0, 5.0, 3.0, 2.0, 1.8, 'hull_mid'),
                                       (98.0, -5.0, 2.8, 2.0, 1.6, 'hull'),
                                       (100.0, 10.0, 2.0, 2.0, 1.4, 'hull_dark')):
        a = ac + math.radians(off)
        x, y = r * math.cos(a), r * math.sin(a)
        B.box((x, y, 8.1 + sz * 0.5), (sx, sy, sz), M[matk], rot_z=a)
        B.box((x, y, 8.1 + sz + 0.12), (sx * 0.85, sy * 0.85, 0.18), M['hull_light'], rot_z=a)
        if (r + off) % 3 < 1:
            B.box((x, y, 8.1 + sz * 0.6), (0.2, sy * 0.5, 0.35), M['lamp_cyan'] if int(r) % 2 else M['lamp_amber'],
                  rot_z=a)
    # work lights on columns
    for off in (-17.5, 17.5):
        a = ac + math.radians(off)
        B.sphere((100.0 * math.cos(a), 100.0 * math.sin(a), 23.5), 0.42, M['lamp_white'],
                 segments=8, rings=5)
    obj_from_builder(B, f'WEE_Engine_OpenBay_{int(center_deg)}', engine)


def _arm_inner_detail(B, M, deg, stations, side):
    """Industrial wall detail on the bay-facing flank of an arm (E-bay walls)."""
    a = math.radians(deg)

    def interp(r):
        for i in range(len(stations) - 1):
            r0, z0, w0, b0 = stations[i]
            r1, z1, w1, b1 = stations[i + 1]
            if r0 <= r <= r1:
                t = (r - r0) / (r1 - r0)
                return z0 + (z1 - z0) * t, w0 + (w1 - w0) * t, b0 + (b1 - b0) * t
        return stations[-1][1], stations[-1][2], stations[-1][3]

    ribs = [58.0, 66.0, 74.5, 83.0, 92.0, 101.0, 110.0, 119.0, 128.0]
    for r in ribs:
        zt, wt, wb = interp(r)
        lat = side * (wb + 0.28)
        zb = 8.0
        h = max(1.0, zt - 1.4 - zb)
        B.box(_radial(a, r, zb + h * 0.5, lat), (1.0, 0.55, h),
              M['hull_dark'] if int(r) % 2 else M['hull_mid'], rot_z=a)
    # horizontal girders and pipes along the bay wall
    for frac, rad, matk in ((0.86, 0.28, M['hull_light']), (0.72, 0.32, M['hull_mid']),
                            (0.58, 0.26, M['warm_rust']), (0.44, 0.22, M['hull_dark'])):
        pts = []
        for r in ribs:
            zt, wt, wb = interp(r)
            pts.append(_radial(a, r, 8.0 + (zt - 9.5) * frac, side * (wb + 0.62 + frac * 0.2)))
        for p, q in zip(pts[:-1], pts[1:]):
            B.cylinder_between(p, q, rad, matk, segments=7)
    # wall panels, vents, lights
    for (r, zfrac, sz, sw, h, matk) in ((70.0, 0.55, 5.5, 0.22, 4.6, 'hull'),
                                         (86.0, 0.50, 7.0, 0.22, 4.0, 'hull_mid'),
                                         (104.0, 0.56, 6.0, 0.22, 3.2, 'hull'),
                                         (117.0, 0.5, 4.2, 0.22, 2.4, 'grille')):
        zt, wt, wb = interp(r)
        B.box(_radial(a, r, 8.0 + (zt - 9.5) * zfrac, side * (wb + 0.55)),
              (sz, sw, h), M[matk], rot_z=a)
    for (r, zfrac, matk) in ((64.0, 0.38, 'lamp_white'), (80.0, 0.34, 'lamp_amber'),
                             (99.0, 0.32, 'lamp_white'), (115.0, 0.30, 'lamp_amber')):
        zt, wt, wb = interp(r)
        p = _radial(a, r, 8.0 + (zt - 9.5) * zfrac, side * (wb + 0.95))
        B.box(p, (0.9, 0.35, 0.5), M[matk], rot_z=a)
        B.box((p[0], p[1], p[2] + 0.38), (1.2, 0.5, 0.22), M['hull_dark'], rot_z=a)


def _build_arms(M, C, engine):
    B = Builder()
    # Six main radial arms at 60-degree spacing; the 240/300 pair frames the
    # open south maintenance/E-bay (reference-12 style radial buttresses).
    stations = [
        (52.0, 62.0, 5.0, 7.5),
        (64.0, 58.0, 6.8, 10.0),
        (80.0, 49.5, 8.8, 12.5),
        (98.0, 39.0, 10.0, 14.5),
        (116.0, 28.5, 10.6, 15.0),
        (129.0, 18.5, 9.8, 13.5),
        (139.0, 11.0, 8.8, 11.0),
    ]
    arm_angles = (0, 60, 120, 180, 240, 300)
    for deg in arm_angles:
        _loft_arm(B, M, deg, stations, M['hull_dark'], M['hull_mid'])
        a = math.radians(deg)
        # bay-facing flanks get dense industrial wall detail (south E-bay walls especially)
        if deg == 240:
            _arm_inner_detail(B, M, deg, stations, +1.0)
        elif deg == 300:
            _arm_inner_detail(B, M, deg, stations, -1.0)
        elif deg in (60, 180):
            _arm_inner_detail(B, M, deg, stations, +1.0 if deg == 60 else +1.0)
        # top armored spine plates + dark seam ribs following the slope
        for i in range(len(stations) - 1):
            r0, z0, w0, _ = stations[i]
            r1, z1, w1, _ = stations[i + 1]
            rm, zm = 0.5 * (r0 + r1), 0.5 * (z0 + z1) + 0.15
            ln = math.hypot(r1 - r0, z1 - z0)
            alpha = math.atan2(-(z1 - z0), r1 - r0)
            for lat, wid, matk, off in ((0.0, (w0 + w1) * 0.60, 'hull_mid', 0.42),
                                        (-(w0 + w1) * 0.48, 1.6, 'hull', 0.40),
                                        ((w0 + w1) * 0.48, 1.6, 'hull', 0.40)):
                pos = _radial(a, rm + math.sin(alpha) * off, zm + math.cos(alpha) * off, lat)
                B.box(pos, (ln * 0.88, wid, 0.34), M['hull_light'] if matk == 'hull_light' and False else M['hull_mid' if matk == 'hull_light' else matk], rot=(0.0, alpha, a))
            if i in (1, 3):
                # dark service hatch inlay
                for k in (-1, 1):
                    pos = _radial(a, rm, zm + 0.30, k * (w0 + w1) * 0.22)
                    B.box(pos, (ln * 0.36, 2.2, 0.22), M['grille'], rot=(0.0, alpha, a))
            if i in (2, 4):
                # warning yellow chevron strips near the edge
                for k in (-1, 1):
                    pos = _radial(a, rm, zm + 0.32, k * (w0 + w1) * 0.34)
                    B.box(pos, (ln * 0.42, 0.55, 0.14), M['paint_yellow'], rot=(0.0, alpha, a))
        # outer anchor / hammerhead pod at the snow line
        B.box(_radial(a, 143.3, 5.2), (13.5, 23.0, 7.2), M['hull_dark'], rot_z=a)
        _loft_anchor(B, M, a)
        B.box(_radial(a, 143.3, 9.2), (11.0, 19.0, 0.75), M['hull_mid'], rot_z=a)
        B.box(_radial(a, 143.3, 9.75), (8.5, 13.0, 0.35), M['snow_soft'], rot_z=a)
        B.box(_radial(a, 149.6, 4.6), (0.35, 12.0, 0.75), M['paint_yellow'], rot_z=a)
        B.sphere(_radial(a, 148.0, 9.8), 0.42, M['lamp_amber'], segments=8, rings=5)
        # side pipe bundle along one flank
        for j, (off_z, lat, rad, matk) in enumerate(((0.9, 11.2, 0.42, M['hull_mid']),
                                                     (0.2, 11.8, 0.32, M['warm_rust']),
                                                     (-0.5, 12.2, 0.24, M['hull_light']))):
            pts = []
            for (r, zt, wt, wb) in stations[1:6]:
                tt = r / 130.0
                pts.append(_radial(a, r, zt * (1 - 0.35 * tt) + off_z, wt + 1.6 + j * 0.15))
            for p, q in zip(pts[:-1], pts[1:]):
                B.cylinder_between(p, q, rad, matk, segments=7)
        # small marker lamps along the arm
        for r, zt, wt, _ in stations[1:6:2]:
            B.sphere(_radial(a, r, zt + 0.5, -wt * 0.95), 0.28, M['lamp_amber'], segments=7, rings=4)
        # vertical buttress blade fin continuing up the crown wall
        pts_fin = [(74.0, 52.0), (72.0, 64.0), (70.5, 76.0), (68.0, 81.2),
                   (64.5, 80.4), (65.0, 70.0), (67.0, 58.0)]
        _blade_fin(B, M, deg, pts_fin, 1.25, M['hull_mid'])
        pts_fin2 = [(71.0, 58.0), (69.0, 70.0), (67.5, 79.5), (65.8, 79.0), (67.0, 68.0), (69.0, 58.0)]
        _blade_fin(B, M, deg, pts_fin2, 1.55, M['hull_dark'])
    obj_from_builder(B, 'WEE_Engine_RadialArms', engine)


def _loft_anchor(B, M, a):
    """Chamfered outer anchor block for the radial arms (smooth hull mass)."""
    ca, sa = math.cos(a), math.sin(a)
    # simpler: stack of shrinking chamfer slabs in the radial plane
    for (dx, dy, dz, zc, matk) in ((13.0, 21.0, 3.6, 2.2, 'hull_dark'),
                                   (12.2, 19.6, 1.8, 5.4, 'hull_mid'),
                                   (10.2, 16.8, 1.4, 7.0, 'hull')):
        B.box(_radial(a, 143.0, zc), (dx, dy, dz), M[matk], rot_z=a)


# ====================================================================== crown / top drum
def _crown_arm(B, M, a, z0=91.0, rs=58.0, re=70.0, rp=82.0):
    """Detailed articulated maintenance arm / stabilizer pod around the crown."""
    # shoulder bracket on the cup wall
    B.box(_radial(a, rs + 1.2, z0), (7.5, 7.0, 7.8), M['hull_mid'], rot_z=a)
    B.box(_radial(a, rs + 3.6, z0 + 1.2), (4.4, 5.2, 4.0), M['hull_dark'], rot_z=a)
    B.box(_radial(a, rs + 5.2, z0 + 3.0), (1.0, 4.6, 0.7), M['hull_light'], rot_z=a)
    # elbow joint
    B.cylinder(_radial(a, re, z0 + 2.0), 1.75, 4.4, M['hull_light'], segments=16)
    B.cylinder(_radial(a, re, z0 + 4.3), 0.85, 0.5, M['hull_dark'], segments=10)
    # first boom
    B.box(_radial(a, (rs + re) * 0.5 + 1.0, z0 + 2.7), (re - rs + 1.5, 3.5, 2.8), M['hull'], rot_z=a)
    B.box(_radial(a, (rs + re) * 0.5 + 1.0, z0 + 4.1), (re - rs - 1.0, 2.3, 0.38), M['hull_light'], rot_z=a)
    B.box(_radial(a, (rs + re) * 0.5 + 1.0, z0 + 1.25), (re - rs - 2.0, 1.4, 0.32), M['grille'], rot_z=a)
    # hydraulic struts
    for lat in (-2.5, 2.5):
        p0 = _radial(a, rs + 3.0, z0 - 2.2, lat)
        p1 = _radial(a, re - 2.0, z0 + 2.1, lat)
        B.cylinder_between(p0, p1, 0.30, M['hull_mid'], segments=8)
        d = (Vector(p1) - Vector(p0)).normalized()
        B.cylinder_between(p1, Vector(p1) + d * 2.4, 0.46, M['hull_dark'], segments=8)
    # second boom to pod
    B.box(_radial(a, (re + rp) * 0.5, z0 + 2.9), (rp - re + 1.2, 3.0, 2.6), M['hull_dark'], rot_z=a)
    B.box(_radial(a, (re + rp) * 0.5, z0 + 4.15), (rp - re - 0.8, 1.9, 0.34), M['hull_mid'], rot_z=a)
    # pod body with chamfer-like layered slabs
    B.box(_radial(a, rp, z0 + 2.0), (9.8, 8.6, 6.4), M['hull_mid'], rot_z=a)
    B.box(_radial(a, rp, z0 + 5.47), (8.4, 7.4, 0.8), M['hull_light'], rot_z=a)
    B.box(_radial(a, rp, z0 + 5.98), (6.0, 5.2, 0.36), M['hull'], rot_z=a)
    B.box(_radial(a, rp, z0 - 1.35), (8.4, 7.2, 0.6), M['hull_dark'], rot_z=a)
    # outboard louver grille face
    for lz in (-1.0, 0.0, 1.0):
        B.box(_radial(a, rp + 5.02, z0 + 2.0 + lz), (0.30, 6.8, 1.25), M['grille'], rot_z=a)
        B.box(_radial(a, rp + 5.2, z0 + 2.0 + lz + 0.6), (0.20, 7.2, 0.28), M['hull_light'], rot_z=a)
    for lat in (-2.3, 2.3):
        B.box(_radial(a, rp + 4.45, z0 + 2.0), (0.25, 0.42, 4.4), M['hull_dark'], rot_z=a)
        B.box(_radial(a, rp - 0.3, z0 + 2.1, lat), (5.0, 0.30, 3.4), M['hull'], rot_z=a)
    B.box(_radial(a, rp - 4.6, z0 + 2.0), (0.55, 7.4, 5.6), M['hull_dark'], rot_z=a)
    # top hatch, antenna, amber marker, hanging cables
    B.box(_radial(a, rp - 1.2, z0 + 6.0), (3.2, 3.4, 0.45), M['hull_mid'], rot_z=a)
    B.cylinder(_radial(a, rp - 2.0, z0 + 7.4), 0.11, 2.8, M['hull_light'], segments=6)
    B.sphere(_radial(a, rp + 2.2, z0 + 5.95, 1.9), 0.26, M['lamp_amber'], segments=7, rings=4)
    for lat in (-2.0, 2.0):
        p0 = _radial(a, rp - 3.2, z0 - 1.2, lat)
        p1 = _radial(a, re + 2.5, z0 - 2.2, lat * 0.85)
        B.cylinder_between(p0, p1, 0.11, M['grille'], segments=5)


def _build_crown(M, C, engine, vfx):
    """Ring crown / canopy silhouette matched to reference 02 (side) + 13 (detail):
    narrow neck -> huge overhanging canopy disc -> narrower upper drum -> beam.
    """
    B = Builder()
    # ---------------- foot ring + louver modules on the saucer top -----------
    _revolve(B, [(43.5, 52.0), (47.0, 51.0), (51.5, 52.0), (53.6, 54.2), (54.2, 57.8),
                 (53.4, 60.8), (50.5, 62.0), (46.0, 62.2), (43.5, 60.8)], 112, M['hull_dark'])
    for k in range(24):
        a = math.radians(k * 15.0 + 7.5)
        _louver(B, M, a, 55.6, 56.8, 2.8, 12.6, 7.6, frame_mat=M['hull_mid'],
                recess_mat=M['grille'])
        _arc_box(B, a, 55.6, 52.8, 3.2, 13.4, 0.6, M['hull_dark'])
        if k % 3 == 0:
            B.sphere(_radial(a, 57.3, 61.4), 0.23, M['lamp_amber'], segments=7, rings=4)
    # low shoulder ring
    _revolve(B, [(44.0, 60.8), (49.0, 60.4), (54.2, 61.2), (57.0, 63.0), (58.0, 65.6),
                 (57.2, 68.0), (53.0, 69.0), (48.0, 68.8), (44.0, 67.6)], 112, M['hull'])
    # narrow recessed neck
    B.cylinder((0.0, 0.0, 74.8), 46.2, 13.0, M['hull_dark'], segments=112)
    for k in range(48):
        a = math.radians(k * 7.5 + 3.75)
        _arc_box(B, a, 46.6, 74.8, 0.7, 1.25, 11.4, M['hull_mid'] if k % 4 else M['hull'])
    for k in range(12):
        a = math.radians(k * 30.0 + 7.5)
        _arc_box(B, a, 46.85, 74.8, 0.35, 7.2, 2.2, M['grille'])
        if k % 3 == 0:
            _arc_box(B, a, 47.7, 72.2, 1.0, 5.0, 2.4, M['hull_mid'])
    # upper shoulder ring under the canopy
    _revolve(B, [(43.5, 79.5), (48.0, 79.2), (53.0, 80.0), (55.6, 81.8), (56.0, 83.6),
                 (54.4, 84.8), (49.0, 84.0), (43.5, 83.0)], 112, M['hull_light'])

    # ---------------- WIDE overhanging canopy / saucer cap (ref 02 silhouette) -----
    # solid core of the canopy: flares from the neck out to R92, with a gentle slope
    canopy_profile = [
        (44.5, 80.0), (54.0, 80.3), (68.0, 82.1), (82.0, 84.5), (90.0, 86.6),
        (92.2, 88.4), (92.4, 90.4), (91.2, 92.0), (86.0, 92.2), (78.0, 92.9),
        (64.0, 94.7), (54.0, 96.2), (45.0, 96.3),
    ]
    _revolve(B, canopy_profile, 120, M['hull_mid'])

    def canopy_z(r):
        return 96.4 - (r - 54.0) * 0.095

    # layered rim / lip ring (bright machined edge)
    _revolve(B, [(87.2, 91.0), (89.4, 91.6), (91.8, 90.9), (92.8, 89.5), (92.8, 88.0),
                 (91.4, 86.4), (88.8, 85.6), (86.0, 86.6), (86.0, 89.8)], 120, M['hull_light'])
    # armor tiles on canopy top surface (curved, with seams)
    bands = [(53.0, 63.0, 24), (63.0, 74.0, 30), (74.0, 84.0, 36), (84.0, 90.5, 36)]
    for bi, (r0, r1, count) in enumerate(bands):
        step = 2.0 * math.pi / count
        for k in range(count):
            a0 = k * step + math.radians(0.28)
            a1 = (k + 1) * step - math.radians(0.28)
            mat = [M['hull'], M['hull_mid'], M['hull_light'], M['hull_mid'], M['hull']][(k + bi * 2) % 5]
            off = 0.32 + (0.18 if (k + bi) % 4 == 0 else 0.0)
            _dome_patch(B, r0 + 0.35, r1 - 0.35, a0, a1, canopy_z, off, 0.42, mat,
                        M['hull_dark'], nr=3, na=3)
            if bi == 3 and k % 4 == 0:
                _dome_patch(B, r0 + 1.0, r1 - 1.1, a0 + math.radians(0.9), a1 - math.radians(0.9),
                            canopy_z, off + 0.10, 0.22, M['snow_soft'], M['snow_cap'],
                            nr=2, na=3)
            if bi == 2 and k % 7 == 3:
                _dome_patch(B, r0 + 2.0, r1 - 2.0, a0 + math.radians(1.6), a1 - math.radians(1.6),
                            canopy_z, off + 0.10, 0.18, M['grille'], M['hull_dark'],
                            nr=2, na=2)
            if bi == 1 and k % 5 == 1:
                _dome_patch(B, r0 + 1.5, r1 - 1.5, a0 + math.radians(1.4), a1 - math.radians(1.4),
                            canopy_z, off + 0.10, 0.20, M['hull_light'], M['hull_dark'],
                            nr=2, na=2)

    # canopy underside ribs, ring beams and hanging marker lamps (visible from ground / ref 02)
    for k in range(24):
        a = math.radians(k * 15.0 + 7.5)
        B.cylinder_between(_radial(a, 47.0, 80.0), _radial(a, 87.0, 85.9), 0.28, M['hull_mid'],
                           segments=6)
        B.cylinder_between(_radial(a, 57.0, 82.1), _radial(a, 74.0, 83.9), 0.20, M['hull_dark'],
                           segments=6)
        if k % 2 == 0:
            _arc_box(B, a, 88.8, 85.0, 1.4, 4.2, 0.9, M['hull_dark'])
            B.sphere(_radial(a, 88.8, 84.1), 0.26, M['lamp_cyan'] if k % 4 == 0 else M['lamp_amber'],
                     segments=7, rings=4)
        if k % 3 == 0:
            _arc_box(B, a, 80.0, 84.4, 3.2, 5.2, 1.4, M['hull_dark'])
            _arc_box(B, a, 80.2, 83.6, 0.4, 4.4, 0.5, M['grille'])
    for rr, zz in ((62.0, 81.4), (76.0, 83.8)):
        segs = 36
        for k in range(segs):
            a0 = 2 * math.pi * k / segs
            a1 = 2 * math.pi * (k + 1) / segs
            B.cylinder_between(_radial(a0, rr, zz), _radial(a1, rr, zz), 0.17, M['hull_dark'],
                               segments=5)
    # 8 curved hanging support gussets from neck/shoulder to canopy underside
    for deg in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        a = math.radians(deg)
        B.box(_radial(a, 57.0, 80.8), (14.0, 2.4, 1.4), M['hull'], rot_z=a)
        B.cylinder_between(_radial(a, 50.5, 72.5), _radial(a, 64.0, 80.0), 0.30, M['hull_light'],
                           segments=6)

    # ---------------- narrower upper drum above the canopy (ref 13 cup) ------------
    z_bot, z_top = 96.0, 143.5
    r_bot, r_top = 43.2, 47.4

    def cup_r(z):
        return r_bot + (r_top - r_bot) * (z - z_bot) / (z_top - z_bot)

    B.cylinder((0.0, 0.0, 0.5 * (z_bot + z_top)), r_bot, z_top - z_bot, M['hull_shadow'],
               segments=112, top_radius=r_top)
    edges = [96.0, 104.5, 114.5, 124.5, 134.0, 143.5]
    bay_count = 36
    step = 360.0 / bay_count
    for k in range(bay_count):
        mid = k * step + 7.5
        half = math.radians(step * 0.5 - 0.44)
        a0 = math.radians(mid) - half
        a1 = math.radians(mid) + half
        for bi in range(len(edges) - 1):
            z0, z1 = edges[bi] + 0.35, edges[bi + 1] - 0.35
            r0, r1 = cup_r(z0), cup_r(z1)
            mode = (k * 3 + bi * 2) % 7
            if mode in (2, 4):
                _cone_patch(B, z0, z1, r0, r1, a0, a1, 0.18, 0.28, M['hull_shadow'],
                            M['hull_dark'], nz=2, na=3)
                for sgn in (1, -1):
                    aa0 = a0 if sgn > 0 else a1
                    aa1 = a1 if sgn > 0 else a0
                    B.cylinder_between(_radial(aa0, r0 + 0.95, z0), _radial(aa1, r1 + 0.95, z1),
                                       0.14, M['hull_light'], segments=5)
                zm = 0.5 * (z0 + z1)
                B.cylinder_between(_radial(a0, cup_r(zm) + 0.95, zm),
                                   _radial(a1, cup_r(zm) + 0.95, zm), 0.12, M['hull_mid'],
                                   segments=5)
            else:
                mat_key = ['hull', 'hull_mid', 'hull', 'hull_light', 'hull_mid'][(k + bi * 2) % 5]
                off = 0.52 + (0.18 if (k * 2 + bi) % 5 == 0 else 0.0)
                _cone_patch(B, z0, z1, r0, r1, a0, a1, off, 0.68, M[mat_key],
                            M['hull_dark'], nz=2, na=3)
                if (k * 3 + bi) % 5 == 1:
                    zm0, zm1 = z0 + (z1 - z0) * 0.26, z0 + (z1 - z0) * 0.72
                    _cone_patch(B, zm0, zm1, cup_r(zm0), cup_r(zm1),
                                a0 + (a1 - a0) * 0.25, a1 - (a1 - a0) * 0.25,
                                off + 0.10, 0.16, M['grille'], M['hull_dark'], nz=1, na=2)
                if (k + bi * 2) % 6 == 0:
                    zm = 0.5 * (z0 + z1)
                    B.sphere(_radial(math.radians(mid), cup_r(zm) + off + 0.12, zm), 0.24,
                             M['lamp_amber'], segments=7, rings=4)
    # horizontal machined ring bands on the upper drum
    for z in (105.0, 115.0, 125.0, 134.5):
        r = cup_r(z) + 0.65
        _revolve(B, [(r, z - 0.52), (r + 0.60, z - 0.42), (r + 0.88, z - 0.10),
                     (r + 0.88, z + 0.10), (r + 0.60, z + 0.42), (r, z + 0.52)],
                 112, M['hull_light'] if z in (105.0, 125.0) else M['hull_mid'])
    # vertical pipes on the drum
    for deg in (25, 85, 145, 205, 265, 325):
        a = math.radians(deg)
        pts = [_radial(a, cup_r(z) + 1.05, z) for z in (98.0, 120.0, 142.0)]
        for p, q in zip(pts[:-1], pts[1:]):
            B.cylinder_between(p, q, 0.30, M['hull_mid'] if deg % 2 else M['warm_rust'], segments=8)
        for z in (102.0, 124.0, 140.0):
            B.box(_radial(a, cup_r(z) + 1.1, z), (1.6, 1.7, 0.65), M['hull_dark'], rot_z=a)
    # top deck ring + crenellated armour ring
    B.flat_ring((0.0, 0.0), 36.5, 47.6, 143.5, M['hull_dark'], segments=112)
    B.flat_ring((0.0, 0.0), 38.0, 45.8, 143.62, M['floor_dark'], segments=112)
    for k in range(36):
        ang = k * 10.0 + 5.0
        a = math.radians(ang)
        h = 9.4 if k % 2 == 0 else 7.8
        mat = [M['hull_mid'], M['hull'], M['hull_dark']][k % 3]
        _arc_box(B, a, 47.9, 143.5 + h * 0.5, 2.5, 10.0, h, mat)
        _arc_box(B, a, 47.9, 143.5 + h + 0.20, 2.1, 9.0, 0.42, M['hull_light'])
        if k % 3 == 1:
            _arc_box(B, a, 47.7, 143.5 + h + 0.45, 1.8, 8.2, 0.22, M['snow_soft'])
        _arc_box(B, a, 49.15, 143.5 + h * 0.58, 0.15, 6.2, h * 0.42, M['grille'])
        for zz in (143.5 + h * 0.18, 143.5 + h * 0.86):
            _arc_box(B, a, 49.2, zz, 0.15, 7.2, 0.32, M['hull_light'])
        if k % 4 == 0:
            B.sphere(_radial(a, 49.3, 143.5 + h * 0.95), 0.24, M['lamp_amber'], segments=7, rings=4)
    for k in range(12):
        a = math.radians(k * 30.0 + 11.0)
        _arc_box(B, a, 41.5, 144.0, 4.2, 4.2, 0.5, M['hull_mid'] if k % 2 else M['hull'])
        _arc_box(B, a, 45.2, 143.9, 1.2, 5.4, 0.42, M['grille'])
    for deg in (30, 150, 270):
        a = math.radians(deg)
        B.cylinder(_radial(a, 43.0, 147.5), 0.30, 14.0, M['hull_light'], segments=8)
        B.sphere(_radial(a, 43.0, 154.8), 0.45, M['beacon_red'], segments=8, rings=5)

    # ---------------- circular emitter grid cap on top of the upper drum -----------
    _revolve(B, [(35.5, 143.0), (37.6, 143.2), (39.2, 144.3), (39.5, 145.6), (38.5, 146.4),
                 (36.2, 146.3), (35.5, 145.0)], 112, M['hull_light'])
    B.cylinder((0.0, 0.0, 143.55), 36.0, 0.45, M['hull_dark'], segments=96)
    B.cylinder((0.0, 0.0, 144.0), 35.6, 0.26, M['emitter_cap'], segments=96)
    for rr in (6.0, 12.0, 18.0, 24.0, 29.5, 34.0):
        B.flat_ring((0.0, 0.0), rr, rr + 0.55, 144.18, M['hull_dark'], segments=72)
    for k in range(48):
        a = math.radians(k * 7.5)
        B.box(_radial(a, 18.0, 144.22), (34.6, 0.30, 0.20), M['hull_dark'], rot_z=a)
    B.cylinder((0.0, 0.0, 144.55), 3.9, 1.0, M['hull_dark'], segments=28)
    B.cylinder((0.0, 0.0, 145.1), 1.9, 0.3, M['hull_light'], segments=20)
    B.flat_ring((0.0, 0.0), 35.6, 36.8, 144.45, M['hull_light'], segments=96)
    for k in range(24):
        a = math.radians(k * 15.0 + 7.5)
        B.sphere(_radial(a, 37.4, 146.4), 0.18, M['lamp_cyan'] if k % 3 else M['lamp_amber'],
                 segments=6, rings=4)

    # south exterior sign panel on the upper drum wall (clear of canopy)
    crown_sign_y = -53.0
    B.box((0.0, -48.2, 121.0), (2.4, 8.0, 10.0), M['hull_dark'])
    B.box((0.0, crown_sign_y, 121.0), (24.5, 0.8, 12.0), M['hull_dark'])
    B.box((0.0, crown_sign_y - 0.45, 121.0), (23.6, 0.12, 11.0), M['hull_dark'])
    obj_from_builder(B, 'WEE_Engine_Crown', engine)
    add_text('WEE_Engine_Sign_ENGINE07', 'ENGINE 07', (0.0, crown_sign_y - 0.70, 123.2),
             normal=(0, -1, 0), size=5.2, material=M['sign_white'], collection=engine,
             font='cn_bold', extrude=0.04)
    add_text('WEE_Engine_Sign_CN', '行星发动机 07 · UEG 联合政府', (0.0, crown_sign_y - 0.70, 117.8),
             normal=(0, -1, 0), size=1.75, material=M['sign_amber'], collection=engine,
             font='cn', extrude=0.03)

    # ---------------- crown arms / pods hanging under the canopy rim ----------------
    A = Builder()
    for deg in (30, 90, 150, 210, 270, 330):
        _crown_arm(A, M, math.radians(deg), z0=76.8, rs=55.0, re=71.0, rp=92.5)
    obj_from_builder(A, 'WEE_Engine_CrownArms', engine)

    # ---------------- plasma beam from emitter face ---------------------------------
    beam_start = 145.0
    top_z = 2450.0
    depth = top_z - beam_start
    outer_b = Builder()
    outer_b.cylinder((0, 0, 0), 32.0, depth, M['beam_outer'], segments=40, top_radius=58.0)
    obj_from_builder(outer_b, 'WEE_FX_BeamOuter', vfx, location=(0.0, 0.0, beam_start + depth * 0.5))
    core_b = Builder()
    core_b.cylinder((0, 0, 0), 15.0, depth, M['beam_core'], segments=28, top_radius=25.0)
    obj_from_builder(core_b, 'WEE_FX_BeamCore', vfx, location=(0.0, 0.0, beam_start + depth * 0.5))


# ====================================================================== main builder
def build_engine(M, C):
    engine = C['WEE_10_Engine']
    vfx = C['WEE_70_VFX']
    _build_saucer(M, C, engine)
    _build_dome_petals(M, C, engine)
    for center in (90.0, 210.0):
        _build_open_bay(M, C, engine, center)
    _build_arms(M, C, engine)
    _build_crown(M, C, engine, vfx)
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
