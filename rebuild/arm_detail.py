"""Reference-driven mechanical detail kits for the seven radial arms.

The kits sit on the already-fitted arm envelope.  They add real thickness,
recesses, cooling fins, lock rods, service boxes and fasteners; they do not
change the silhouette-defining deck, sole and structural spine.
"""

from math import cos, pi, sin
import math

import numpy as np

from geometry import arm_angle_at, arm_floor, arm_height, arm_stations


def _at(angle, radial, tangent, height):
    return (
        cos(angle) * radial - sin(angle) * tangent,
        sin(angle) * radial + cos(angle) * tangent,
        height,
    )


def _halfwidth(shape, arm, radius):
    stations, widths = arm_stations(shape, arm)
    return float(np.interp(radius, stations, widths))


def _deck_point(shape, arm, radius, tangent, relief=0.0):
    heading = arm_angle_at(shape, arm, radius)
    return _at(heading, radius, tangent, arm_height(radius, shape, arm) + relief)


def _chamfer_plate(builder, shape, arm, label, radial_center, tangent_center,
                   radial_half, tangent_half, corner_r, corner_t, taper,
                   relief, thickness, material, group="engine"):
    """A real chamfered, tapered slab conforming to the curved arm deck."""
    u = [(-1 + corner_r, -1), (1 - corner_r, -1), (1, -1 + corner_t),
         (1, 1 - corner_t), (1 - corner_r, 1), (-1 + corner_r, 1),
         (-1, 1 - corner_t), (-1, -1 + corner_t)]
    previous_group = builder.group
    builder.group = group
    loops = []
    for z_offset in (relief, relief + thickness):
        loop = []
        for nu, nv in u:
            radius = radial_center + nu * radial_half
            tangent = tangent_center + nv * tangent_half * (1 + taper * nu)
            loop.append(_deck_point(shape, arm, radius, tangent, z_offset))
        loops.append(loop)
    builder.loft(label, loops, material)
    builder.group = previous_group


def _panel_box(builder, shape, arm, label, radial_center, tangent_center,
               radial_half, tangent_half, relief, thickness, material):
    """Rectangular riser/bed with its top and bottom following deck slope."""
    previous_group = builder.group
    builder.group = "engine"
    loops = []
    for z_offset in (relief, relief + thickness):
        loop = []
        for dr, dt in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            loop.append(_deck_point(shape, arm, radial_center + dr * radial_half,
                                    tangent_center + dt * tangent_half, z_offset))
        loops.append(loop)
    builder.loft(label, loops, material)
    builder.group = previous_group


class _Batch:
    """Accumulate small fasteners into one mesh per arm/material."""

    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []

    def cylinder(self, p, q, radius, segments=6):
        p, q = np.asarray(p, float), np.asarray(q, float)
        axis = q - p
        axis /= np.linalg.norm(axis)
        normal = np.array([0., 0., 1.]) if abs(axis[2]) < .9 else np.array([0., 1., 0.])
        u = np.cross(axis, normal)
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        start = len(self.vertices)
        for origin in (p, q):
            for i in range(segments):
                self.vertices.append(tuple(origin + radius * (cos(2 * pi * i / segments) * u + sin(2 * pi * i / segments) * v)))
        self.faces.append(tuple(reversed(range(start, start + segments))))
        self.faces.append(tuple(range(start + segments, start + 2 * segments)))
        for i in range(segments):
            j = (i + 1) % segments
            self.faces.append((start + i, start + j, start + segments + j, start + segments + i))

    def loft(self, loops, cap=True):
        width = len(loops[0])
        start = len(self.vertices)
        self.vertices.extend(tuple(point) for loop in loops for point in loop)
        if cap:
            self.faces.append(tuple(reversed(range(start, start + width))))
            self.faces.append(tuple(range(start + (len(loops) - 1) * width, start + len(loops) * width)))
        for section in range(len(loops) - 1):
            for col in range(width):
                i = start + section * width + col
                j = start + section * width + (col + 1) % width
                self.faces.append((i, j, j + width, i + width))

    def flush(self, builder, material):
        if self.vertices:
            previous_group = builder.group
            builder.group = "engine"
            builder.mesh(self.name, self.vertices, self.faces, material)
            builder.group = previous_group


