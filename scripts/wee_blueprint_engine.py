"""WEE-07 blueprint rebuild (v3): orthographic three-view silhouette model.

Primary reference: references/classified/05_blueprint/planetary_engine_blueprint.png
  - stated diameter ~5000 m, height ~1200 m  -> H/D = 0.24
  - top view: circular saucer with 12 radial arms and central reactor hub
  - front/side elevations: wide low saucer skirt + low crown + tapered spires

The hull is rebuilt from pixel-measured width-vs-height curves of the blueprint
front (X extents) and side (Y extents) elevations, so each height z has an
elliptical section with radii rx(z), ry(z).  Silhouette metrics are evaluated
against the blueprint by scripts/blueprint_metrics.py.
"""
import math
import os, sys
import bpy
import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from wee_common import Builder, obj_from_builder, ensure_collections

def _m(M, key):
    """Material resolver: production palette or a single silhouette-test material."""
    if key in M: return M[key]
    if 'silhouette_test' in M: return M['silhouette_test']
    for k in ('hull', 'steel', 'hull_light'):
        if k in M: return M[k]
    raise KeyError(key)


# ------------------------------------------------------------------ dimensions
R = 132.0                 # half diameter in working metres (blueprint D=5000 m scaled to 264 m)
H = 63.36                 # total height; H/D = 0.24 exactly (blueprint 1200/5000)
Z = lambda h: h * H       # convert blueprint height fraction (0..1) to metres

# width fraction = full width / blueprint drawing width = radius / R
# sampled from cleaned front elevation mask at h = .02 .04 ... .76
FRONT_W = [1.0000, 0.9965, 0.9687, 0.9617, 0.9565, 0.9565, 0.9565, 0.9565, 0.9548, 0.9565, 0.9565, 0.9565,
           0.9252, 0.9200, 0.9165, 0.8870, 0.8591, 0.8557, 0.8452, 0.8017, 0.7774, 0.7461, 0.7374, 0.7200,
           0.6139, 0.5791, 0.5548, 0.5235, 0.4939, 0.4609, 0.4139, 0.3983, 0.3791, 0.3565, 0.3391, 0.3339,
           0.3200, 0.3130]
SIDE_W = [1.0000, 0.9955, 0.9532, 0.9443, 0.9399, 0.9332, 0.9332, 0.9310, 0.9265, 0.9176, 0.9154, 0.8686,
          0.8686, 0.8664, 0.8285, 0.8196, 0.7973, 0.7751, 0.7528, 0.7305, 0.6904, 0.6592, 0.6370, 0.6169,
          0.5969, 0.5523, 0.5234, 0.4878, 0.4722, 0.4298, 0.4143, 0.3831, 0.3719, 0.3742, 0.3742, 0.3296,
          0.3163, 0.3118]
# hand-smooth closure above the measured dome shoulder (h=.765..82) into the crown base
CLOSURE = [(0.765, 0.292, 0.296), (0.770, 0.270, 0.278), (0.775, 0.248, 0.252),
           (0.780, 0.226, 0.226), (0.790, 0.205, 0.205), (0.800, 0.200, 0.200),
           (0.820, 0.198, 0.198)]


def _ellipse_ring(B, rx, ry, z, n=144, offset_x=0.0, offset_y=0.0):
    return [B.bm.verts.new((offset_x + rx * math.cos(2 * math.pi * i / n),
                            offset_y + ry * math.sin(2 * math.pi * i / n), z)) for i in range(n)]


def _add_hull(B, mat):
    """Closed lofted elliptical dome from measured blueprint width profiles."""
    bm = B.bm
    idx = B.mat(mat)
    N = 144
    rings = []
    # base skirt at z=0 radius R; table starts h=.02
    rings.append(_ellipse_ring(B, R, R, 0.0, N))
    for i, fr in enumerate(FRONT_W):
        h = round((i + 1) * 0.02, 2)
        rings.append(_ellipse_ring(B, R * fr, R * SIDE_W[i], Z(h), N))
    for (h, fx, fy) in CLOSURE:
        rings.append(_ellipse_ring(B, R * fx, R * fy, Z(h), N))
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(N):
            k = (j + 1) % N
            f = bm.faces.new((a[j], a[k], b[k], b[j]))
            f.material_index = idx
            f.smooth = True
    # bottom & top caps
    f = bm.faces.new(list(reversed(rings[0]))); f.material_index = idx; f.smooth = False
    f = bm.faces.new(tuple(rings[-1])); f.material_index = idx; f.smooth = False


def _revolve_profile(B, profile, mat, seg=144, smooth=True):
    """Closed surface of revolution from a closed-ish (r,z) profile polygon (outer loop)."""
    bm = B.bm
    idx = B.mat(mat)
    n = len(profile)
    rings = []
    for j in range(seg):
        a = 2 * math.pi * j / seg
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * ca, r * sa, z)) for (r, z) in profile])
    for j in range(seg):
        k = (j + 1) % seg
        for p in range(n):
            q = (p + 1) % n
            v = [rings[j][p], rings[j][q], rings[k][q], rings[k][p]]
            # collapse degenerate rings at r==0
            vv = []
            for w in v:
                if w not in vv: vv.append(w)
            if len(vv) < 3: continue
            try:
                f = bm.faces.new(tuple(vv))
                f.material_index = idx
                f.smooth = smooth
            except ValueError:
                pass


