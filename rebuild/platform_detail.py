"""M10 tower-root platform reconstruction (first authored grey candidate).

Geometry lives between the existing fitted drum and the two neighbouring arm
roots.  The fitted lathe remains as the inner pressure hull; this module adds
a real turntable carrier ring, raised machinery on all seven bay roofs and
hanging service trusses below their near-tower underside.  Everything is
procedural, triangulable by Builder, and merged by subsystem/material so the
object budget stays below 5000.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from geometry import Builder, SPOKES, TAU, deck_height
from tower_detail import _merge_temporary


def _at(angle, radius, tangent, z):
    return (cos(angle) * radius - sin(angle) * tangent,
            sin(angle) * radius + cos(angle) * tangent, z)


def _radial(theta):
    return (cos(theta), sin(theta), 0.0)


def _outline(hr, ht, cr, ct):
    return [(-hr + cr, -ht), (hr - cr, -ht), (hr, -ht + ct), (hr, ht - ct),
            (hr - cr, ht), (-hr + cr, ht), (-hr, ht - ct), (-hr, -ht + ct)]


def _block(temp, name, theta, rc, tc, hr, ht, zb, zt, cr, ct,
           material, top_scale=.93):
    """Chamfered cast block, flat bottom/top but real prismatic thickness."""
    hrt, htt = hr * top_scale, ht * top_scale
    crt, ctt = cr * top_scale, ct * top_scale
    bottom = [_at(theta, rc + dr, tc + dt, zb)
              for dr, dt in _outline(hr, ht, cr, ct)]
    top = [_at(theta, rc + dr, tc + dt, zt)
           for dr, dt in _outline(hrt, htt, crt, ctt)]
    temp.loft(name, [bottom, top], material)


def _bay_geometry(shape, bay):
    theta = TAU * (bay + .5) / SPOKES
    r_in = shape["inner_r"] - 2.0
    z_in = deck_height(shape["inner_r"], shape) - .12
    # The same outer-radius rule as geometry.py's "Bay .. inner horseshoe".
    def outer_at(rel):
        t = abs(rel) / (pi / SPOKES)
        return max(shape["inner_r"] + 1.0,
                   shape["waist"] + shape[f"bay_radius_{bay}"]
                   + shape["waist_shoulder"] * t * t
                   + (shape["arm_tip"] * shape["arch_width"] - shape["waist"]) * t ** 7)
    return theta, r_in, z_in, outer_at


def _surface_z(shape, bay, geometry, theta_abs, radius):
    theta, r_in, z_in, outer_at = geometry
    rel = atan2(sin(theta_abs - theta), cos(theta_abs - theta))
    outer = outer_at(rel)
    t = min(1.0, abs(rel) / (pi / SPOKES))
    oz = deck_height(outer, shape) - .37 + .26 * (1 - t)
    if radius >= outer * .981:
        return oz - .48
    return z_in + (oz - z_in) * (max(0.0, radius - r_in) / (outer * .981 - r_in))


def _underside_z(shape, bay, geometry, theta_abs, radius):
    theta, r_in, z_in, outer_at = geometry
    rel = atan2(sin(theta_abs - theta), cos(theta_abs - theta))
    outer = outer_at(rel)
    t = min(1.0, abs(rel) / (pi / SPOKES))
    oz = deck_height(outer, shape) - .37 + .26 * (1 - t)
    low_inner = z_in - shape["thickness"] * .83
    low_outer = min(oz - .68, oz - shape["thickness"] * .9
                    + shape["root_gap"] + shape["arch_rise"] * (1 - t * t))
    return low_inner + (low_outer - low_inner) * (radius - r_in) / (outer - r_in)


def _roof_block(pool, name, shape, bay, geometry, theta, rc, tc, hr, ht, elev,
                material, cr, ct, top_scale=.93):
    """Cast housing on a bay roof; bottom is embedded in the fitted roof."""
    levels = []
    for dr, dt in _outline(hr, ht, cr, ct):
        x, y, _ = _at(theta, rc + dr, tc + dt, 0.0)
        levels.append(_surface_z(shape, bay, geometry, atan2(y, x), hypot(x, y)))
    # A large value is an absolute cap floor returned by a previous housing;
    # normal elevations (<= 1) are measured above the local roof maximum.
    zb = min(levels) - .085
    zt = elev if elev > 5.0 else max(levels) + elev
    _block(pool, name, theta, rc, tc, hr, ht, zb, zt, cr, ct, material, top_scale)
    return zt


def _top_slab(pool, name, theta, rc, tc, hr, ht, base, thickness, material,
              cr, ct, top_scale=.91):
    _block(pool, name, theta, rc, tc, hr, ht, base - .025, base + thickness,
           cr, ct, material, top_scale)


def add_platform_details(builder, shape):
    """Build all seven bay platforms in the engine group."""
    previous_group = builder.group
    builder.group = "engine"
    pools = {}

    def p(category, material):
        key = (category, material)
        if key not in pools:
            pools[key] = Builder()
        return pools[key]

    # ------------------------------------------------------------------
    # PLAT-A/B carrier: one continuous thick turntable bed, then cast shoes,
    # wedges, gaskets, retainers and bolts.  It sits over the inner roof and
    # around the fitted drum; it is a carrier, not another smooth cover.
    # ------------------------------------------------------------------
    builder.lathe("Platform • stepped turntable carrier bed", [
        (13.08, 10.92), (15.36, 10.58), (15.58, 10.72), (15.58, 11.26),
        (15.38, 11.48), (15.16, 11.67), (13.42, 11.90), (13.26, 12.06),
        (13.02, 12.06), (12.86, 11.90), (12.86, 11.38)], "recess", segments=140)
    for k in range(28):
        theta = TAU * (k + .5) / 28.0
        rc = 14.27
        heavy = k % 4 == 0
        slug = k % 4 == 1
        dark = k % 4 == 3
        if heavy:
            material, hr, ht, top, thick = "recess", .715, 1.35, 12.24, .18
        elif dark:
            material, hr, ht, top, thick = "graphite", .655, 1.25, 12.07, .08
        elif slug:
            material, hr, ht, top, thick = "alloy", .69, 1.28, 12.15, .15
        else:
            material, hr, ht, top, thick = "steel", .675, 1.23, 12.11, .12
        if k in (0, 12):
            # Trial10: the two dark heavy shoes at the front-left/front-right
            # projected flood coordinates are the plausible edge contributors
            # (trial09 showed their decorations alone were not).  Reduce only
            # their contrast to graphite, retain geometry and neighbours.
            material = "graphite"
        pool = p("turntable", material)
        _block(pool, f"turntable shoe {k+1:02d}", theta, rc, 0, hr, ht,
               11.62, top, hr * .27, ht * .20, material)
        # Bolted top cap / replaceable hatch with dark gasket seat.
        capmat = "steel" if material in ("ceramic", "alloy") else "alloy"
        _top_slab(p(capmat, capmat), f"turntable shoe cap {k+1:02d}", theta,
                  rc + .04, 0, hr * .66, ht * .61, top, thick, capmat,
                  hr * .20, ht * .15)
        capz = top + thick
        if heavy or dark:
            # Cel: dark gasket inset bounded by two bright slats.
            _top_slab(p("graphite_ports", "graphite"), f"turntable dark port {k+1:02d}",
                      theta, rc + .06, 0, hr * .36, ht * .39, capz, .022,
                      "graphite", .12, .18)
            for s in (-.30, 0.0, .30):
                _top_slab(p("alloy_slats", "alloy"), f"turntable port louvre {k+1:02d}",
                          theta, rc + .06 + s, 0, .034, ht * .34, capz + .020,
                          .050, "alloy", .012, .05)
        else:
            # Alloy sliding lock / pull bar on service shoe.
            _top_slab(p("alloy_bars", "alloy"), f"turntable lock bar {k+1:02d}",
                      theta, rc + .05, 0, .11, ht * .38, capz, .070,
                      "alloy", .035, .13)
        for dr in (-.21, .21):
            for dt in (-ht * .66, ht * .66):
                x, y, z = _at(theta, rc + dr, dt, capz - .015)
                q = (x, y, z + .095)
                p("alloy_bolts", "alloy").cylinder(
                    f"turntable shoe stud {k+1:02d}", (x, y, z), q, .075, "alloy", 6)
    # Stepped retaining flange under the shoes, kept inside the fitted drum
    # radius at its lower support.
    p("turntable_underflange", "steel").lathe(
        "turntable lower retaining flange",
        [(13.46, 10.44), (15.14, 10.27), (15.24, 10.35), (15.14, 10.60),
         (13.45, 10.78)], "steel", segments=140)
    # Trial27: video720p turret side is a continuous fluted drum. Add a
    # lower ring of 56 deep radial cooling/buttress fins outside the cast
    # shoes, bridging the staggered shoe gaps from z10.84 to12.13.
    for k in range(56):
        theta = TAU * k / 56.0
        fmaterial = "alloy" if k % 8 == 0 else "steel"
        _block(p("lower_radiator", fmaterial),
               f"lower turret radiator buttress {k+1:02d}", theta, 15.35, 0,
               .34, .085, 10.84, 12.12 + (.075 if k % 4 == 0 else 0.0),
               .075, .028, fmaterial, .94)
    # Video P1 00:28-00:35 reference: above the flanged turntable sits a
    # dense ring of leaning gothic A-frames.  Trial16 adds solid steel
    # buttress pairs from the upper ring top into the fitted crown skirt,
    # with alloy apex shoes and graphite foot gussets (no decals).
    for k in range(14):
        if False:
            # Trial17: retain only braces whose projections cover the two
            # newly recovered high-reference A tiles; omit the others that
            # only added gradients in quiet reference cells.
            continue
        theta = TAU * (2 * k + .5) / 28.0
        apex = _at(theta, 10.88, 0.0, 15.06)
        for s in (-1, 1):
            foot = _at(theta, 13.03, s * .54, 13.79)
            p("crown_buttress", "steel").beam(
                f"crown gothic lean strut {k+1:02d} {s}", foot, apex,
                .235, "steel", normal=_radial(theta), depth=.30)
            # Short base shoe tying each strut to the ring.
            p("crown_buttress_foot", "graphite").beam(
                f"crown gothic foot shoe {k+1:02d} {s}",
                _at(theta, 13.02, s * .32, 13.755), _at(theta, 12.72, s * .56, 13.89),
                .30, "graphite", normal=_radial(theta), depth=.24)
        # Horizontal tie and a small raised apex keystone.
        p("crown_buttress", "steel").beam(
            f"crown gothic tie {k+1:02d}",
            _at(theta, 13.02, -.59, 13.83), _at(theta, 13.02, .59, 13.83),
            .21, "steel", normal=_radial(theta), depth=.25)
        p("crown_buttress_cap", "alloy").beam(
            f"crown gothic apex shoe {k+1:02d}", _at(theta, 11.00, -.26, 14.97),
            _at(theta, 11.00, .26, 14.97), .32, "alloy",
            normal=_radial(theta), depth=.36)
    # Upper crown-seat drive/gimbal ring fills the previously smooth upper
    # shoulder band visible in PLAT-A.  Dark carrier + 28 real toothed shoes.
    builder.lathe("Platform • crown-seat upper drive carrier", [
        (12.02, 12.84), (13.08, 12.73), (13.30, 12.88), (13.30, 13.30),
        (13.12, 13.54), (12.12, 13.82), (11.88, 13.74), (11.85, 13.15),
    ], "recess", segments=140)
    # Trial23: reference video's wide crown ring carries a continuous dense
    # tooth/flute band. Add 56 real thin radiator fins around the carrier.
    for k in range(56):
        theta = TAU * k / 56.0
        _block(p("upper_radiator", "steel"),
               f"upper carrier vertical cooling fin {k+1:02d}", theta, 13.39, 0,
               .14, .095, 13.04, 13.52 + (.055 if k % 4 == 0 else 0.0),
               .034, .030, "steel", .95)
    # Trial26: second-video white clay turret carries broad overlapping
    # armor petals beneath the dense tooth ring. Add 28 thick sloped
    # overlapping cast plates from the crown carrier down/out over the
    # turntable rim, with individual raised centre ribs and fasteners.
    for k in range(28):
        theta = TAU * (k + .5) / 28.0
        pm = "alloy" if k % 4 in (0, 1) else "steel"
        pin = _at(theta, 13.57, 0.0, 13.135)
        pout = _at(theta, 14.88, 0.0, 12.555)
        p("mid_petals", pm).beam(
            f"mid crown armor petal {k+1:02d}", pin, pout, 2.04, pm,
            normal=_radial(theta), depth=.155)
        # Longitudinal centre rib follows the plate slope and stands proud.
        p("mid_petals_bright", "alloy").beam(
            f"mid petal center rib {k+1:02d}",
            _at(theta, 13.58, 0.0, 13.19), _at(theta, 14.79, 0.0, 12.65),
            .19, "alloy", normal=_radial(theta), depth=.12)
        # Two rows of clamp studs near the inner third/outer fourth.
        for rr, zz in ((13.96, 12.985), (14.52, 12.73)):
            for dt in (-.68, .68):
                x, y, z = _at(theta, rr, dt, zz)
                p("mid_petal_bolts", "graphite").cylinder(
                    f"mid petal clamp stud {k+1:02d}", (x, y, z),
                    (x, y, z + .085), .076, "graphite", 6)
    # Trial28: staggered underneath plates show through the gaps of the
    # upper petals, continuing the layered skirt downward like overlapping
    # shingles in the white-clay reference.
    for k in range(28):
        theta = TAU * k / 28.0
        p("mid_petals_under", "steel").beam(
            f"mid crown lower stagger petal {k+1:02d}",
            _at(theta, 13.69, 0.0, 12.99), _at(theta, 15.08, 0.0, 12.195),
            1.38, "steel", normal=_radial(theta), depth=.145)
        p("mid_petals_bright", "alloy").beam(
            f"mid lower petal rib {k+1:02d}",
            _at(theta, 13.76, 0.0, 12.975), _at(theta, 14.95, 0.0, 12.28),
            .14, "alloy", normal=_radial(theta), depth=.11)
        for rr, zz in ((14.08, 12.83), (14.64, 12.50)):
            x, y, z = _at(theta, rr, 0.0, zz)
            p("mid_petal_bolts", "graphite").cylinder(
                f"mid lower petal clamp {k+1:02d}", (x, y, z),
                (x, y, z + .08), .070, "graphite", 6)
    for k in range(28):
        theta = TAU * (k + .5) / 28.0
        heavy = k % 4 == 0
        plain = k == 5
        if plain:
            material, top, hr, ht = "graphite", 13.64, .51, 1.16
        elif heavy:
            material, top, hr, ht = "steel", 13.79, .62, 1.34
        elif k % 4 == 1:
            material, top, hr, ht = "alloy", 13.69, .54, 1.16
        elif k % 4 == 2:
            material, top, hr, ht = "graphite", 13.66, .51, 1.21
        else:
            material, top, hr, ht = "steel", 13.71, .53, 1.10
        pool = p("upper_ring", material)
        _block(pool, f"upper ring drive shoe {k+1:02d}", theta, 12.63, 0,
               hr, ht, 13.49, top, hr * .25, ht * .20, material)
        if plain:
            # Trial08: k=5 alone covers all six quiet-tile flood coordinates
            # seen in v2 attribution; omit only its high-contrast add-ons.
            continue
        if heavy or k % 4 == 2:
            # Vertical cooling/bolt cassettes seated on each heavy shoe.
            for dr in (-.26, 0.0, .26):
                _block(p("upper_ring_bright", "alloy"), f"upper ring bright key {k+1:02d}",
                       theta, 12.63 + dr, 0, .055, ht * .56, top - .025, top + .09,
                       .022, .16, "alloy")
            _block(p("upper_ring_dark", "recess"), f"upper ring socket {k+1:02d}",
                   theta, 12.63 + .03, 0, .31, ht * .41, top + .012, top + .065,
                   .10, .20, "recess")
        else:
            _block(p("upper_ring_warm", "warm"), f"upper ring copper bus {k+1:02d}",
                   theta, 12.63 + .02, 0, .11, ht * .44, top - .02, top + .07,
                   .05, .20, "warm")
        for dt in (-ht * .61, ht * .61):
            x, y, z = _at(theta, 12.63, dt, top - .025)
            p("upper_ring_bolts", "alloy").cylinder(
                f"upper ring drive stud {k+1:02d}", (x, y, z), (x, y, z + .10),
                .078, "alloy", 6)

    # ------------------------------------------------------------------
    # PLAT-C: all seven inter-arm roofs, each with seven real housings,
    # layered caps, vent cassettes, actuators and copper hardline runs.
    # ------------------------------------------------------------------
    roof_meta = {}
    for bay in range(SPOKES):
        if False:
            # Trial12 diagnostic: the front-centre bay-0 roof delivers pixels
            # into several remaining PLAT-B quiet tiles; omit its kit briefly
            # to measure coverage/flood contribution before a finer redesign.
            roof_meta[0] = {}
            continue
        g = _bay_geometry(shape, bay)
        theta = g[0]
        meta = {}
        # Inner main trunnion block, flanked by two heavier service pods.
        z = _roof_block(p("roof_armour", "recess"), f"bay {bay+1} inner trunnion",
                        shape, bay, g, theta, 16.48, 0, .96, 1.52, .72,
                        "recess", .27, .36)
        z = _roof_block(p("roof_armour", "alloy"), f"bay {bay+1} trunnion crown",
                        shape, bay, g, theta, 16.48, 0, .67, 1.08, z + .15,
                        "alloy", .20, .25)
        meta["inner_crown"] = z
        _roof_block(p("roof_armour", "graphite"), f"bay {bay+1} trunnion slot",
                    shape, bay, g, theta, 16.53, 0, .29, .67, z + .09,
                    "graphite", .09, .16)
        for s in (-.40, 0.0, .40):
            _roof_block(p("roof_light", "alloy"), f"bay {bay+1} trunnion fin",
                        shape, bay, g, theta, 16.53 + s, 0, .050, .58, z + .095,
                        "alloy", .017, .09)
        for sign, rel in ((-1, -9.35), (1, 9.35)):
            th = theta + radians(rel)
            zf = _roof_block(p("roof_armour", "graphite"), f"bay {bay+1} inner service pod {sign:+d}",
                             shape, bay, g, th, 16.66, 0, .84, 1.03, .53,
                             "graphite", .23, .25)
            meta[f"inner_{sign}"] = zf
            _roof_block(p("roof_controls", "alloy"), f"bay {bay+1} inner pod lid {sign:+d}",
                        shape, bay, g, th, 16.67, 0, .49, .68, zf + .105,
                        "alloy", .16, .17)
            # Hex service cap and loop/eye on the pod cap.
            for dr, dt in ((-.26, -.40), (.26, .40)):
                x, y, zz = _at(th, 16.68 + dr, dt, zf + .105)
                p("roof_bolts", "alloy").cylinder(
                    f"bay {bay+1} pod crown bolt {sign:+d}", (x, y, zz), (x, y, zz + .095),
                    .076, "alloy", 6)
        # Mid-ring central turbine / heat exchanger housing.
        midmat = "recess"
        zm = _roof_block(p("roof_armour", midmat), f"bay {bay+1} main exchanger",
                         shape, bay, g, theta, 19.05, 0, 1.13, 2.04, .83,
                         midmat, .31, .43)
        meta["mid_top"] = zm
        # Trial30 (ray-guided, corrected camera parametrisation): the large
        # PLAT-C weak wedge first-hits the OUTER radial face of this main
        # exchanger housing. Dress that real visible face with a deep vent
        # cassette, bright vertical heat-sink fins, cross ties, gothic A-brace,
        # copper downcomers and radial bolt heads. All are raised prisms
        # mounted just outside r20.18 bottom / r20.10 top face.
        grille_lo = zm - 2.025
        grille_hi = zm - .18
        _block(p("roof_side_dark", "graphite"),
               f"bay {bay+1} outer face vent cassette graphite backing",
               theta, 20.205, 0, .105, 1.66, grille_lo, grille_hi,
               .048, .16, "graphite", .985)
        for j in range(13):
            tc = -1.44 + j * .24
            # Alternating-height bright alloy and steel fins with dark gaps.
            fm = "alloy" if j % 3 else "steel"
            _block(p("roof_side_fins", fm),
                   f"bay {bay+1} outer face vertical heat-sink fin {j+1:02d}",
                   theta, 20.316, tc, .072, .050, grille_lo + .075,
                   grille_hi - (.12 if j in (2, 9) else .03),
                   .018, .017, fm, .985)
        for j, zz in enumerate((zm - 1.76, zm - .99, zm - .39)):
            tm = "steel" if j != 1 else "alloy"
            _block(p("roof_side_ties", tm),
                   f"bay {bay+1} outer face cross tie {j+1}",
                   theta, 20.345, 0, .066, 1.51, zz - .085, zz + .085,
                   .026, .095, tm, .99)
        # Open triangular load frame above the comb. Two real beams meet at
        # a bolted apex boss, matching the gothic support language of video.
        apex = _at(theta, 20.392, 0.0, zm - .45)
        for sign in (-1, 1):
            foot = _at(theta, 20.392, sign * 1.25, zm - 1.74)
            p("roof_side_brace", "steel").beam(
                f"bay {bay+1} outer face gothic brace {sign:+d}", foot, apex,
                .115, "steel", normal=_radial(theta), depth=.115)
        p("roof_side_bolts", "alloy").cylinder(
            f"bay {bay+1} gothic brace apex pin", _at(theta, 20.39, 0, zm - .45),
            _at(theta, 20.49, 0, zm - .45), .125, "alloy", 10)
        for tc in (-1.46, 1.46):
            for zz in (zm - 1.86, zm - 1.08, zm - .30):
                p("roof_side_bolts", "alloy").cylinder(
                    f"bay {bay+1} vent cassette clamp nut",
                    _at(theta, 20.36, tc, zz), _at(theta, 20.48, tc, zz),
                    .060, "alloy", 6)
        # Twin copper downcomers follow the outer face in front of the fins.
        for sign in (-1, 1):
            tc = sign * 1.23
            zpts = [zm - 1.77, zm - 1.44, zm - .92, zm - .56, zm - .29]
            pts = [_at(theta, 20.405, tc, zz) for zz in zpts]
            for j in range(len(pts) - 1):
                p("roof_side_copper", "warm").cylinder(
                    f"bay {bay+1} outer face copper downcomer {sign:+d} {j}",
                    pts[j], pts[j + 1], .042, "warm", 8)
            for zz in (zpts[0], zpts[-1]):
                p("roof_side_bolts", "alloy").cylinder(
                    f"bay {bay+1} downcomer union {sign:+d}",
                    _at(theta, 20.39, tc, zz), _at(theta, 20.49, tc, zz),
                    .065, "alloy", 8)
        zc = _roof_block(p("roof_recess", "recess"), f"bay {bay+1} exchanger vent bed",
                         shape, bay, g, theta, 19.06, 0, .70, 1.42, zm + .11,
                         "recess", .19, .30)
        # Raised bright louvre bars across dark vent bed; true extrusion.
        for s in (-.54, -.27, 0.0, .27, .54):
            _roof_block(p("roof_slats", "alloy"), f"bay {bay+1} exchanger louvre",
                        shape, bay, g, theta, 19.07 + s, 0, .054, 1.25, zc + .065,
                        "alloy", .023, .20)
        for dr in (-.84, .84):
            for dt in (-1.55, 1.55):
                x, y, zz = _at(theta, 19.05 + dr, dt, zm - .025)
                p("roof_bolts", "alloy").cylinder(
                    f"bay {bay+1} exchanger clamp", (x, y, zz), (x, y, zz + .11),
                    .10, "alloy", 6)
        # Trial32: next reference-led macro pass. Original shows heavy,
        # non-uniform trapezoid cooling cowls around its shoulder machinery,
        # not only circular fins. Build a deep raised cowl around each main
        # exchanger louvre bed: thick tapered front/back lips and side cheeks
        # (all real chamfered prisms), alloy clamp trims, and an outer lip
        # recessed radiator slot with raised bars. Heights vary per bay so
        # the silhouette is deliberately non-uniform rather than a comb ring.
        cowl_h = (1.08, .78, .96, .68, .93, .73, .89)[bay]
        lip_zt = zm + cowl_h
        _block(p("roof_cowl", "steel"),
               f"bay {bay+1} cooling cowl heavy front lip",
               theta, 20.035, 0, .205, 1.76, zm - .075, lip_zt,
               .115, .25, "steel", .80)
        back_zt = zm + cowl_h * .90
        _block(p("roof_cowl", "steel"),
               f"bay {bay+1} cooling cowl raked back lip",
               theta, 18.075, 0, .185, 1.68, zm - .07, back_zt,
               .10, .24, "steel", .81)
        cheek_zts = []
        for sign in (-1, 1):
            cheek_zt = zm + cowl_h * .82
            cheek_zts.append(cheek_zt)
            _block(p("roof_cowl", "steel"),
                   f"bay {bay+1} cooling cowl side cheek {sign:+d}",
                   theta, 19.08, sign * 1.64, .86, .205, zm - .07, cheek_zt,
                   .20, .075, "steel", .82)
            # Raised alloy clamp strip along cheek crown.
            _block(p("roof_cowl_trim", "alloy"),
                   f"bay {bay+1} cooling cowl cheek alloy trim {sign:+d}",
                   theta, 19.08, sign * 1.64, .73, .155,
                   cheek_zt - .07, cheek_zt + .092,
                   .155, .058, "alloy", .91)
            # Three dark vent pockets down outside of each cheek (real inset).
            for j, dt in enumerate((-.42, 0.0, .42)):
                _block(p("roof_cowl_dark", "graphite"),
                       f"bay {bay+1} cooling cowl cheek vent pocket {sign:+d} {j+1}",
                       theta, 19.922 - .052 * j, sign * 1.64 + dt,
                       .052, .246, zm + .20 + .04 * j, zm + .52 + .04 * j,
                       .018, .055, "graphite", .93)
        # Bright cap across the outer lip and a matching inset back stiffener.
        _block(p("roof_cowl_trim", "alloy"),
               f"bay {bay+1} cooling cowl front alloy crest",
               theta, 20.085, 0, .142, 1.59, lip_zt - .065, lip_zt + .095,
               .06, .20, "alloy", .88)
        _block(p("roof_cowl_trim", "steel"),
               f"bay {bay+1} cooling cowl back alloy stiffener",
               theta, 18.035, 0, .105, 1.54, back_zt - .065, back_zt + .075,
               .045, .17, "alloy", .90)
        # Recessed intake slot on the outward face of the front lip, with
        # eleven raised alloy/steel bars and bolted cheeks at both ends.
        slot_lo, slot_hi = zm + .105, lip_zt - .235
        _block(p("roof_cowl_dark", "graphite"),
               f"bay {bay+1} cooling cowl front lip deep intake slot",
               theta, 20.244, 0, .050, 1.47, slot_lo, slot_hi,
               .022, .15, "graphite", .995)
        for j in range(11):
            tc = -1.25 + j * .25
            bm = "alloy" if j % 3 else "steel"
            _block(p("roof_cowl_bars", bm),
                   f"bay {bay+1} cooling cowl front lip intake bar {j+1:02d}",
                   theta, 20.293, tc, .035, .041, slot_lo + .047,
                   slot_hi - (.055 if j in (2, 8) else .018),
                   .010, .013, bm, .975)
        for tc in (-1.40, 1.40):
            for zz in (slot_lo + .04, slot_hi - .045):
                p("roof_cowl_bolts", "alloy").cylinder(
                    f"bay {bay+1} cooling cowl lip clamp",
                    _at(theta, 20.258, tc, zz), _at(theta, 20.365, tc, zz),
                    .058, "alloy", 6)
        # Trial33: heavy flying buttress frames transfer the new tall cowls
        # onto the roof flanks, echoing the reference's large diagonal
        # gothic trusses. Each side gets a thick steel strut from a radial
        # yoke pin high on the cowl to a graphite/ alloy anchor shoe on the
        # sloping deck below, plus a secondary cross-tie to the other side.
        for sign in (-1, 1):
            rel_foot = sign * 7.35
            thf = theta + radians(rel_foot)
            rf = 20.38
            zf = _surface_z(shape, bay, g, thf, rf)
            foot = _at(thf, rf, 0.0, zf + .26)
            apex = _at(theta, 20.155, sign * 1.12, lip_zt + .085)
            p("roof_fly_brace", "steel").beam(
                f"bay {bay+1} cooling cowl flying buttress {sign:+d}",
                apex, foot, .18, "steel",
                normal=(cos(theta + radians(rel_foot * .45)),
                        sin(theta + radians(rel_foot * .45)), 0.0),
                depth=.155)
            # Steel/graphite anchor sole follows the actual roof at the foot.
            _block(p("roof_fly_shoe", "graphite"),
                   f"bay {bay+1} flying buttress graphite anchor sole {sign:+d}",
                   thf, rf, 0.0, .40, .43, zf - .095, zf + .285,
                   .12, .15, "graphite", .84)
            _block(p("roof_fly_shoe_trim", "alloy"),
                   f"bay {bay+1} flying buttress anchor alloy saddle {sign:+d}",
                   thf, rf, 0.0, .27, .31, zf + .26, zf + .41,
                   .08, .10, "alloy", .88)
            pin_out = _at(theta, 20.35, sign * 1.12, lip_zt + .085)
            pin_in = _at(theta, 19.98, sign * 1.12, lip_zt + .085)
            p("roof_fly_pin", "alloy").cylinder(
                f"bay {bay+1} flying buttress apex yoke pin {sign:+d}",
                pin_in, pin_out, .115, "alloy", 10)
            # Flat graphite gusset cheek just outside the cowl wall.
            g0 = _at(theta, 20.245, sign * 1.19, lip_zt - .50)
            g1 = _at(theta, 20.245, sign * 1.19, lip_zt - .10)
            p("roof_fly_gusset", "graphite").beam(
                f"bay {bay+1} flying buttress graphite gusset {sign:+d}",
                g0, g1, .21, "graphite", normal=_radial(theta), depth=.13)
            for zz in (lip_zt - .41, lip_zt - .19):
                p("roof_fly_pin", "alloy").cylinder(
                    f"bay {bay+1} flying buttress gusset clamp {sign:+d}",
                    _at(theta, 20.30, sign * 1.19, zz),
                    _at(theta, 20.425, sign * 1.19, zz), .057, "alloy", 6)
        # Trial34: thick service pipe bundles from each cowl flank down the
        # actual sloping roof toward the rim. Two substantial steel/graphite
        # pressure pipes and one smaller warm copper return share bolted
        # saddles; elbows bend over the real roof, not free-floating lines.
        def _deck_pt(r, tc, lift):
            xx, yy, _ = _at(theta, r, tc, 0.0)
            zz0 = _surface_z(shape, bay, g, atan2(yy, xx), hypot(xx, yy))
            return (xx, yy, zz0 + lift)

        for sign in (-1, 1):
            for pipe_no, (dt, rad, pm) in enumerate(((-.115, .105, "steel"),
                                                      (.115, .105, "graphite"),
                                                      (.265, .055, "warm"))):
                tc0 = sign * (1.98 + dt)
                pts = [_at(theta, 20.085, tc0, lip_zt - .47 - pipe_no * .045),
                       _at(theta, 20.31, tc0 + sign * .04, zm - .60 - pipe_no * .04),
                       _deck_pt(20.74, tc0 + sign * .055, .15 + rad),
                       _deck_pt(21.36, tc0 + sign * .13, .16 + rad),
                       _deck_pt(21.86, tc0 + sign * .20, .18 + rad)]
                for j in range(len(pts) - 1):
                    p("roof_pipe_bundle", pm).cylinder(
                        f"bay {bay+1} shoulder pipe bundle {sign:+d} line{pipe_no+1} seg{j+1}",
                        pts[j], pts[j + 1], rad, pm, 12 if pipe_no < 2 else 8)
                # Alloy saddle collars around the two roof-bound elbows and
                # the roof manifold foot.
                for j in (2, 3):
                    a, b = pts[j], pts[j + 1]
                    k0 = [a[i] + (b[i] - a[i]) * .07 for i in range(3)]
                    k1 = [a[i] + (b[i] - a[i]) * .19 for i in range(3)]
                    k2 = [a[i] + (b[i] - a[i]) * .79 for i in range(3)]
                    k3 = [a[i] + (b[i] - a[i]) * .93 for i in range(3)]
                    for kk, (u, v) in enumerate(((k0, k1), (k2, k3))):
                        p("roof_pipe_clamps", "alloy").cylinder(
                            f"bay {bay+1} shoulder pipe bundle clamp {sign:+d} line{pipe_no+1} {j}-{kk}",
                            u, v, rad + .043, "alloy", 12 if pipe_no < 2 else 8)
                # Copper line uses warm steel glands instead of graphite look.
                if pipe_no == 2:
                    p("roof_pipe_clamps", "graphite").cylinder(
                        f"bay {bay+1} copper return bulkhead gland {sign:+d}",
                        _at(theta, 20.085, tc0, lip_zt - .56),
                        _at(theta, 20.085, tc0, lip_zt - .43), .078, "graphite", 10)
        # Two flanking horizontal-piston service units with end glands.
        for sign, rel in ((-1, -11.15), (1, 11.15)):
            th = theta + radians(rel)
            zf = _roof_block(p("roof_armour", "steel"), f"bay {bay+1} actuator saddle {sign:+d}",
                             shape, bay, g, th, 19.12, 0, .88, 1.50, .36,
                             "steel", .22, .27)
            meta[f"mid_{sign}"] = zf
            # Cylinder along tangent. Endpoints are above the sloping saddle.
            zc0 = zf + .43
            p0 = _at(th, 19.12, -1.38, zc0 - .11)
            q0 = _at(th, 19.12, 1.38, zc0 + .11)
            p("roof_cylinders", "graphite").cylinder(
                f"bay {bay+1} service piston {sign:+d}", p0, q0, .265, "graphite", 14)
            for dt, label in ((-1.45, "outer"), (1.45, "inner")):
                center_t = dt * .93
                center_z = zc0 + center_t * .0797
                a = _at(th, 19.12, center_t - .095, center_z - .0076)
                b = _at(th, 19.12, center_t + .095, center_z + .0076)
                p("roof_glands", "alloy").cylinder(
                    f"bay {bay+1} piston gland {label} {sign:+d}", a, b, .31, "alloy", 14)
            # copper bypass line looping from piston end to next exchanger.
            path = [_at(th, 18.05, sign * .58, _surface_z(shape, bay, g, th, 18.05) + .27),
                    _at(theta + radians(rel * .7), 18.22, sign * .62, zc0 + .14),
                    _at(theta + radians(rel * .35), 18.48, sign * .34, zm + .34),
                    _at(theta, 18.72, sign * .18, zm + .37)]
            for j in range(len(path) - 1):
                p("roof_copper", "warm").cylinder(
                    f"bay {bay+1} copper bypass {sign:+d} {j}", path[j], path[j+1],
                    .105 if j == 0 else .092, "warm", 8)
            for point in (path[0], path[-1]):
                p("roof_glands", "alloy").cylinder(
                    f"bay {bay+1} bypass union {sign:+d}", point,
                    (point[0], point[1], point[2] + .075), .155, "alloy", 10)
        # Outer lip compressor/intake shoes. These sit just inside the roof
        # edge, strengthening the front rim instead of floating past it.
        zo = _roof_block(p("roof_armour", "recess"), f"bay {bay+1} rim compressor",
                         shape, bay, g, theta, 21.02, 0, .78, 1.61, .62,
                         "recess", .24, .33)
        meta["outer_top"] = zo
        # Trial31: corrected first-hit rays show the lower PLAT-C wedge is
        # the outer radial face of this rim compressor at r~21.8. Add a
        # second, smaller high-density intake grille across its full width.
        _block(p("rim_face_dark", "graphite"),
               f"bay {bay+1} rim compressor outer-face intake graphite bed",
               theta, 21.795, 0, .098, 1.38, zo - .745, zo - .055,
               .045, .135, "graphite", .985)
        for j in range(17):
            tc = -1.28 + j * .16
            fm = "alloy" if j % 3 else "steel"
            _block(p("rim_face_fins", fm),
                   f"bay {bay+1} rim compressor outer-face intake fin {j+1:02d}",
                   theta, 21.868, tc, .068, .040, zo - .70,
                   zo - (.13 if j in (4, 11) else .095), .018, .014,
                   fm, .985)
        for j, zz in enumerate((zo - .57, zo - .22)):
            tm = "steel" if j == 0 else "alloy"
            _block(p("rim_face_ties", tm),
                   f"bay {bay+1} rim compressor outer-face intake cross bar {j+1}",
                   theta, 21.905, 0, .059, 1.29, zz - .060, zz + .060,
                   .022, .07, tm, .992)
        for tc in (-1.29, 1.29):
            for zz in (zo - .69, zo - .12):
                p("rim_face_bolts", "alloy").cylinder(
                    f"bay {bay+1} rim intake grille clamp",
                    _at(theta, 21.835, tc, zz), _at(theta, 21.968, tc, zz),
                    .055, "alloy", 6)
        # One copper feed hose loops over the upper fins into a small union.
        rp = [_at(theta, 21.94, -.99, zo - .12),
              _at(theta, 21.965, -.69, zo - .21),
              _at(theta, 21.965, -.44, zo - .34),
              _at(theta, 21.955, -.47, zo - .50)]
        for j in range(len(rp) - 1):
            p("rim_face_copper", "warm").cylinder(
                f"bay {bay+1} rim compressor face copper feed {j+1}",
                rp[j], rp[j + 1], .037, "warm", 8)
        p("rim_face_bolts", "alloy").cylinder(
            f"bay {bay+1} rim compressor face copper union",
            _at(theta, 21.92, -.47, zo - .51), _at(theta, 22.02, -.47, zo - .51),
            .065, "alloy", 8)
        zcap = _roof_block(p("roof_armour", "alloy"), f"bay {bay+1} compressor alloy cap",
                           shape, bay, g, theta, 21.03, .03, .50, 1.13, zo + .11,
                           "alloy", .15, .24)
        _roof_block(p("roof_dark", "graphite"), f"bay {bay+1} compressor intake slot",
                    shape, bay, g, theta, 21.02, 0, .17, .57, zcap + .055,
                    "graphite", .060, .12)
        for sign, rel in ((-1, -8.0), (1, 8.0)):
            th = theta + radians(rel)
            zf = _roof_block(p("roof_armour", "steel"), f"bay {bay+1} outer shoulder block {sign:+d}",
                             shape, bay, g, th, 21.00, 0, .72, 1.06, .34,
                             "steel", .20, .23)
            # Trial35: first-hit rays of remaining red C/B tiles land on the
            # outer radial faces of these flanking shoulder blocks. Fit each
            # with a graphite cooling cavity, ten raised alloy/steel vertical
            # heat-exchange fins, two horizontal tie frames, radial clamps and
            # a copper jumper, making the angular shoulder a genuine assembly.
            _block(p("shoulder_out_dark", "graphite"),
                   f"bay {bay+1} outer shoulder face graphite cooling cavity {sign:+d}",
                   th, 21.73, 0, .080, .88, zf - .72, zf - .075,
                   .038, .09, "graphite", .985)
            for j in range(10):
                tc = -.765 + j * .17
                fm = "alloy" if j % 3 else "steel"
                _block(p("shoulder_out_fins", fm),
                       f"bay {bay+1} outer shoulder face raised fin {sign:+d} {j+1:02d}",
                       th, 21.803, tc, .055, .043, zf - .675,
                       zf - (.105 if j in (2, 7) else .075),
                       .014, .014, fm, .98)
            for j, zz in enumerate((zf - .55, zf - .245)):
                tm = "steel" if j == 0 else "alloy"
                _block(p("shoulder_out_ties", tm),
                       f"bay {bay+1} outer shoulder face tie frame {sign:+d} {j+1}",
                       th, 21.838, 0, .054, .80, zz - .060, zz + .060,
                       .021, .065, tm, .99)
            for tc in (-.82, .82):
                for zz in (zf - .66, zf - .115):
                    p("shoulder_out_bolts", "alloy").cylinder(
                        f"bay {bay+1} outer shoulder face clamp {sign:+d}",
                        _at(th, 21.80, tc, zz), _at(th, 21.925, tc, zz),
                        .056, "alloy", 6)
            pp = [_at(th, 21.88, -.88, zf - .095),
                  _at(th, 21.89, -.83, zf - .23),
                  _at(th, 21.875, -.68, zf - .34),
                  _at(th, 21.845, -.51, zf - .42)]
            for j in range(len(pp) - 1):
                p("shoulder_out_copper", "warm").cylinder(
                    f"bay {bay+1} outer shoulder copper jumper {sign:+d} {j+1}",
                    pp[j], pp[j + 1], .034, "warm", 8)
            p("shoulder_out_bolts", "alloy").cylinder(
                f"bay {bay+1} outer shoulder copper jumper union {sign:+d}",
                _at(th, 21.81, -.51, zf - .43),
                _at(th, 21.91, -.51, zf - .43), .061, "alloy", 8)
            _roof_block(p("roof_controls", "alloy"), f"bay {bay+1} outer shoulder gel {sign:+d}",
                        shape, bay, g, th, 21.00, 0, .40, .67, zf + .095,
                        "alloy", .12, .15)
        # Trial21 outer-wing terraces: the 720p white model shows the stepped
        # platform continuing all the way into the arm flanks, not stopping at
        # the inner ring.  Five paired radial ribs per bay follow the fitted
        # roof boundary toward both arms, each a real layered steel/graphite
        # block with an alloy arrestor cover.
        outer_at = g[3]
        for sign in (-1, 1):
            for q, frac in enumerate((.55, .67, .78, .88, .96)):
                rel = sign * frac * pi / SPOKES
                th = theta + rel
                r_edge = outer_at(rel) * .981
                rc = r_edge - .68
                if rc < 21.65:
                    continue
                wt = .66 if q < 4 else .56
                zf = _roof_block(p("roof_armour", "steel"),
                                 f"bay {bay+1} outer flank terrace {sign:+d} {q}",
                                 shape, bay, g, th, rc, 0, .55, wt, .42 + .04 * (q % 2),
                                 "steel", .16, .16)
                zc = _roof_block(p("roof_controls", "alloy"),
                                 f"bay {bay+1} flank terrace arrestor {sign:+d} {q}",
                                 shape, bay, g, th, rc + .08, 0, .34, wt * .58,
                                 zf + .095, "alloy", .10, .10)
                if q in (0, 2, 4):
                    _roof_block(p("roof_dark", "graphite"),
                                f"bay {bay+1} flank terrace slot {sign:+d} {q}",
                                shape, bay, g, th, rc - .10, 0, .12, wt * .31,
                                zc + .045, "graphite", .045, .07)
        roof_meta[bay] = meta

    # ------------------------------------------------------------------
    # PLAT-D: hanging underside structure in the near-tower bays.  A sloped
    # main keel actually follows the fitted underside; transverse frames,
    # bolted sole plates, actuator rods and copper return lines hang from it.
    # ------------------------------------------------------------------
    for bay in range(SPOKES):
        g = _bay_geometry(shape, bay)
        theta = g[0]
        r0, r1 = 14.15, 20.65
        p0 = _at(theta, r0, 0, _underside_z(shape, bay, g, theta, r0) - .30)
        p1 = _at(theta, r1, 0, _underside_z(shape, bay, g, theta, r1) - .30)
        p("under_girders", "steel").beam(
            f"bay {bay+1} sloped underside main keel", p0, p1, 1.05,
            "steel", normal=_radial(theta), depth=.54)
        # Three transverse ribs span beneath the bay roof.
        for r, half in ((15.25, 1.22), (17.25, 1.66), (19.25, 1.88)):
            za = _underside_z(shape, bay, g, theta, r) - .42
            a = _at(theta, r, -half, za)
            b = _at(theta, r, half, za)
            p("under_ribs", "steel").beam(f"bay {bay+1} underside cross rib {r}",
                                         a, b, .32, "steel", depth=.32)
            for s, mat in ((-half * .72, "alloy"), (half * .72, "alloy")):
                x, y, z = _at(theta, r, s, za)
                p("under_rib_bolts", mat).cylinder(
                    f"bay {bay+1} cross-rib boss", (x, y, z - .10), (x, y, z + .10),
                    .16, mat, 8)
        # Three armoured sole plates on the underside of the main keel.
        for r in (15.55, 17.40, 19.35):
            x, y, z = _at(theta, r, 0, _underside_z(shape, bay, g, theta, r) - .615)
            _block(p("under_plates", "alloy"), f"bay {bay+1} underside sole shoe {r}",
                   theta, r, 0, .53, .78, z - .13, z + .105, .16, .20, "alloy")
            for s in (-.42, .42):
                xb, yb, zb = _at(theta, r, s, z + .09)
                p("under_bolts", "steel").cylinder(
                    f"bay {bay+1} sole hex", (xb, yb, zb), (xb, yb, zb + .085),
                    .08, "steel", 6)
        # Twin cylindrical tie rods below the two flanks, plus copper return.
        for sign, rel in ((-1, -5.55), (1, 5.55)):
            th = theta + radians(rel)
            pths = []
            for rr in (14.72, 16.4, 18.1, 19.9):
                pths.append(_at(th, rr, 0, _underside_z(shape, bay, g, th, rr) - .47))
            for j in range(len(pths) - 1):
                p("under_tie_rods", "graphite").cylinder(
                    f"bay {bay+1} underside tie rod {sign:+d} {j}",
                    pths[j], pths[j+1], .155, "graphite", 10)
            for j in (0, 2):
                pt = pths[j]
                p("under_glands", "alloy").cylinder(
                    f"bay {bay+1} tie rod gland {sign:+d} {j}", pt,
                    (pt[0], pt[1], pt[2] + .105), .215, "alloy", 10)
            # A second, smaller copper return just inboard of the tie rod.
            th2 = theta + radians(rel * .56)
            cp = [_at(th2, rr, 0, _underside_z(shape, bay, g, th2, rr) - .35)
                  for rr in (14.55, 17.0, 19.8)]
            for j in range(len(cp) - 1):
                p("under_copper", "warm").cylinder(
                    f"bay {bay+1} underside copper return {sign:+d} {j}",
                    cp[j], cp[j+1], .105, "warm", 10)
            for j in (0, 2):
                pt = cp[j]
                p("under_glands", "alloy").cylinder(
                    f"bay {bay+1} copper compression union {sign:+d} {j}", pt,
                    (pt[0], pt[1], pt[2] - .075), .165, "alloy", 10)
        # Vertical drop hangers under the keel: visible mechanical teeth.
        for r, drop in ((15.1, .58), (16.9, .45), (18.6, .52), (20.15, .38)):
            x, y, z = _at(theta, r, 0, _underside_z(shape, bay, g, theta, r) - .52)
            _block(p("under_hangers", "graphite"), f"bay {bay+1} drop hanger {r}",
                   theta, r, 0, .24, .32, z - drop, z + .03, .08, .08, "graphite", .96)
            # Alloy clevis pin through the lower hanger.
            p("under_pins", "alloy").cylinder(
                f"bay {bay+1} hanger clevis pin {r}",
                _at(theta, r, -.42, z - drop * .58),
                _at(theta, r, .42, z - drop * .58), .085, "alloy", 10)
        # Suspended coffer plates cover the fitted underside near the root:
        # alternating dark pockets and bright armored ribs are real slabs.
        for ir, r in enumerate((15.75, 17.70, 19.55)):
            for ia, rel in enumerate((-4.1, 0.0, 4.1)):
                th = theta + radians(rel)
                levels = []
                for dr, dt in _outline(.70, .59, .17, .16):
                    x, y, _ = _at(th, r + dr, dt, 0.0)
                    levels.append(_underside_z(shape, bay, g, atan2(y, x), hypot(x, y)))
                topz = max(levels) + .052
                depth = (.24, .29, .25)[ir]
                if (ir + ia) % 3 == 0:
                    mat = "steel"
                elif (ir + ia) % 3 == 1:
                    mat = "recess"
                else:
                    mat = "graphite"
                _block(p("under_coffers", mat), f"bay {bay+1} underside coffer {ir}-{ia}",
                       th, r, 0, .70, .59, topz - depth, topz, .17, .16, mat, .94)
                if (ir + ia) % 3 == 0:
                    _block(p("under_coffer_caps", "alloy"),
                           f"bay {bay+1} underside coffer key {ir}-{ia}",
                           th, r, 0, .43, .35, topz - depth - .064,
                           topz - depth + .005, .11, .10, "alloy", .95)

    labels = {
        "turntable": ("Platform • turntable graded cast shoes", "tooling"),
        "turntable_underflange": ("Platform • turntable retaining flange", "steel"),
        "alloy": ("Platform • turntable alloy crown caps", "alloy"),
        "steel": ("Platform • turntable steel crown caps", "steel"),
        "upper_ring": ("Platform • crown-seat drive shoes", "tooling"),
        "upper_ring_bright": ("Platform • crown-seat alloy keys", "alloy"),
        "upper_ring_dark": ("Platform • crown-seat recessed sockets", "recess"),
        "upper_ring_warm": ("Platform • crown-seat copper buses", "warm"),
        "upper_ring_bolts": ("Platform • crown-seat drive studs", "alloy"),
        "upper_radiator": ("Platform • crown-seat continuous cooling fin band", "steel"),
        "lower_radiator": ("Platform • lower turret radial cooling buttress band", "tooling"),
        "mid_petals": ("Platform • overlapping crown armor petals", "tooling"),
        "mid_petals_under": ("Platform • staggered lower crown armor petals", "steel"),
        "mid_petals_bright": ("Platform • crown armor petal raised ribs", "alloy"),
        "mid_petal_bolts": ("Platform • crown armor petal clamp studs", "graphite"),
        "crown_buttress": ("Platform • gothic crown-seat lean braces", "steel"),
        "crown_buttress_foot": ("Platform • gothic brace foot gussets", "graphite"),
        "crown_buttress_cap": ("Platform • gothic brace apex alloy shoes", "alloy"),
        "alloy_bolts": ("Platform • turntable alloy hex studs", "alloy"),
        "alloy_slats": ("Platform • turntable port alloy slats", "alloy"),
        "alloy_bars": ("Platform • turntable sliding lock bars", "alloy"),
        "graphite_ports": ("Platform • turntable dark port inserts", "graphite"),
        "roof_armour": ("Platform • bay roof armour housings", "tooling"),
        "roof_controls": ("Platform • bay roof alloy crown covers", "alloy"),
        "roof_dark": ("Platform • bay roof nestled graphite vent beds", "graphite"),
        "roof_recess": ("Platform • bay roof deep recessed exchanger beds", "recess"),
        "roof_slats": ("Platform • bay roof exchanger louvre fins", "alloy"),
        "roof_bolts": ("Platform • bay roof hex clamp batches", "alloy"),
        "roof_cylinders": ("Platform • bay roof service piston bodies", "graphite"),
        "roof_glands": ("Platform • bay roof glands and unions", "alloy"),
        "roof_copper": ("Platform • bay roof copper bypass runs", "warm"),
        "roof_light": ("Platform • bay roof trunnion pin fins", "alloy"),
        "roof_side_dark": ("Platform • bay housing outer-face vent cassette backing", "graphite"),
        "roof_side_fins": ("Platform • bay housing outer-face vertical heat-sink fins", "tooling"),
        "roof_side_ties": ("Platform • bay housing outer-face vent cassette cross ties", "tooling"),
        "roof_side_brace": ("Platform • bay housing outer-face gothic load braces", "steel"),
        "roof_side_bolts": ("Platform • bay housing outer-face clamps and apex pins", "alloy"),
        "roof_side_copper": ("Platform • bay housing outer-face copper downcomers", "warm"),
        "roof_cowl": ("Platform • non-uniform cast trapezoid cooling cowls", "steel"),
        "roof_cowl_trim": ("Platform • cooling cowl alloy crown trims", "tooling"),
        "roof_cowl_dark": ("Platform • cooling cowl real graphite vent pockets/slots", "graphite"),
        "roof_cowl_bars": ("Platform • cooling cowl front-lip raised intake bars", "tooling"),
        "roof_cowl_bolts": ("Platform • cooling cowl lip clamp studs", "alloy"),
        "roof_fly_brace": ("Platform • cooling cowl heavy flying buttress struts", "steel"),
        "roof_fly_shoe": ("Platform • flying buttress graphite deck anchor soles", "graphite"),
        "roof_fly_shoe_trim": ("Platform • flying buttress alloy anchor saddles", "alloy"),
        "roof_fly_pin": ("Platform • flying buttress yoke pins and clamps", "alloy"),
        "roof_fly_gusset": ("Platform • flying buttress graphite gusset cheeks", "graphite"),
        "roof_pipe_bundle": ("Platform • heavy shoulder pipe bundles", "tooling"),
        "roof_pipe_clamps": ("Platform • pipe bundle elbows/glands/collars", "tooling"),
        "shoulder_out_dark": ("Platform • outer shoulder face graphite cooling cavities", "graphite"),
        "shoulder_out_fins": ("Platform • outer shoulder face raised cooling fins", "tooling"),
        "shoulder_out_ties": ("Platform • outer shoulder face tie frames", "tooling"),
        "shoulder_out_bolts": ("Platform • outer shoulder face clamps/unions", "alloy"),
        "shoulder_out_copper": ("Platform • outer shoulder face copper jumpers", "warm"),
        "rim_face_dark": ("Platform • rim compressor outer-face intake graphite bed", "graphite"),
        "rim_face_fins": ("Platform • rim compressor outer-face intake heat fins", "tooling"),
        "rim_face_ties": ("Platform • rim compressor outer-face intake cross bars", "tooling"),
        "rim_face_bolts": ("Platform • rim compressor outer-face intake clamps", "alloy"),
        "rim_face_copper": ("Platform • rim compressor outer-face copper feed lines", "warm"),
        "under_girders": ("Platform • underside sloped keel girders", "steel"),
        "under_ribs": ("Platform • underside transverse ribs", "steel"),
        "under_rib_bolts": ("Platform • underside cross-rib bosses", "alloy"),
        "under_plates": ("Platform • underside alloy sole shoes", "alloy"),
        "under_bolts": ("Platform • underside sole hex caps", "steel"),
        "under_tie_rods": ("Platform • underside graphite tie rods", "graphite"),
        "under_glands": ("Platform • underside rod glands and unions", "alloy"),
        "under_copper": ("Platform • underside copper return lines", "warm"),
        "under_hangers": ("Platform • underside drop hangers", "graphite"),
        "under_pins": ("Platform • underside clevis pins", "alloy"),
        "under_coffers": ("Platform • underside coffer plates", "tooling"),
        "under_coffer_caps": ("Platform • underside coffer alloy keys", "alloy"),
    }
    for (category, material), temp in sorted(pools.items()):
        base_name, palette = labels[category]
        final_mat = material if category == "turntable" and material in (
            "alloy", "steel", "ceramic", "graphite") else palette if palette != "tooling" else material
        name = base_name if category != "turntable" else f"Platform • turntable {material} shoes"
        _merge_temporary(temp, builder, name, final_mat)
    builder.group = previous_group