def arm_deck_kit(builder, shape):
    """M01: layered armour, vent cassettes, transverse locks and service boxes."""
    deck_drop_envelope = 0.66  # same fitted shell constant as geometry.build
    start = shape["inner_r"]
    for arm in range(7):
        title = f"Arm {arm+1:02d}"
        stations, _widths = arm_stations(shape, arm)
        tip = float(stations[-1])
        span = tip - start
        bolt_batch = _Batch(f"{title} • deck fastener batch")
        # Eight existing radial service bays, two side lanes and one centre
        # lane per arm.  Odd bays carry vent cassettes on alternating sides;
        # even bays carry service junction blocks on the other alternation.
        vent_specs = {1: 1, 3: -1, 5: 1, 7: -1}
        box_specs = {0: -1, 2: 1, 4: -1, 6: 1}
        for bay in range(8):
            radial_center = start + span * (0.161 + bay * 0.098)
            radial_half = span * 0.036
            half = _halfwidth(shape, arm, radial_center)
            phase = (bay * 2 + arm) % 4
            thickness = (0.115, 0.145, 0.125, 0.160)[phase]
            material = "steel" if phase == 1 else "alloy"
            taper = (-0.045, -0.085, -0.06, -0.10)[phase]
            corner_r = (0.27, 0.32, 0.24, 0.35)[phase]
            corner_t = (0.32, 0.28, 0.36, 0.24)[phase]
            for side in (-1, 1):
                tangent_center = side * 0.435 * half
                tangent_half = (0.244 + 0.006 * ((bay + arm) % 3)) * half
                # Dark sub-frame bed leaves a narrow shadow reveal around each
                # raised armour tile.
                _chamfer_plate(
                    builder, shape, arm,
                    f"{title} • deck {bay+1:02d} {'L' if side < 0 else 'R'} recess bed",
                    radial_center, tangent_center, radial_half + .085,
                    tangent_half + .09, .18, .20, taper,
                    .006, .055, "graphite"
                )
                _chamfer_plate(
                    builder, shape, arm,
                    f"{title} • deck {bay+1:02d} {'L' if side < 0 else 'R'} armour tile",
                    radial_center, tangent_center, radial_half,
                    tangent_half, corner_r, corner_t, taper,
                    .022, thickness, material
                )
                top = .022 + thickness
                # Four visible fasteners per large tile, merged into one mesh
                # per arm later.  Positions follow the tapered tile outline.
                for nu, nv in ((-.60, -.55), (.60, -.55), (-.60, .55), (.60, .55)):
                    radius = radial_center + nu * radial_half
                    tangent = tangent_center + nv * tangent_half * (1 + taper * nu)
                    p = _deck_point(shape, arm, radius, tangent, top - .012)
                    q = _deck_point(shape, arm, radius, tangent, top + .065)
                    bolt_batch.cylinder(p, q, .080, 6)
                # Raised radiator cassette: dark recess, alloy frame and
                # individual longitudinal fins.  Only one side per odd bay.
                if bay in vent_specs and side == vent_specs[bay]:
                    _arm_vent(builder, shape, arm, title, bay, side, radial_center, half, span)
                # Service distribution box on an even bay: thick chamfered
                # block, inset lid and a short gland/hose elbow.
                if bay in box_specs and side == box_specs[bay]:
                    _arm_service_box(builder, shape, arm, title, bay, side, radial_center, half)

            # Centre spine cap with alternating heavy/light segment.  The
            # original longitudinal centre cover sits proud of this wider
            # hatch, producing a layered spine rather than a single strip.
            cap_half = .185 * half
            _chamfer_plate(
                builder, shape, arm,
                f"{title} • deck {bay+1:02d} spine hatch shadow",
                radial_center, 0, radial_half + .055, cap_half + .045,
                .22, .24, -.03, .010, .045, "graphite"
            )
            _chamfer_plate(
                builder, shape, arm,
                f"{title} • deck {bay+1:02d} spine hatch cover",
                radial_center, 0, radial_half, cap_half,
                .25 + .04 * (bay % 2), .35, -.05,
                .022, .135 + (.045 if bay in (1, 4, 6) else 0.0),
                "alloy" if (bay + arm) % 3 else "steel"
            )
            for nu in (-.53, .53):
                for side in (-1, 1):
                    radius = radial_center + nu * radial_half
                    tangent = side * cap_half * .63
                    top = .022 + .135 + (.045 if bay in (1, 4, 6) else 0.0)
                    bolt_batch.cylinder(
                        _deck_point(shape, arm, radius, tangent, top - .012),
                        _deck_point(shape, arm, radius, tangent, top + .065),
                        .075, 6
                    )

        # Four transverse lock rods crossing between even/odd bay boundaries.
        for lock_index, before_bay in enumerate((0, 2, 4, 6)):
            radius = start + span * (.12 + before_bay * .098 + .090)
            half = _halfwidth(shape, arm, radius)
            heading = arm_angle_at(shape, arm, radius)
            z_rod = arm_height(radius, shape, arm) + .225
            tangent_end = .605 * half
            rod_material = "alloy" if (lock_index + arm) % 2 == 0 else "steel"
            builder.cylinder(
                f"{title} • deck transverse lock rod {lock_index+1}",
                _at(heading, radius, -tangent_end, z_rod),
                _at(heading, radius, tangent_end, z_rod),
                .095, rod_material, 14
            )
            for side in (-1, 1):
                _panel_box(
                    builder, shape, arm,
                    f"{title} • deck lock shoe {lock_index+1} {'L' if side < 0 else 'R'}",
                    radius, side * (.605 * half), .30, max(.13, .041 * half),
                    .030, .26, "alloy"
                )
                collar_t = side * .335 * half
                builder.cylinder(
                    f"{title} • deck lock collar {lock_index+1} {'L' if side < 0 else 'R'}",
                    _at(heading, radius, collar_t - .095, z_rod),
                    _at(heading, radius, collar_t + .095, z_rod),
                    .165, "steel", 14
                )
            _panel_box(
                builder, shape, arm,
                f"{title} • deck lock centre clamp {lock_index+1}",
                radius, 0, .29, .29, .028, .245, "graphite"
            )
        bolt_batch.flush(builder, "alloy")