def _add_crown(B, mat):
    """Low central reactor drum / bowl (blueprint crown radius ~25-27 m, top ~z59)."""
    prof = [
        (0.0, Z(0.700)), (35.0, Z(0.700)), (34.0, Z(0.725)), (30.0, Z(0.750)), (27.0, Z(0.760)),
        (25.4, Z(0.775)), (24.8, Z(0.800)), (24.4, Z(0.850)), (24.6, Z(0.890)), (25.6, Z(0.910)),
        (26.8, Z(0.925)), (27.1, Z(0.935)), (26.4, Z(0.943)), (24.8, Z(0.940)), (23.6, Z(0.928)),
        (22.8, Z(0.912)), (21.4, Z(0.900)), (17.0, Z(0.892)), (10.5, Z(0.890)), (0.0, Z(0.890)),
    ]
    _revolve_profile(B, prof, mat, seg=128, smooth=True)
    # raised annular lip around reactor opening for a crisp silhouette top arc
    rim = [(24.2, Z(0.928)), (25.8, Z(0.931)), (26.9, Z(0.936)), (26.5, Z(0.943)),
           (25.5, Z(0.946)), (23.8, Z(0.942)), (23.2, Z(0.936))]
    _revolve_profile(B, rim, mat, seg=128, smooth=True)


# ------------------------------------------------------------------ spires
def _add_fin(B, mat, cx, cy, base_z, tip_z, top_hw, base_hw=None, tilt=(0.0, 0.0), levels=None, seg=20):
    """Tapered rounded-rectangle spire; flat capped tip.  top_hw=(hx,hy) at cap."""
    bm = B.bm; idx = B.mat(mat)
    hx_top, hy_top = top_hw
    if base_hw is None:
        base_hw = (hx_top * 1.58, hy_top * 1.58)
    hx_b, hy_b = base_hw
    if levels is None:
        levels = [(0.00, 1.00), (0.18, 1.08), (0.40, 0.99), (0.62, 0.90), (0.82, 0.82),
                  (0.94, 0.90), (1.00, 0.86)]
    rings = []
    for t, fct in levels:
        z = base_z + (tip_z - base_z) * t
        ox, oy = tilt[0] * t, tilt[1] * t
        hx = hx_b * fct if t < 0.5 else hx_top * (0.86 + 0.14 * (1 - t) / 0.5) * fct / 0.90 if False else (hx_b * fct)
        # interpolate widths from base to nominal top, then apply taper factor
        bx = hx_b + (hx_top - hx_b) * min(1.0, t / 0.94)
        by = hy_b + (hy_top - hy_b) * min(1.0, t / 0.94)
        # use level factor as slight bulge relative to linear taper
        hx = bx * (fct if t < 0.5 else 0.94 + (fct - 1.0) * 0.5)
        hy = by * (fct if t < 0.5 else 0.94 + (fct - 1.0) * 0.5)
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a), math.sin(a)
            # superellipse with exponent ~3.2 -> chamfered rounded rectangular section
            px = cx + ox + hx * math.copysign(abs(ca) ** 0.62, ca)
            py = cy + oy + hy * math.copysign(abs(sa) ** 0.62, sa)
            ring.append(bm.verts.new((px, py, z)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(seg):
            k = (j + 1) % seg
            f = bm.faces.new((a[j], a[k], b[k], b[j])); f.material_index = idx; f.smooth = False
    f = bm.faces.new(list(reversed(rings[0]))); f.material_index = idx; f.smooth = False
    f = bm.faces.new(tuple(rings[-1])); f.material_index = idx; f.smooth = False


# 5 tall tapered spires; (x,y) chosen so front-view X offsets match blueprint front
# top-row runs (px->m) and side-view Y offsets match blueprint side elevation runs.
FIN_SPECS = [
    # cx, cy, base_h, tip_h, top_hw(x,y), base_hw(x,y)
    (-27.4, -40.5, 0.635, 0.992, (2.75, 2.65), (4.7, 4.6)),
    (-20.6, -34.0, 0.660, 0.989, (2.65, 2.55), (4.4, 4.3)),
    (-1.6, -11.8, 0.742, 0.993, (2.08, 1.55), (3.3, 2.8)),
    (21.8, 16.2, 0.680, 0.988, (2.55, 1.72), (4.3, 3.4)),
    (28.7, 28.2, 0.642, 0.992, (2.25, 2.55), (4.1, 4.3)),
]




# ================================================================== surface helpers
def _hull_tables():
    hs = [0.0]; rx = [R]; ry = [R]
    for i, fr in enumerate(FRONT_W):
        h = round((i + 1) * 0.02, 2)
        hs.append(h); rx.append(R * fr); ry.append(R * SIDE_W[i])
    for (h, fx, fy) in CLOSURE:
        hs.append(h); rx.append(R * fx); ry.append(R * fy)
    return hs, rx, ry


_HH, _RX, _RY = _hull_tables()


def _hull_rxry(h):
    if h <= _HH[0]: return R, R
    if h >= _HH[-1]: return _RX[-1], _RY[-1]
    for i in range(len(_HH) - 1):
        if _HH[i] <= h <= _HH[i + 1]:
            t = (h - _HH[i]) / (_HH[i + 1] - _HH[i])
            return _RX[i] + (_RX[i + 1] - _RX[i]) * t, _RY[i] + (_RY[i + 1] - _RY[i]) * t
    return _RX[-1], _RY[-1]


def _hull_point(h, ang, offset=0.0):
    rx, ry = _hull_rxry(h)
    return ((rx + offset) * math.cos(ang), (ry + offset) * math.sin(ang), Z(h))


def _hull_patch(B, mat_top, mat_side, h0, h1, a0, a1, off, thick, nh=4, na=4, smooth=True):
    """Closed curved tile following the elliptical hull."""
    bm = B.bm; it = B.mat(mat_top); isd = B.mat(mat_side)
    top, bot = [], []
    for i in range(nh + 1):
        h = h0 + (h1 - h0) * i / nh
        rx, ry = _hull_rxry(h); z = Z(h)
        rowt, rowb = [], []
        for j in range(na + 1):
            a = a0 + (a1 - a0) * j / na
            ca, sa = math.cos(a), math.sin(a)
            rowt.append(bm.verts.new(((rx + off) * ca, (ry + off) * sa, z)))
            rowb.append(bm.verts.new(((rx + off - thick) * ca, (ry + off - thick) * sa, z)))
        top.append(rowt); bot.append(rowb)

    def face(vs, mat, sm):
        f = bm.faces.new(vs); f.material_index = mat; f.smooth = sm
    for i in range(nh):
        for j in range(na):
            face((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]), it, smooth)
            face((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]), isd, False)
    for j in range(na):
        face((top[nh][j], top[nh][j + 1], bot[nh][j + 1], bot[nh][j]), isd, False)
        face((top[0][j + 1], top[0][j], bot[0][j], bot[0][j + 1]), isd, False)
    for i in range(nh):
        face((top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0]), isd, False)
        face((top[i + 1][na], top[i][na], bot[i][na], bot[i + 1][na]), isd, False)


