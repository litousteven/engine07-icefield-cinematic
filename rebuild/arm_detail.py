"""Reference-driven mechanical detail kits for the seven radial arms.

The kits sit on the already-fitted arm envelope.  They add real thickness,
recesses, cooling fins, lock rods, service boxes and fasteners; they do not
change the silhouette-defining deck, sole and structural spine.
"""

from math import cos, pi, sin
import math

import numpy as np

from geometry import arm_angle_at, arm_height, arm_stations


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