def _arm_vent(builder, shape, arm, title, bay, side, radial_center, half, span):
    radial_half = span * 0.0235
    tangent_center = side * .444 * half
    tangent_half = .172 * half
    base = .162
    label = f"{title} • vent {bay+1:02d} {'L' if side < 0 else 'R'}"
    # Deep dark bed lifted above the armour bottom, with a thick alloy curb.
    _panel_box(builder, shape, arm, f"{label} shadow well", radial_center,
               tangent_center, radial_half, tangent_half, base, .075, "recess")
    curb = .19
    frame_bottom = base + .03
    for inner in (-1, 1):
        # longitudinal curbs
        _panel_box(builder, shape, arm, f"{label} longitudinal curb",
                   radial_center, tangent_center + inner * (tangent_half + .035),
                   radial_half + .055, .055, frame_bottom, .12, "alloy")
        # transverse end curbs
        _panel_box(builder, shape, arm, f"{label} end curb",
                   radial_center + inner * (radial_half + .035), tangent_center,
                   .055, tangent_half + .068, frame_bottom, .12, "alloy")
    # Six individual longitudinal louvre blades over the dark well.
    for fin in range(6):
        v = (fin - 2.5) / 3.0  # -0.833 ... +0.833
        tangent = tangent_center + v * tangent_half * .84
        _panel_box(builder, shape, arm, f"{label} louvre {fin+1}",
                   radial_center, tangent, radial_half * .84, .037,
                   base + .055, .082, "steel" if fin % 2 else "alloy")
    # Low tension pins through the curb corners.
    for dr in (-1, 1):
        for dt in (-1, 1):
            rr = radial_center + dr * (radial_half - .10)
            tt = tangent_center + dt * (tangent_half - .05)
            p = _deck_point(shape, arm, rr, tt, frame_bottom + .095)
            q = _deck_point(shape, arm, rr, tt, frame_bottom + .185)
            builder.cylinder(f"{label} hinge pin", p, q, .057, "steel", 10)


def _arm_service_box(builder, shape, arm, title, bay, side, radial_center, half):
    side_name = "L" if side < 0 else "R"
    label = f"{title} • service box {bay+1:02d} {side_name}"
    tangent_center = side * .357 * half
    radial_half = span_scale = (arm_stations(shape, arm)[0][-1] - shape["inner_r"]) * .020
    tangent_half = .118 * half
    _panel_box(builder, shape, arm, f"{label} base flange",
               radial_center, tangent_center, radial_half * 1.16, tangent_half * 1.20,
               .105, .085, "steel")
    _chamfer_plate(builder, shape, arm, f"{label} housing",
                   radial_center, tangent_center, radial_half, tangent_half,
                   .18, .20, -.03, .168, .285, "graphite")
    _chamfer_plate(builder, shape, arm, f"{label} inset lid",
                   radial_center, tangent_center, radial_half * .74, tangent_half * .74,
                   .20, .22, -.02, .455, .055, "alloy")
    heading = arm_angle_at(shape, arm, radial_center)
    gland_t = tangent_center + side * (tangent_half + .025)
    gland_z = arm_height(radial_center, shape, arm) + .285
    builder.cylinder(
        f"{label} cable gland",
        _at(heading, radial_center - radial_half * .42, gland_t, gland_z),
        _at(heading, radial_center - radial_half * .42, gland_t + side * .23, gland_z - .025),
        .067, "alloy", 10
    )
    # Tiny lid corner bolts, as individual hex caps but few in number.
    for nu, nv in ((-.47, -.47), (-.47, .47), (.47, -.47), (.47, .47)):
        rr = radial_center + nu * radial_half
        tt = tangent_center + nv * tangent_half
        builder.cylinder(
            f"{label} lid screw",
            _deck_point(shape, arm, rr, tt, .496),
            _deck_point(shape, arm, rr, tt, .562),
            .052, "steel", 6
        )


# ---------------------------------------------------------------------------
# M02: inside the open side bays
# ---------------------------------------------------------------------------

def _side_ranges(shape, arm, radius):
    top = arm_height(radius, shape, arm)
    bottom = min(top - .94, arm_floor(radius, top, shape))
    return bottom + .36, top - .60


def _side_point(shape, arm, radius, side, u, fraction, tangent_offset=0.0):
    """Point in an open side bay.

    u is the tangent distance from the centreline as a fraction of local arm
    half-width (spine outer face ~.56, outer cage ~1.0); fraction is height
    between the lower and upper cage chords.
    """
    half = _halfwidth(shape, arm, radius)
    low, high = _side_ranges(shape, arm, radius)
    z = low + (high - low) * fraction
    heading = arm_angle_at(shape, arm, radius)
    return _at(heading, radius, side * u * half + tangent_offset, z)


def _tangent_direction(shape, arm, radius):
    heading = arm_angle_at(shape, arm, radius)
    return np.array([-sin(heading), cos(heading), 0.0])


def _side_vertical_plate(builder, shape, arm, label, side, u, radial_center,
                         radial_half, fraction_center, fraction_half, thickness,
                         material, corner_r=0.0, corner_f=0.0, taper=0.0):
    """Chamfered thick plate parallel to the arm side, conforming to slope."""
    if corner_r == 0 and corner_f == 0:
        outline = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    else:
        outline = [(-1 + corner_r, -1), (1 - corner_r, -1), (1, -1 + corner_f),
                   (1, 1 - corner_f), (1 - corner_r, 1), (-1 + corner_r, 1),
                   (-1, 1 - corner_f), (-1, -1 + corner_f)]
    loops = []
    for dt in (-thickness / 2, thickness / 2):
        loop = []
        for nu, nv in outline:
            radius = radial_center + nu * radial_half
            fraction = fraction_center + nv * fraction_half * (1 + taper * nu)
            loop.append(_side_point(shape, arm, radius, side, u, fraction, dt))
        loops.append(loop)
    builder.loft(label, loops, material)


def _side_triangle(batch, shape, arm, side, u, points, thickness):
    loops = []
    for dt in (-thickness / 2, thickness / 2):
        loops.append([_side_point(shape, arm, radius, side, u, fraction, dt)
                      for radius, fraction in points])
    batch.loft(loops)


def _pin_at_point(batch, shape, arm, radius, point, half_length, eye_radius):
    tangent = _tangent_direction(shape, arm, radius)
    point = np.asarray(point, float)
    batch.cylinder(point - tangent * half_length, point + tangent * half_length, eye_radius, segments=8)