# ================================================================== hull & armor
def _add_hull(B, mat):
    """Closed lofted elliptical dome from measured blueprint width profiles."""
    bm = B.bm; idx = B.mat(mat); N = 144
    rings = [_ellipse_ring(B, R, R, 0.0, N)]
    for i, fr in enumerate(FRONT_W):
        h = round((i + 1) * 0.02, 2)
        rings.append(_ellipse_ring(B, R * fr, R * SIDE_W[i], Z(h), N))
    for (h, fx, fy) in CLOSURE:
        rings.append(_ellipse_ring(B, R * fx, R * fy, Z(h), N))
    for a, b in zip(rings[:-1], rings[1:]):
        for j in range(N):
            k = (j + 1) % N
            f = bm.faces.new((a[j], a[k], b[k], b[j])); f.material_index = idx; f.smooth = True
    f = bm.faces.new(list(reversed(rings[0]))); f.material_index = idx; f.smooth = False
    f = bm.faces.new(tuple(rings[-1])); f.material_index = idx; f.smooth = False


ARM_ANGLES = [(-90.0 + 30.0 * k) % 360.0 for k in range(12)]     # one arm faces front (-Y)
# sectors between arms, centre angles
SECTOR_CENTERS = [(-75.0 + 30.0 * j) % 360.0 for j in range(12)]
OPEN_SECTORS = [0, 2, 4, 6, 8, 10, 11]       # front-left/right bays flank the central south arm
ARMOR_SECTORS = [j for j in range(12) if j not in OPEN_SECTORS]