def _side_rod(builder, batch, shape, arm, title, name, side, start, end,
              radius, material):
    """A round tension/compression rod with batched end eyes/pins."""
    r0, u0, f0 = start
    r1, u1, f1 = end
    p = np.asarray(_side_point(shape, arm, r0, side, u0, f0))
    q = np.asarray(_side_point(shape, arm, r1, side, u1, f1))
    builder.cylinder(f"{title} • bay {name} rod", tuple(p), tuple(q), radius, material, 10)
    _pin_at_point(batch, shape, arm, r0, p, radius + .050, radius + .075)
    _pin_at_point(batch, shape, arm, r1, q, radius + .050, radius + .075)


def _side_actuator(builder, batch, shape, arm, title, label, side, r0, r1, bw):
    p_out = np.asarray(_side_point(shape, arm, r0 + .10 * bw, side, .943, .155))
    p_in = np.asarray(_side_point(shape, arm, r1 - .095 * bw, side, .628, .785))
    axis = p_in - p_out
    length = float(np.linalg.norm(axis))
    axis /= length
    barrel_end = p_out + axis * .60 * length
    builder.cylinder(f"{title} • {label} rear trunnion", tuple(p_out - axis * .085),
                     tuple(p_out + axis * .17), .195, "steel", 12)
    builder.cylinder(f"{title} • {label} barrel", tuple(p_out + axis * .05),
                     tuple(barrel_end), .152, "graphite", 12)
    builder.cylinder(f"{title} • {label} gland", tuple(barrel_end - axis * .115),
                     tuple(barrel_end + axis * .060), .185, "alloy", 12)
    builder.cylinder(f"{title} • {label} piston rod", tuple(barrel_end),
                     tuple(p_in), .070, "alloy", 10)
    builder.cylinder(f"{title} • {label} rod eye", tuple(p_in - axis * .075),
                     tuple(p_in + axis * .070), .132, "steel", 12)
    _pin_at_point(batch, shape, arm, r0 + .10 * bw, p_out, .11, .175)
    _pin_at_point(batch, shape, arm, r1 - .095 * bw, p_in, .10, .165)


def _side_door(builder, shape, arm, title, label, side, r0, r1):
    center = (r0 + r1) / 2
    bay = r1 - r0
    radial_half = bay * .278
    fraction_center = .505
    fraction_half = .218
    rim_r = bay * .038
    rim_f = .038
    u_frame = .865
    # Deep dark/steel leaf behind a thicker raised alloy frame.
    _side_vertical_plate(
        builder, shape, arm, f"{title} • {label} recessed door leaf", side,
        .808, center, radial_half * .88, fraction_center, fraction_half * .84,
        .080, "graphite", .20, .20, -.03
    )
    _side_vertical_plate(
        builder, shape, arm, f"{title} • {label} leaf reinforcing boss", side,
        .832, center - radial_half * .08, radial_half * .47,
        fraction_center + .012, fraction_half * .44, .070, "steel", .28, .24, -.04
    )
    for sign in (-1, 1):
        # horizontal top/bottom frame rails
        _side_vertical_plate(
            builder, shape, arm, f"{title} • {label} frame {'top' if sign > 0 else 'bottom'}", side,
            u_frame, center, radial_half + rim_r,
            fraction_center + sign * (fraction_half + rim_f), rim_f,
            .155, "alloy", 0, 0, 0
        )
        # radial inner/outer frame uprights
        _side_vertical_plate(
            builder, shape, arm, f"{title} • {label} frame {'outer' if sign > 0 else 'inner'} upright", side,
            u_frame, center + sign * (radial_half + rim_r), rim_r,
            fraction_center, fraction_half + rim_f,
            .155, "alloy", 0, 0, 0
        )
    # Two real hinge barrels/caps on the inner radial edge and a latch at
    # the outer edge.  Their cap axis is the hinge line, not a decal.
    for hinge, offset in enumerate((-.60, .60)):
        radius = center - radial_half - rim_r - .018
        fc = fraction_center + offset * fraction_half
        low = np.asarray(_side_point(shape, arm, radius, side, .886, fc - .083))
        high = np.asarray(_side_point(shape, arm, radius, side, .886, fc + .083))
        builder.cylinder(f"{title} • {label} hinge barrel {hinge+1}", tuple(low), tuple(high), .085, "steel", 12)
        builder.cylinder(f"{title} • {label} hinge pin {hinge+1}", tuple(low - (high - low) * .10),
                         tuple(high + (high - low) * .10), .043, "alloy", 10)
    latch_radius = center + radial_half + rim_r + .035
    _side_vertical_plate(
        builder, shape, arm, f"{title} • {label} latch block", side,
        .884, latch_radius, .105, fraction_center - .010, .058,
        .150, "steel", .26, .26, -.04
    )
    low = np.asarray(_side_point(shape, arm, latch_radius, side, .900, fraction_center - .073))
    high = np.asarray(_side_point(shape, arm, latch_radius, side, .900, fraction_center + .073))
    builder.cylinder(f"{title} • {label} latch spindle", tuple(low), tuple(high), .050, "alloy", 10)