def _add_armor_patches(B, M):
    # skirt belt bands and plates on armored petals
    bands = [(0.035, 0.085), (0.085, 0.145), (0.145, 0.225), (0.225, 0.315), (0.315, 0.405),
             (0.405, 0.495), (0.495, 0.585), (0.585, 0.665), (0.665, 0.725), (0.725, 0.758)]
    for j in ARMOR_SECTORS:
        ac = math.radians(SECTOR_CENTERS[j])
        for bi, (h0, h1) in enumerate(bands):
            rm = 0.5 * (R * _hull_rxry(h0)[0] + R * _hull_rxry(h1)[0])
            arm_hw = 4.4
            margin = math.degrees(math.asin(min(0.9, arm_hw / max(20.0, rm)))) + 0.7
            usable = 15.0 - margin
            nt = 2 if rm > 60 else 1
            tw = 2.0 * usable / nt
            for k in range(nt):
                cd = SECTOR_CENTERS[j] - usable + tw * (k + 0.5)
                a0 = math.radians(cd - tw * 0.5 + 0.22); a1 = math.radians(cd + tw * 0.5 - 0.22)
                matk = ['hull', 'hull_mid', 'hull', 'hull_light', 'hull_mid', 'hull_dark'][(j + bi * 2 + k) % 6]
                off = 0.28 + (0.14 if (bi + k + j) % 4 == 0 else 0.0)
                _hull_patch(B, _m(M, matk), _m(M, 'hull_dark'), h0 + 0.004, h1 - 0.004, a0, a1, off, 0.42, nh=2, na=3)
                # snow dusting on outer plates
                if bi >= 7 and (k + j + bi) % 3 == 0:
                    _hull_patch(B, _m(M, 'snow_soft'), _m(M, 'snow_cap'), h0 + 0.018, h1 - 0.016,
                                a0 + 0.028, a1 - 0.028, off + 0.05, 0.12, nh=1, na=2)
                # grille inlays / raised hatches
                if bi in (3, 4, 5, 6) and (k * 2 + bi + j) % 3 == 0:
                    _hull_patch(B, _m(M, 'grille'), _m(M, 'hull_dark'), h0 + 0.025, h0 + (h1 - h0) * 0.58,
                                a0 + (a1 - a0) * 0.24, a1 - (a1 - a0) * 0.24, off + 0.055, 0.08, nh=1, na=3)
                if bi in (1, 2) and k == 0 and j % 2 == 0:
                    _hull_patch(B, _m(M, 'hull_light'), _m(M, 'hull_dark'), h0 + 0.012, h1 - 0.012,
                                a0 + 0.04, a1 - 0.04, off + 0.09, 0.12, nh=1, na=2)


def _add_rim_belts(B, M):
    """Circumferential machined belts hugging the plinth skirt (no silhouette overshoot)."""
    for (h0, h1, off, matk) in [(0.022, 0.055, 0.10, 'hull_mid'), (0.060, 0.082, 0.08, 'hull_dark'),
                                 (0.158, 0.178, 0.07, 'hull_light'), (0.235, 0.255, 0.09, 'hull_mid'),
                                 (0.745, 0.762, 0.08, 'hull_light')]:
        nseg = 144
        for k in range(nseg):
            a0 = 2 * math.pi * k / nseg + 0.003; a1 = 2 * math.pi * (k + 1) / nseg - 0.003
            _hull_patch(B, _m(M, matk), _m(M, 'hull_dark'), h0, h1, a0, a1, off, 0.10, nh=1, na=1, smooth=True)


def _add_arms(B, M, with_pads=True):
    """12 radial buttress arms lofted on the dome surface, ending in hammer pads."""
    bm = B.bm
    hi, lo = 0.752, 0.112
    # sample heights from hub shoulder down the slope to outer rim
    ts = [i / 26.0 for i in range(27)]
    for k, deg in enumerate(ARM_ANGLES):
        a = math.radians(deg); ux, uy = math.cos(a), math.sin(a)
        tx, ty = -uy, ux
        rings = []
        for t in ts:
            h = hi + (lo - hi) * (t ** 1.08)
            rx, ry = _hull_rxry(h)
            rho = 1.0 / math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
            # arm width / lift profile
            pad = max(0.0, (t - 0.865) / 0.135)
            hw = 2.8 + 1.15 * math.sin(math.pi * min(1.0, t * 1.1)) + 4.8 * (pad ** 0.75)
            lift = 0.55 + 0.80 * math.sin(math.pi * min(1.0, t)) + 0.85 * pad
            zbase = Z(h)
            # slightly crowned top: cross-section 6 points (side skirts + raised crown)
            pts = []
            for (lat, up) in ((-hw, 0.0), (-hw * 0.78, lift), (hw * 0.78, lift), (hw, 0.0)):
                px = rho * ux + lat * tx; py = rho * uy + lat * ty
                pts.append(bm.verts.new((px, py, zbase + up)))
            rings.append(pts)
        idx_side = B.mat(_m(M, 'hull_dark'))
        nseg = len(rings) - 1
        for si, (a4, b4) in enumerate(zip(rings[:-1], rings[1:])):
            t = (si + 0.5) / nseg
            if si == 0:
                topk = 'hull_light'
            elif 0.20 <= t < 0.25 or 0.42 <= t < 0.47:
                topk = 'grille'
            elif 0.75 <= t < 0.82:
                topk = 'paint_yellow'
            elif t > 0.90:
                topk = 'hull_light'
            else:
                topk = ('hull_mid', 'hull', 'hull_mid', 'hull_light', 'hull', 'hull_mid')[(si + k) % 6]
            itop = B.mat(_m(M, topk)); isd = idx_side
            for q in range(4):
                qn = (q + 1) % 4
                f = bm.faces.new((a4[q], a4[qn], b4[qn], b4[q]))
                f.material_index = itop if q in (1, 2) else isd
                f.smooth = q in (1, 2)
        f = bm.faces.new(tuple(reversed(rings[0]))); f.material_index = idx_side
        f = bm.faces.new(tuple(rings[-1])); f.material_index = idx_side
        # small marker lamps sitting on the arm crown (inside its existing envelope)
        for tt in (0.16, 0.36, 0.58, 0.80, 0.93):
            h = hi + (lo - hi) * (tt ** 1.08); rx, ry = _hull_rxry(h); rho = 1.0 / math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
            pad = max(0.0, (tt - 0.865) / 0.135)
            lift = 0.55 + 0.80 * math.sin(math.pi * min(1.0, tt)) + 0.85 * pad
            B.sphere((rho * ux + 2.0 * tx, rho * uy + 2.0 * ty, Z(h) + lift * 0.78), 0.34,
                     _m(M, 'lamp_amber' if tt not in (0.58,) else 'lamp_cyan'), segments=7, rings=4)