def _side_vent(builder, shape, arm, title, label, side, r0, r1):
    center = (r0 + r1) / 2
    bay = r1 - r0
    radial_half = bay * .278
    fraction_center = .51
    fraction_half = .240
    # Deep backing behind individual angled-looking louvre blades.
    _side_vertical_plate(
        builder, shape, arm, f"{title} • {label} shadow backplate", side,
        .778, center, radial_half, fraction_center, fraction_half,
        .055, "recess", .16, .16, -.02
    )
    for sign in (-1, 1):
        _side_vertical_plate(
            builder, shape, arm, f"{title} • {label} {'top' if sign > 0 else 'bottom'} rail", side,
            .818, center, radial_half + .045,
            fraction_center + sign * (fraction_half + .036), .030,
            .105, "alloy", 0, 0, 0
        )
    finish = {"L" if side < 0 else "R"}
    for fin in range(6):
        frac = fraction_center + (fin - 2.5) * (fraction_half * 1.68 / 5)
        radius_a = r0 + bay * .19
        radius_b = r1 - bay * .19
        p = np.asarray(_side_point(shape, arm, radius_a, side, .825, frac))
        q = np.asarray(_side_point(shape, arm, radius_b, side, .825, frac))
        builder.beam(
            f"{title} • {label} louvre blade {fin+1}", tuple(p), tuple(q),
            .070, "alloy" if fin % 2 == 0 else "steel", depth=.105
        )


def arm_bay_kit(builder, shape):
    """M02: secondary braces, pipe runs, actuators, doors and vent banks."""
    start = shape["inner_r"]
    bay_template = ["frame", "pipe", "actuator", "door", "vent", "pipe", "actuator", "frame", "lock"]
    for arm in range(7):
        title = f"Arm {arm+1:02d}"
        stations, _widths = arm_stations(shape, arm)
        span = float(stations[-1]) - start
        fitment_batch = _Batch(f"{title} • side gusset and pin batch")
        pipe_batch = _Batch(f"{title} • side service pipework")
        clamp_batch = _Batch(f"{title} • side pipe couplings")

        for side in (-1, 1):
            side_name = "L" if side < 0 else "R"
            # Top and bottom triangular gussets at all nine portal stations.
            for node in range(9):
                r_node = start + span * (.105 + node * .081)
                ext = span * .0265
                top_points = [(r_node, .940), (r_node + ext, .895), (r_node, .695)]
                bottom_points = [(r_node, .060), (r_node + ext, .105), (r_node, .305)]
                _side_triangle(fitment_batch, shape, arm, side, .947, top_points, .170)
                _side_triangle(fitment_batch, shape, arm, side, .947, bottom_points, .170)
                for triangle, fraction in ((top_points, .86), (bottom_points, .14)):
                    r_pin = r_node + ext * .30
                    p = np.asarray(_side_point(shape, arm, r_pin, side, .947, fraction))
                    _pin_at_point(fitment_batch, shape, arm, r_pin, p, .075, .055)

            # Two continuous longitudinal hydraulic/electrical lines clipped
            # to the back of the open bays.  Each bay segment is straight,
            # with a collar at every joint; lines live in one batch mesh.
            nodes = [start + span * (.105 + k * .08025) for k in range(10)]
            for u, fraction, radius in ((.622, .398, .066), (.654, .638, .052)):
                points = [np.asarray(_side_point(shape, arm, r, side, u, fraction)) for r in nodes]
                for a, b in zip(points, points[1:]):
                    pipe_batch.cylinder(tuple(a), tuple(b), radius, 10)
                for k, point in enumerate(points):
                    if k == 0:
                        axis = points[1] - points[0]
                    elif k == len(points) - 1:
                        axis = points[-1] - points[-2]
                    else:
                        axis = points[k + 1] - points[k - 1]
                    axis /= np.linalg.norm(axis)
                    clamp_batch.cylinder(tuple(point - axis * .070), tuple(point + axis * .070),
                                         radius + .036, 10)

            sequence = [bay_template[(i + arm + (0 if side > 0 else 4)) % len(bay_template)] for i in range(9)]
            for bay_index, kind in enumerate(sequence):
                r0 = start + span * (.105 + bay_index * .081)
                r1 = r0 + span * .074
                bw = r1 - r0
                label = f"{side_name}{bay_index+1} {kind}"
                if kind != "actuator":
                    start_point = (r0 + .060 * bw, .948, .135)
                    end_point = (r1 - .065 * bw, .628, .805)
                    _side_rod(builder, fitment_batch, shape, arm, title, label + " main tie",
                              side, start_point, end_point, .066, "steel")
                else:
                    _side_actuator(builder, fitment_batch, shape, arm, title, label, side, r0, r1, bw)

                if kind in ("frame", "lock"):
                    _side_rod(builder, fitment_batch, shape, arm, title,
                              label + (" counterbrace" if kind == "frame" else " lock brace"),
                              side, (r0 + .060 * bw, .946, .880),
                              (r1 - .060 * bw, .632, .200), .061, "alloy")
                elif kind == "pipe":
                    _side_rod(builder, fitment_batch, shape, arm, title, label + " rack tie",
                              side, (r0 + .11 * bw, .940, .515),
                              (r1 - .08 * bw, .650, .510), .052, "steel")
                elif kind == "door":
                    _side_rod(builder, fitment_batch, shape, arm, title, label + " door stay",
                              side, (r0 + .06 * bw, .632, .240),
                              (r1 - .06 * bw, .945, .790), .052, "alloy")
                    _side_door(builder, shape, arm, title, label, side, r0, r1)
                elif kind == "vent":
                    _side_vent(builder, shape, arm, title, label, side, r0, r1)
                elif kind == "lock":
                    r_mid = (r0 + r1) / 2
                    low = np.asarray(_side_point(shape, arm, r_mid, side, .884, .295))
                    high = np.asarray(_side_point(shape, arm, r_mid, side, .884, .650))
                    builder.cylinder(f"{title} • {label} locking spindle", tuple(low), tuple(high),
                                     .064, "alloy", 12)

        fitment_batch.flush(builder, "alloy")
        pipe_batch.flush(builder, "steel")
        clamp_batch.flush(builder, "alloy")