def _add_bay_machinery(B, M):
    """Industrial city greebles in the open bays (alternating sectors) sitting on the dark hull."""
    import random
    for j in OPEN_SECTORS:
        rng = random.Random(900 + j * 17)
        ac_deg = SECTOR_CENTERS[j]
        # bay angular extent 30deg between arms; keep away from arms by +/-4.2deg at each radius
        # outer gantry ribs following the radial edges
        for side in (-1, 1):
            ad = math.radians(ac_deg + side * 10.4)
            for i in range(1, 20):
                t = i / 20.0
                h = 0.735 - t * 0.62
                rx, ry = _hull_rxry(h); rho = 1.0 / math.sqrt((math.cos(ad) / rx) ** 2 + (math.sin(ad) / ry) ** 2)
                if i % 4 == 0:
                    B.box((rho * math.cos(ad), rho * math.sin(ad), Z(h) + 0.55), (6.0, 1.0, 0.7), _m(M, 'hull_mid'), rot_z=ad)
                    B.sphere((rho * math.cos(ad), rho * math.sin(ad), Z(h) + 1.15), 0.32, _m(M, 'lamp_amber'), segments=7, rings=4)
        # dense machinery rows in the valley of each open bay
        for row in range(11):
            # radial direction bands from inner to outer
            frac = (row + 0.5) / 11.0
            h = 0.70 - frac * 0.56
            rx, ry = _hull_rxry(h); z0 = Z(h)
            halfspan = 7.4 + 2.6 * math.sin(math.pi * frac)   # degrees half width narrower near hub/rim
            n = 9
            for m in range(n):
                offd = -halfspan + 2 * halfspan * m / (n - 1) + rng.uniform(-0.55, 0.55)
                ang = math.radians(ac_deg + offd)
                rho = 1.0 / math.sqrt((math.cos(ang) / rx) ** 2 + (math.sin(ang) / ry) ** 2)
                cx, cy = rho * math.cos(ang), rho * math.sin(ang)
                wn = rng.uniform(1.5, 3.1); dn = rng.uniform(1.4, 3.0)
                hh = rng.uniform(0.7, 2.4) * (1.0 - 0.40 * frac)
                matk = rng.choice(['hull_dark', 'hull_mid', 'hull', 'hull_shadow', 'hull_mid', 'hull', 'warm_rust', 'paint_blue'])
                B.box((cx, cy, z0 + hh * 0.5 + 0.25), (wn, dn, hh), _m(M, matk), rot_z=ang + rng.uniform(-0.35, 0.35))
                if rng.random() < 0.28 and hh > 1.1:
                    B.box((cx, cy, z0 + hh + 0.34), (wn * 0.82, dn * 0.82, 0.12), _m(M, 'snow_soft'), rot_z=ang)
                if rng.random() < 0.11:
                    B.box((cx, cy, z0 + hh * 0.72 + 0.28), (0.32, max(0.6, dn * 0.45), 0.38),
                          _m(M, 'lamp_amber' if rng.random() < 0.65 else 'lamp_cyan'), rot_z=ang)
                if rng.random() < 0.18:
                    # small vertical tank / stack
                    rad = rng.uniform(0.6, 1.25); th = rng.uniform(1.5, 3.4) * (1.0 - 0.3 * frac)
                    B.cylinder((cx + rng.uniform(-1.2, 1.2), cy + rng.uniform(-1.2, 1.2), z0 + th * 0.5 + 0.2), rad, th,
                               _m(M, rng.choice(['hull_mid', 'hull', 'hull_dark', 'warm_rust'])), segments=10)
        # radial conduit pipes (two per bay)
        for offd in (-4.6, 4.4):
            pts = []
            for t in range(12):
                h = 0.69 - 0.54 * t / 11.0
                rx, ry = _hull_rxry(h); ang = math.radians(ac_deg + offd)
                rho = 1.0 / math.sqrt((math.cos(ang) / rx) ** 2 + (math.sin(ang) / ry) ** 2)
                pts.append((rho * math.cos(ang), rho * math.sin(ang), Z(h) + 0.95 + 0.5 * math.sin(math.pi * t / 11.0)))
            for p, q in zip(pts[:-1], pts[1:]):
                B.cylinder_between(p, q, 0.32, _m(M, 'warm_rust' if offd < 0 else 'hull'), segments=7)


# ================================================================== crown detail
def _add_crown(B, mat):
    """Low central reactor drum / bowl (blueprint crown radius ~25-27 m, top ~z59)."""
    mat = mat
    prof = [
        (0.0, Z(0.700)), (35.0, Z(0.700)), (34.0, Z(0.725)), (30.0, Z(0.750)), (27.0, Z(0.760)),
        (25.4, Z(0.775)), (24.8, Z(0.800)), (24.4, Z(0.850)), (24.6, Z(0.890)), (25.6, Z(0.910)),
        (26.8, Z(0.925)), (27.1, Z(0.935)), (26.4, Z(0.943)), (24.8, Z(0.940)), (23.6, Z(0.928)),
        (22.8, Z(0.912)), (21.4, Z(0.900)), (17.0, Z(0.892)), (10.5, Z(0.890)), (0.0, Z(0.890)),
    ]
    _revolve_profile(B, prof, mat, seg=128, smooth=True)
    rim = [(24.2, Z(0.928)), (25.8, Z(0.931)), (26.9, Z(0.936)), (26.5, Z(0.943)),
           (25.5, Z(0.946)), (23.8, Z(0.942)), (23.2, Z(0.936))]
    _revolve_profile(B, rim, mat, seg=128, smooth=True)


def _add_crown_detail(B, M):
    """Surface machinery, vent bands, reactor grid and emitter face on the crown."""
    # drum horizontal belts / rings
    for zc, r, hh, mk in [(Z(0.792), 25.0, 0.85, 'hull_light'), (Z(0.842), 24.75, 0.55, 'hull_mid'),
                          (Z(0.884), 25.0, 0.65, 'hull_light')]:
        seg = 96
        for k in range(seg):
            a0 = 2 * math.pi * k / seg; a1 = 2 * math.pi * (k + 1) / seg
            p0 = (r * math.cos(a0), r * math.sin(a0), zc - hh * 0.5); p1 = (r * math.cos(a0), r * math.sin(a0), zc + hh * 0.5)
            p2 = (r * math.cos(a1), r * math.sin(a1), zc + hh * 0.5); p3 = (r * math.cos(a1), r * math.sin(a1), zc - hh * 0.5)
            vs = [B.bm.verts.new(p) for p in (p0, p3, p2, p1)]
            f = B.bm.faces.new(vs); f.material_index = B.mat(_m(M, mk)); f.smooth = True
    # vertical ribs and trapezoid panels around drum wall (z ~49.5..57)
    for k in range(48):
        a = math.radians(k * 7.5 + 3.75)
        # use wedge boxes tangent to cylindrical wall, radius 25.0
        r = 25.05
        for (zc, hh, ww, mk) in [(Z(0.815), 1.55, 1.15, 'hull_mid' if k % 3 else 'hull'),
                                 (Z(0.862), 1.35, 1.15, 'hull_dark' if k % 2 else 'hull_mid')]:
            B.box((r * math.cos(a), r * math.sin(a), zc), (1.05, ww, hh), _m(M, mk), rot_z=a)
    # louver band at z~52.8 (h=.834) with 36 slots
    for k in range(36):
        a = math.radians(k * 10.0 + 5.0)
        r = 24.9
        B.box((r * math.cos(a), r * math.sin(a), Z(0.832)), (0.5, 2.25, 1.05), _m(M, 'grille'), rot_z=a)
        B.box(((r + 0.15) * math.cos(a), (r + 0.15) * math.sin(a), Z(0.832) + 0.68), (0.35, 2.5, 0.22), _m(M, 'hull_light'), rot_z=a)
        B.box(((r + 0.15) * math.cos(a), (r + 0.15) * math.sin(a), Z(0.832) - 0.68), (0.35, 2.5, 0.22), _m(M, 'hull_dark'), rot_z=a)
        if k % 3 == 0:
            B.box(((r + 0.25) * math.cos(a), (r + 0.25) * math.sin(a), Z(0.795)), (0.7, 2.6, 1.25), _m(M, 'hull'), rot_z=a)
    # reactor basin top: concentric rings + turbine vanes + bright emitter disc (r=0.075R ~9.9 m)
    z_em = Z(0.905); r_core = 9.8
    # dark basin backdrop
    B.flat_ring((0, 0), r_core, 21.2, Z(0.897), _m(M, 'hull_shadow'), segments=96)
    # concentric machined rings
    for rr, wd, mk, zz in [(r_core, 0.55, 'hull_light', Z(0.904)), (10.9, 0.42, 'hull_dark', Z(0.902)),
                            (13.5, 0.55, 'hull_mid', Z(0.898)), (16.3, 0.55, 'hull_light', Z(0.900)),
                            (19.0, 0.75, 'hull_mid', Z(0.905)), (21.0, 1.0, 'hull_light', Z(0.912))]:
        B.flat_ring((0, 0), rr, rr + wd, zz, _m(M, mk), segments=96)
    # radial vanes in annular reactor basin (36) and spokes in core (24)
    for k in range(36):
        a = math.radians(k * 10.0 + 2.5)
        rr = 15.3
        B.box((rr * math.cos(a), rr * math.sin(a), Z(0.902)), (10.4, 0.42, 0.48), _m(M, 'hull_mid' if k % 2 else 'grille'), rot_z=a)
    for k in range(24):
        a = math.radians(k * 15.0)
        rr = 6.6
        B.box((rr * math.cos(a), rr * math.sin(a), Z(0.909)), (4.8, 0.26, 0.24), _m(M, 'grille'), rot_z=a)
    # glowing emitter face (centre reactor grid)
    B.cylinder((0, 0, z_em + 0.18), r_core - 0.35, 0.36, _m(M, 'emitter_cap'), segments=72)
    for rr in (2.4, 4.6, 6.9, 8.9):
        B.flat_ring((0, 0), rr, rr + 0.22, z_em + 0.38, _m(M, 'hull_dark'), segments=64)
    B.cylinder((0, 0, z_em + 0.55), 1.55, 0.55, _m(M, 'hull_dark'), segments=24)
    # 12 radial crown shoulder buttresses linking the drum to the hull shoulder
    for deg in ARM_ANGLES:
        a = math.radians(deg)
        # thick fin plate along radial direction near base of crown
        pts = [(25.0, Z(0.79)), (29.0, Z(0.77)), (36.5, Z(0.75)), (38.5, Z(0.752)),
               (34.0, Z(0.782)), (27.0, Z(0.815))]
        ca, sa = math.cos(a), math.sin(a)
        va = [B.bm.verts.new((r * ca - 1.0 * -sa, r * sa - 1.0 * ca, z)) for (r, z) in pts]
        vb = [B.bm.verts.new((r * ca + 1.0 * -sa, r * sa + 1.0 * ca, z)) for (r, z) in pts]
        idx = B.mat(_m(M, 'hull_mid'))
        f = B.bm.faces.new(va); f.material_index = idx
        f = B.bm.faces.new(list(reversed(vb))); f.material_index = idx
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            f = B.bm.faces.new((va[i], va[j], vb[j], vb[i])); f.material_index = idx
    for k in range(24):
        a = math.radians(k * 15.0 + 7.5)
        rr = 25.2
        B.sphere((rr * math.cos(a), rr * math.sin(a), Z(0.90)), 0.17, _m(M, 'lamp_amber'), segments=6, rings=4)
    # fine pipework around drum rear/side (mostly cosmetic)
    for deg in (15, 45, 75, 105, 135, 165, 195, 225, 255, 285, 315, 345):
        a = math.radians(deg)
        for rr, rad, zz, hh, mk in [(25.85, 0.22, Z(0.86), Z(0.086), 'hull_light'), (25.7, 0.18, Z(0.875), Z(0.06), 'warm_rust')]:
            B.cylinder((rr * math.cos(a), rr * math.sin(a), zz), rad, hh, _m(M, mk), segments=8)