# ---------------------------------------------------------------------------
# M03: shoulder root transition webs/hardlines and ventral underside
# ---------------------------------------------------------------------------

def arm_root_kit(builder, shape):
    """Triangular load-path webs and clipped pressure lines at each shoulder."""
    crown = shape["crown_r"]
    extent = shape["clamp_extent"]
    center_z = shape["deck_z"] + shape["clamp_z_offset"]
    outer = crown + extent
    inside = crown * 1.13
    saddle_width = shape["arm_width"] * .51
    for arm in range(7):
        title = f"Arm {arm+1:02d}"
        angle = 2 * pi * arm / 7
        tangent = saddle_width * .50
        batch = _Batch(f"{title} • root hardline collars")
        for side in (-1, 1):
            side_name = "L" if side < 0 else "R"
            # Web plate tucked between the existing tension and compression
            # plates.  Their old beam centrelines become the four edges of a
            # substantial forged cheek; all points stay within the old
            # beam envelope and fitted shoulder footprint.
            corners = [
                (inside + .68, tangent * .81, center_z + 1.80),
                (outer - .25, tangent, center_z + .41),
                (outer - .20, tangent, center_z + .35),
                (inside + .68, tangent * .81, center_z - .43),
            ]
            # The web is thin tangentially (about 9.4 cm).  Account for the
            # sign of the arm's side so it always sits inside the old beams.
            loops = []
            for delta in (-.047, .047):
                loop = []
                for radius, t, height in corners:
                    fraction = (radius - (inside + .68)) / ((outer - .25) - (inside + .68))
                    fraction = min(max(fraction, 0.0), 1.0)
                    # interpolate tangent between inside and outside values
                    tt = (tangent * .81) * (1 - fraction) + tangent * fraction
                    loop.append(_at(angle, radius, side * tt + delta, height))
                loops.append(loop)
            builder.loft(f"{title} • {side_name} shoulder A-frame web", loops, "steel")

            # Parallel pressure hardline clipped along the inboard face of
            # the upper tension plate, with a batched set of collars/ends.
            p_inner = np.array(_at(angle, inside + .93, side * tangent * .785,
                                   center_z + 1.57))
            p_outer = np.array(_at(angle, outer - .58, side * tangent * .925,
                                   center_z + .55))
            axis = p_outer - p_inner
            builder.cylinder(
                f"{title} • {side_name} shoulder pressure hardline",
                tuple(p_inner), tuple(p_outer), .052, "steel", 10
            )
            for fraction, radius, half_length in ((.08, .086, .085), (.34, .082, .040),
                                                   (.66, .082, .040), (.92, .090, .080)):
                center = p_inner + axis * fraction
                direction = axis / np.linalg.norm(axis)
                batch.cylinder(tuple(center - direction * half_length),
                               tuple(center + direction * half_length), radius, 8)
            # A short branch down the inner slope terminates in a small
            # flanged boss, anchored into the fitted yoke surface.
            branch_start = p_inner + axis * .16
            branch_end = np.array(_at(angle, inside + 1.04,
                                      side * tangent * .72, center_z + 2.04))
            builder.cylinder(f"{title} • {side_name} shoulder branch hose",
                             tuple(branch_start), tuple(branch_end), .036, "alloy", 8)
            batch.cylinder(tuple(branch_end - np.array([0., 0., .045])),
                           tuple(branch_end + np.array([0., 0., .045])), .076, 8)
        batch.flush(builder, "alloy")


def _ventral_floor(shape, arm, radius):
    top = arm_height(radius, shape, arm)
    return min(top - .94, arm_floor(radius, top, shape))


def _ventral_point(shape, arm, radius, tangent, z_offset=0.0):
    heading = arm_angle_at(shape, arm, radius)
    return _at(heading, radius, tangent, _ventral_floor(shape, arm, radius) + z_offset)


def _ventral_panel_box(builder, shape, arm, name, radial_center, tangent_center,
                       radial_half, tangent_half, relief, thickness, material):
    loops = []
    for offset in (relief, relief + thickness):
        loop = []
        for dr, dt in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            loop.append(_ventral_point(shape, arm, radial_center + dr * radial_half,
                                       tangent_center + dt * tangent_half, offset))
        loops.append(loop)
    builder.loft(name, loops, material)