def _add_spires_detail(B, M):
    """Armor ridges, grille insets and marker lamps on the five tapered reactor spires."""
    for k, (cx, cy, bh, th, top_hw, base_hw) in enumerate(FIN_SPECS):
        zb = Z(bh); zt = Z(th)
        ang = math.atan2(cy, cx)
        cr, sr = math.cos(ang), math.sin(ang)
        # ribbed vertical strips on the camera-facing (south) side and lateral faces
        for lat_frac in (-0.52, 0.0, 0.52):
            for t0, t1, wfrac, mk in [(0.08, 0.42, 0.18, 'hull_mid'), (0.47, 0.79, 0.16, 'hull_light'),
                                       (0.15, 0.34, 0.50, 'grille')]:
                t = 0.5 * (t0 + t1); zc = zb + (zt - zb) * t
                # width interpolation along height (same taper as silhouette)
                def width_at(tt):
                    if tt <= 0.94:
                        return base_hw[0] + (top_hw[0] - base_hw[0]) * min(1.0, tt / 0.94), base_hw[1] + (top_hw[1] - base_hw[1]) * min(1.0, tt / 0.94)
                    return top_hw
                wx, wy = width_at(t)
                # surface located toward -Y/front (visible in hero renders) and angled sides
                py = cy - wy * 0.95 + cr * 0  # front face of fin
                px = cx + lat_frac * wx
                # only place strips whose lateral fraction is within half width
                if abs(lat_frac) > 0.99: continue
                B.box((px, py, zc), (max(0.35, wx * wfrac * 0.42), 0.24, (zt - zb) * (t1 - t0) * 0.88),
                      _m(M, mk), rot_z=ang + math.pi / 2.0)
        # lamps and cap
        B.sphere((cx, cy - base_hw[1] * 0.55, zb + (zt - zb) * 0.70), 0.22, _m(M, 'lamp_white'), segments=7, rings=4)
        B.sphere((cx, cy - base_hw[1] * 0.40, zb + (zt - zb) * 0.91), 0.16, _m(M, 'lamp_amber'), segments=7, rings=4)