def arm_ventral_kit(builder, shape):
    """Two curved keel rails, transverse ribs, hardlines and a ventral grille."""
    start = shape["inner_r"]
    for arm in range(7):
        title = f"Arm {arm+1:02d}"
        stations, _widths = arm_stations(shape, arm)
        tip = float(stations[-1])
        span = tip - start
        # Two continuous keel rails, one to each side of the centreline,
        # following the curved underside with a rectangular structural section.
        for side in (-1, 1):
            side_name = "L" if side < 0 else "R"
            loops = []
            node_radii = np.linspace(start + .075 * span, tip - .040 * span, 12)
            for radius in node_radii:
                half = _halfwidth(shape, arm, radius)
                heading = arm_angle_at(shape, arm, radius)
                center = _ventral_floor(shape, arm, radius)
                tangent_center = side * .360 * half
                loops.append([
                    _at(heading, radius, tangent_center - .085, center - .060),
                    _at(heading, radius, tangent_center + .085, center - .060),
                    _at(heading, radius, tangent_center + .085, center + .092),
                    _at(heading, radius, tangent_center - .085, center + .092),
                ])
            builder.loft(f"{title} • ventral keel rail {side_name}", loops, "steel")

        # Six transverse ribs at bounded stations.  Their top halves bury
        # into the existing sole; only the shallow relief is visible below.
        for rib_index, fraction in enumerate((.165, .285, .405, .525, .645, .765)):
            radius = start + span * fraction
            half = _halfwidth(shape, arm, radius)
            z = _ventral_floor(shape, arm, radius) + .017
            heading = arm_angle_at(shape, arm, radius)
            p = _at(heading, radius, -.800 * half, z)
            q = _at(heading, radius, .800 * half, z)
            builder.beam(f"{title} • ventral transverse rib {rib_index+1}", p, q,
                         .155, "graphite" if rib_index % 2 else "steel", depth=.155)

        # One main pressure line plus a shorter outboard branch; all segments
        # and saddle collars are accumulated into one mesh per arm.
        line_batch = _Batch(f"{title} • ventral hardlines and collars")
        main_nodes = [start + span * (.135 + k * .074) for k in range(10)]
        main_points = []
        for radius in main_nodes:
            half = _halfwidth(shape, arm, radius)
            z = _ventral_floor(shape, arm, radius) + .020
            heading = arm_angle_at(shape, arm, radius)
            main_points.append(np.array(_at(heading, radius, -.565 * half, z)))
        for k, (a, b) in enumerate(zip(main_points, main_points[1:])):
            line_batch.cylinder(tuple(a), tuple(b), .056, 10)
            if k % 2 == 0:
                axis = (b - a) / np.linalg.norm(b - a)
                line_batch.cylinder(tuple(a - axis * .065), tuple(a + axis * .065), .086, 10)
        branch_nodes = [start + span * (.30 + k * .066) for k in range(8)]
        branch_points = []
        for radius in branch_nodes:
            half = _halfwidth(shape, arm, radius)
            z = _ventral_floor(shape, arm, radius) + .010
            heading = arm_angle_at(shape, arm, radius)
            branch_points.append(np.array(_at(heading, radius, .585 * half, z)))
        for k, (a, b) in enumerate(zip(branch_points, branch_points[1:])):
            line_batch.cylinder(tuple(a), tuple(b), .043, 8)
            if k % 2 == 0:
                axis = (b - a) / np.linalg.norm(b - a)
                line_batch.cylinder(tuple(a - axis * .055), tuple(a + axis * .055), .069, 8)
        line_batch.flush(builder, "alloy")

        # Recessed underside maintenance grille near the outboard end.
        center = tip - 6.25
        radial_half = .714
        half_width = _halfwidth(shape, arm, center)
        tangent_half = .250 * half_width
        label = f"{title} • ventral maintenance grille"
        _ventral_panel_box(builder, shape, arm, f"{label} recessed backing",
                           center, 0, radial_half, tangent_half, -.027, .030, "graphite")
        for sign in (-1, 1):
            _ventral_panel_box(builder, shape, arm,
                               f"{label} {'long' if sign < 0 else 'opposite'} curb",
                               center, sign * (tangent_half + .040), radial_half + .085,
                               .045, -.074, .094, "alloy")
            _ventral_panel_box(builder, shape, arm,
                               f"{label} {'inner' if sign < 0 else 'outer'} end curb",
                               center + sign * (radial_half + .040), 0,
                               .045, tangent_half + .080, -.074, .094, "alloy")
        for fin in range(4):
            tt = (fin - 1.5) * .46 * tangent_half
            _ventral_panel_box(builder, shape, arm, f"{label} louver {fin+1}",
                               center, tt, radial_half * .84, .042,
                               -.061, .035, "steel" if fin % 2 else "alloy")


# ---------------------------------------------------------------------------
# M04: layered pale end boots, flank lugs, side cheek plates and lock bosses
# ---------------------------------------------------------------------------

def _boot_plate(builder, shape, arm, label, heading, radial_center,
                tangent_center, radial_half, tangent_half, corner_r, corner_t,
                taper, base_z, thickness, material):
    """Heavy horizontal chamfered block sitting on the fitted boot top."""
    outline = [(-1 + corner_r, -1), (1 - corner_r, -1), (1, -1 + corner_t),
               (1, 1 - corner_t), (1 - corner_r, 1), (-1 + corner_r, 1),
               (-1, 1 - corner_t), (-1, -1 + corner_t)]
    loops = []
    for height in (base_z, base_z + thickness):
        loops.append([
            _at(heading, radial_center + nu * radial_half,
                tangent_center + nv * tangent_half * (1 + taper * nu), height)
            for nu, nv in outline
        ])
    builder.loft(label, loops, material)