def _add_fin_plated(B, M, index, cx, cy, base_z, tip_z, top_hw, base_hw=None, seg=20):
    """Tapered spire with paneled faces (materials vary by angular face and height band)."""
    bm = B.bm
    hx_top, hy_top = top_hw
    if base_hw is None: base_hw = (hx_top * 1.58, hy_top * 1.58)
    hx_b, hy_b = base_hw
    levels = [(0.00, 1.00), (0.16, 1.06), (0.34, 0.99), (0.52, 0.92), (0.70, 0.85),
              (0.84, 0.82), (0.94, 0.88), (1.00, 0.84)]
    rings = []
    for t, fct in levels:
        z = base_z + (tip_z - base_z) * t
        bx = hx_b + (hx_top - hx_b) * min(1.0, t / 0.94)
        by = hy_b + (hy_top - hy_b) * min(1.0, t / 0.94)
        hx = bx * (fct if t < 0.5 else 0.94 + (fct - 1.0) * 0.5)
        hy = by * (fct if t < 0.5 else 0.94 + (fct - 1.0) * 0.5)
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ca, sa = math.cos(a), math.sin(a)
            px = cx + hx * math.copysign(abs(ca) ** 0.46, ca)
            py = cy + hy * math.copysign(abs(sa) ** 0.46, sa)
            ring.append(bm.verts.new((px, py, z)))
        rings.append(ring)
    for li, (a, b) in enumerate(zip(rings[:-1], rings[1:])):
        for j in range(seg):
            k = (j + 1) % seg
            f = bm.faces.new((a[j], a[k], b[k], b[j]))
            # material pattern: darker grille band at rings 3-4, light cap, alternating steel facets
            if li == 3 and j in (4, 5, 6, 13, 14, 15): mk = 'grille'
            elif li == 1: mk = 'hull'
            elif li >= 5: mk = 'hull_light' if li == 5 else 'hull'
            else:
                mk = ('hull', 'hull_mid', 'hull', 'hull_light', 'hull_mid', 'hull')[((j // 2) + li + index) % 6]
            f.material_index = B.mat(_m(M, mk)); f.smooth = False
    f = bm.faces.new(list(reversed(rings[0]))); f.material_index = B.mat(_m(M, 'hull_dark')); f.smooth = False
    f = bm.faces.new(tuple(rings[-1])); f.material_index = B.mat(_m(M, 'hull_light')); f.smooth = False
    # a few small indicator lamps on the camera-facing (-Y) face, embedded within silhouette
    z_mid = base_z + (tip_z - base_z) * 0.60
    B.sphere((cx, cy - hy_b * 0.78, z_mid), 0.20, _m(M, 'lamp_white'), segments=7, rings=4)
    B.sphere((cx, cy - hy_b * 0.60, base_z + (tip_z - base_z) * 0.84), 0.15, _m(M, 'lamp_amber'), segments=7, rings=4)


# ================================================================== main builder
def build_blueprint_engine_only(M, collection=None):
    C = ensure_collections()
    engine = collection or C['WEE_10_Engine']
    dummy = _m(M, 'hull')
    # 1) dark structural hull from measured silhouettes
    hull = Builder(); _add_hull(hull, _m(M, 'hull_shadow')); obj_from_builder(hull, 'WEE_BP_Hull', engine)
    # 2) armor petals, belts, 12 arms, bay machinery
    armor = Builder(); _add_armor_patches(armor, M); _add_rim_belts(armor, M)
    obj_from_builder(armor, 'WEE_BP_ArmorPlates', engine)
    arms = Builder(); _add_arms(arms, M, with_pads=True); obj_from_builder(arms, 'WEE_BP_RadialArms12', engine)
    bays = Builder(); _add_bay_machinery(bays, M); obj_from_builder(bays, 'WEE_BP_OpenBays', engine)
    # 3) crown drum, detailed reactor face, spires
    crown = Builder(); _add_crown(crown, dummy); _add_crown_detail(crown, M)
    obj_from_builder(crown, 'WEE_BP_ReactorCrown', engine)
    spires = Builder()
    for k, (cx, cy, bh, th, top_hw, base_hw) in enumerate(FIN_SPECS):
        _add_fin_plated(spires, M, k, cx, cy, Z(bh), Z(th), top_hw, base_hw)
    obj_from_builder(spires, 'WEE_BP_ReactorSpires', engine)
    return engine