def arm_boot_kit(builder, shape):
    """M04: boot armour stacks, flank lugs, cheek shields and locking bosses."""
    start = shape["inner_r"]
    reference_width = shape["arm_width"]
    shoe_edge = reference_width * .32 + reference_width * .265
    for arm in range(7):
        title = f"Arm {arm+1:02d}"
        stations, _widths = arm_stations(shape, arm)
        tip = float(stations[-1])
        span = tip - start
        rc_shoe = tip - 1.95
        heading = arm_angle_at(shape, arm, rc_shoe)
        z_top = arm_height(rc_shoe, shape, arm) + .555
        bolt_batch = _Batch(f"{title} • boot flange fastener batch")
        for side in (-1, 1):
            side_name = "L" if side < 0 else "R"
            tc = side * reference_width * .32
            # Dark gasket bed replacing the previously blank alloy shoe top.
            _boot_plate(
                builder, shape, arm, f"{title} • boot {side_name} graphite gasket bed",
                heading, rc_shoe, tc, 1.18, 1.18, .21, .24, -.02,
                z_top + .004, .035, "graphite"
            )
            # Three staggered pale armour blocks leave real dark gasket lanes
            # between the heel, crown and toe steps.
            _boot_plate(
                builder, shape, arm, f"{title} • boot {side_name} heel wedge",
                heading, tip - 2.90, tc + side * .015, .235, .88, .24, .27, -.04,
                z_top + .038, .13, "steel"
            )
            crown_center = tip - 2.12
            crown_half = .475
            _boot_plate(
                builder, shape, arm, f"{title} • boot {side_name} crown armour",
                heading, crown_center, tc - side * .025, crown_half, .98, .27, .30, -.05,
                z_top + .038, .190, "alloy"
            )
            _boot_plate(
                builder, shape, arm, f"{title} • boot {side_name} crown top hatch",
                heading, crown_center + .04, tc - side * .015, .300, .56, .28, .25, -.06,
                z_top + .226, .060, "alloy"
            )
            toe_thickness = .080
            _boot_plate(
                builder, shape, arm, f"{title} • boot {side_name} ceramic toe cap",
                heading, tip - 1.18, tc + side * .045, .405, 1.045, .24, .29, -.07,
                z_top + .038, toe_thickness, "ceramic"
            )
            # Hex fasteners on the crown and toe cap, merged per arm.
            crown_top = z_top + .038 + .190
            for nu, nv in ((-.58, -.60), (.58, -.60), (-.58, .60), (.58, .60)):
                xx = crown_center + nu * (crown_half * .95)
                yy = tc - side * .025 + nv * .98
                p = _at(heading, xx, yy, crown_top - .013)
                q = _at(heading, xx, yy, crown_top + .045)
                bolt_batch.cylinder(p, q, .075, 6)
            toe_top = z_top + .038 + toe_thickness
            for nv in (-.54, .54):
                xx = tip - 1.18
                yy = tc + side * .045 + nv * 1.045 * .82
                bolt_batch.cylinder(_at(heading, xx, yy, toe_top - .013),
                                    _at(heading, xx, yy, toe_top + .045), .070, 6)

            # Wide pale flank lug outside each existing shoe: graphite bedding,
            # raised ceramic/alloy tile and a stacked inner hat.  Its tangent
            # span is fitted dynamically inside the already-fitted top deck.
            rc_flank = tip - 2.08
            flank_half_width = _halfwidth(shape, arm, rc_flank)
            flat_limit = .82 * flank_half_width
            lug_half_t = max(.32, min(.52, (flat_limit - shoe_edge - .22) / 2.12))
            taper = -.03
            center_t = shoe_edge + .08 + lug_half_t * 1.03
            _chamfer_plate(
                builder, shape, arm, f"{title} • boot {side_name} flank lug gasket",
                rc_flank, side * center_t, .875, lug_half_t + .045,
                .19, .22, taper, .006, .042, "graphite"
            )
            _chamfer_plate(
                builder, shape, arm, f"{title} • boot {side_name} flank pale lug",
                rc_flank, side * center_t, .820, lug_half_t,
                .28, .32, taper, .032, .140,
                "ceramic" if (arm + (side > 0)) % 2 == 0 else "alloy"
            )
            _chamfer_plate(
                builder, shape, arm, f"{title} • boot {side_name} flank hatch plate",
                rc_flank + .06, side * center_t, .300, lug_half_t * .48,
                .29, .32, taper, .170, .050, "alloy"
            )
            for nu in (-.58, .58):
                rr = rc_flank + .06 + nu * .300
                tt = side * center_t + nu * .11
                zz = .170 + .003
                # bolts follow the slope via _deck_point
                bolt_batch.cylinder(
                    _deck_point(shape, arm, rr, tt, zz + .050 - .012),
                    _deck_point(shape, arm, rr, tt, zz + .050 + .045), .066, 6
                )

            # Armoured cheek cladding on the actual side of the fitted boot.
            cheek_t = .130
            aft_center = tip - 3.55
            aft_fraction = .54
            _side_vertical_plate(
                builder, shape, arm, f"{title} • boot {side_name} aft cheek armour", side,
                .868, aft_center, .76, aft_fraction, .264, cheek_t,
                "alloy", .21, .23, -.05
            )
            _side_vertical_plate(
                builder, shape, arm, f"{title} • boot {side_name} toe cheek shield", side,
                .852, tip - 1.34, .57, .535, .243, .118,
                "ceramic", .23, .22, -.08
            )
            # Two heavy tread-lock bosses per side, protruding only within the
            # fitted hull half-width and visibly seated on the aft cheek.
            for boss_index, radial_offset in enumerate((-.33, .30)):
                rr = aft_center + radial_offset
                p = np.asarray(_side_point(shape, arm, rr, side, .868, aft_fraction,
                                           -side * cheek_t * .30))
                q = np.asarray(_side_point(shape, arm, rr, side, .868, aft_fraction,
                                           side * (cheek_t * .50 + .155)))
                builder.cylinder(f"{title} • boot {side_name} tread-lock boss {boss_index+1}",
                                 tuple(p), tuple(q), .112, "steel" if boss_index else "alloy", 14)
                builder.cylinder(f"{title} • boot {side_name} tread-lock cap {boss_index+1}",
                                 tuple(q - np.array([q[0]-p[0], q[1]-p[1], 0]) * .01),
                                 tuple(q + np.array([q[0]-p[0], q[1]-p[1], 0]) * .22), .150,
                                 "graphite", 14)
        bolt_batch.flush(builder, "alloy")
