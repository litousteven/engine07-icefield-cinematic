"""Mechanical details shared by the seven radial arms and annular crown."""

from math import cos, pi, sin

import numpy as np

from arm_detail import (arm_bay_kit, arm_boot_kit, arm_deck_kit,
                        arm_root_kit, arm_ventral_kit)
from crown_detail import add_crown_hierarchy, add_cup_emitter_hardware
from geometry import deck_height, arm_angle_at, arm_floor, arm_height, arm_stations
from rim_detail import add_rim_hardware
from platform_detail import add_platform_details
from tower_detail import add_tower_base_details


def _at(angle, radial, tangent, height):
    """Map an arm's local coordinates to the assembly axes."""
    return (
        cos(angle) * radial - sin(angle) * tangent,
        sin(angle) * radial + cos(angle) * tangent,
        height,
    )


def _crown_panels(builder, shape):
    radius = shape["crown_r"]
    top = shape["crown_top"]
    knee = shape["deck_z"]
    crown_height = top - knee
    if crown_height <= 0:
        raise ValueError("The crown top must be above its deck")

    # Use broad, repeating structural bays in the upper barrel. In each bay,
    # the two uprights carry diagonal gussets above the dark intake grating.
    bays = 21
    def exterior_radius(height):
        stations = (
            (top - 5.30, radius * 1.04),
            (top - 2.00, radius * 1.015),
            (top - 0.60, radius * 0.965),
            (top, radius * 0.91),
        )
        for (z0, r0), (z1, r1) in zip(stations, stations[1:]):
            if height <= z1:
                fraction = max(0, (height - z0) / (z1 - z0))
                return r0 + (r1 - r0) * fraction
        return stations[-1][1]

    radius_at = shape.get("crown_radius_at", exterior_radius)
    width = 2 * pi * radius * 0.77 / bays
    bottom = top - 5.16
    middle = top - 3.72
    brace_top = top - 1.72
    cap_top = top - 0.47
    depth = radius * 0.027
    steel, plate, dark = (
        shape.get("detail_steel", "steel"),
        shape.get("detail_plate", "alloy"),
        shape.get("detail_dark", "recess"),
    )

    for index in range(bays):
        angle = 2 * pi * (index + 0.5) / bays
        prefix = f"Crown bay {index + 1:02d}"

        def panel(label, tangent, height, span, thickness, material, relief=0):
            center = _at(angle, radius_at(height) + relief, tangent, height)
            builder.box(
                f"{prefix} • {label}", center, (depth, span, thickness),
                angle=angle, material=material
            )

        def strut(label, start, end, size, material):
            def point(tangent, height):
                return _at(angle, radius_at(height) + depth * 0.26, tangent, height)

            builder.beam(
                f"{prefix} • {label}", point(*start), point(*end), size,
                material=material
            )

        panel("recessed intake", 0, (bottom + middle) / 2, width * 0.92,
              (middle - bottom) * 0.82, dark)
        for fin_index in range(5):
            height = bottom + (fin_index + 1) * (middle - bottom) / 6
            panel("louver", 0, height, width * 0.85, crown_height * 0.018, plate,
                  depth * 0.44)
        panel("intake rail", 0, middle, width, crown_height * 0.036, steel,
              depth * 0.29)
        panel("upper rail", 0, brace_top, width, crown_height * 0.037, steel,
              depth * 0.29)

        for side in (-1, 1):
            upright = side * width * 0.48
            strut("pilaster", (upright, bottom), (upright, cap_top), width * 0.085, plate)
            strut("diagonal", (0, middle), (upright, brace_top), width * 0.061, plate)
            strut("diagonal", (upright, middle), (0, brace_top), width * 0.049, steel)
            for fin_index in range(5):
                tangent = side * width * (0.075 + fin_index * 0.083)
                strut("parapet rib", (tangent, brace_top), (tangent, cap_top),
                      width * 0.032, plate)
            # Small gusset shoes at the foot of the upright triangulate the
            # bay instead of leaving a flat painted X.
            builder.box(
                f"{prefix} • upright shoe",
                _at(angle, radius_at(bottom) + depth * .36, upright, bottom + .16),
                (depth * .82, width * .17, .34), angle=angle, material="steel"
            )

        # A slim centre king-post and its cap finish the open crown truss.
        strut("king post", (0, middle), (0, brace_top), width * 0.052, steel)
        builder.box(
            f"{prefix} • upper centre gusset",
            _at(angle, radius_at(brace_top) + depth * .31, 0, brace_top),
            (depth * .78, width * .15, .32), angle=angle, material=plate
        )


def _deck_panels(builder, shape):
    start = shape["inner_r"]
    end = shape["arm_tip"]
    width = shape["arm_width"]
    span = end - start
    if span <= 0:
        raise ValueError("The arm tip must be outside its inner attachment")

    height_at = shape.get("deck_height_at", lambda radius: deck_height(radius, shape))
    steel = shape.get("detail_steel", "steel")
    plate = shape.get("detail_plate", "alloy")
    dark = shape.get("detail_dark", "recess")
    for index in range(7):
        stations,widths=arm_stations(shape,index)
        end=stations[-1]
        span=end-start
        width=widths[-2]
        rail_thickness=width*.041
        prefix = f"Arm {index + 1:02d}"

        def heading(radius):
            return arm_angle_at(shape,index,radius)

        def point(radius, tangent, relief=0):
            return _at(heading(radius), radius, tangent, arm_height(radius,shape,index) + relief)

        def member(label, start, end, diameter, material):
            builder.beam(f"{prefix} • {label}", point(*start), point(*end),
                         diameter, material=material)

        # Plates, longitudinal conduits and the two shorter end junctions sit
        # on the deck slope. Keep their supports inside the arm footprint.
        for bay in range(8):
            low = start + (0.12 + bay * 0.098) * span
            high = low + span * 0.082
            middle = (low + high) / 2
            for side in (-1, 1):
                tangent = side * width * 0.28
                member("conduit", (low, tangent, rail_thickness * 1.2),
                       (high, tangent, rail_thickness * 1.2), rail_thickness, steel)
                member("conduit clamp", (middle, tangent - width * 0.075, rail_thickness),
                       (middle, tangent + width * 0.075, rail_thickness),
                       rail_thickness * 1.35, plate)
                member("diagonal cover", (low, side * width * 0.61, rail_thickness * 0.67),
                       (middle, side * width * 0.47, rail_thickness * 0.67),
                       rail_thickness * 1.3, plate)

            member("center cover", (low, 0, rail_thickness * 0.34),
                   (high, 0, rail_thickness * 0.34), width * 0.17, plate)
            member("deck seam", (high, -width * 0.33, rail_thickness * 0.28),
                   (high, width * 0.33, rail_thickness * 0.28),
                   width * 0.024, dark)

        for fraction in (0.19, 0.46, 0.72):
            radius = start + fraction * span
            for side in (-1, 1):
                tangent = side * width * 0.52
                builder.box(
                    f"{prefix} • valve housing", point(radius, tangent, rail_thickness * 0.9),
                    (span * 0.037, width * 0.11, rail_thickness * 1.7),
                    angle=heading(radius), material=plate
                )
                builder.box(
                    f"{prefix} • cap", point(radius, tangent, rail_thickness * 1.9),
                    (span * 0.028, width * 0.075, rail_thickness * 0.57),
                    angle=heading(radius), material=dark
                )


def add_shoulder_clamps(builder, shape):
    """Build the articulated housings seated around the crown shoulder."""
    crown = shape["crown_r"]
    extent = shape.get("clamp_extent", 5.7)
    center_z = shape["deck_z"] + shape.get("clamp_z_offset", 3.05)
    outer = crown + extent
    inside = crown * 1.13
    saddle_width = shape["arm_width"] * 0.51
    for index in range(7):
        angle = 2 * pi * index / 7
        label = f"Arm {index + 1:02d} • shoulder"
        def pt(radius, tangent, z):
            return _at(angle, radius, tangent, z)

        # The actuator pivots on the sloped crown collar and supports an
        # articulated load head outboard. Its metal cheeks are independent.
        sections = [
            (inside - 0.25, saddle_width * 0.77, center_z - 0.22, center_z + 1.88),
            (inside + 0.8, saddle_width * 0.79, center_z - 0.9, center_z + 2.23),
            (outer - 1.15, saddle_width * 0.92, center_z - 1.33, center_z + 0.90),
            (outer - 0.08, saddle_width, center_z - 0.97, center_z + 0.88),
            (outer + 0.48, saddle_width * 0.67, center_z - 0.55, center_z + 0.67),
        ]
        loops = []
        for radial, width, low, high in sections:
            half = width / 2
            corner = half * 0.30
            cross_section = (
                (-half+corner,low),(half-corner,low),(half,low+corner),
                (half,high-corner),(half-corner,high),(-half+corner,high),
                (-half,high-corner),(-half,low+corner),
            )
            loops.append([pt(radial, x, z) for x, z in cross_section])
        builder.loft(f"{label} yoke", loops, "graphite")
        builder.box(f"{label} hinge cap", pt(inside + 0.56, 0, center_z + 2.03),
                    (1.18, saddle_width * 0.93, 0.54), angle, "alloy")
        builder.box(f"{label} head cover", pt(outer - 0.32, 0, center_z + 0.83),
                    (1.74, saddle_width * 0.93, 0.38), angle, "alloy")
        # Through-pins with separate bearing collars, rather than flat decals.
        hinge_radial, hinge_z = inside + 0.56, center_z + 2.03
        builder.cylinder(f"{label} hinge through-pin",
                         pt(hinge_radial, -saddle_width * 0.49, hinge_z),
                         pt(hinge_radial, saddle_width * 0.49, hinge_z), 0.235, "steel", 16)
        for side in (-1, 1):
            for offset, length, radius, material in ((.46,.20,.335,"alloy"),(.395,.13,.385,"graphite")):
                tangent = side * saddle_width * offset
                builder.cylinder(f"{label} hinge collar",
                                 pt(hinge_radial, tangent-length/2, hinge_z),
                                 pt(hinge_radial, tangent+length/2, hinge_z), radius, material, 16)
        head_radial, head_z = outer - 0.32, center_z + 0.83
        builder.cylinder(f"{label} load-head pivot",
                         pt(head_radial, -saddle_width * 0.46, head_z),
                         pt(head_radial, saddle_width * 0.46, head_z), 0.205, "steel", 14)
        for side in (-1, 1):
            tangent = side * saddle_width * 0.435
            builder.cylinder(f"{label} load-head pivot cap",
                             pt(head_radial, tangent-.07, head_z),
                             pt(head_radial, tangent+.07, head_z), 0.285, "alloy", 14)
        for side in (-1, 1):
            tangent = side * saddle_width * 0.50
            builder.beam(f"{label} tension plate", pt(inside + 0.68, tangent * 0.81, center_z + 1.8),
                         pt(outer - 0.25, tangent, center_z + 0.41), 0.255, "alloy")
            builder.beam(f"{label} compression plate", pt(inside + 0.68, tangent * 0.81, center_z - 0.43),
                         pt(outer - 0.20, tangent, center_z + 0.35), 0.215, "steel")
            # Barrel -> gland -> exposed polished rod -> rod eye.  Keep the
            # old beam's two end points, but give the actuator real volume.
            p_out = pt(outer - 1.55, tangent * 0.9, center_z - 0.67)
            p_in = pt(inside + 0.2, tangent * 0.79, deck_height(inside, shape) + 0.46)
            p_out, p_in = np.asarray(p_out), np.asarray(p_in)
            axis = (p_in - p_out) / np.linalg.norm(p_in - p_out)
            barrel_end = p_out + axis * 0.67 * np.linalg.norm(p_in - p_out)
            builder.cylinder(f"{label} actuator barrel", p_out, barrel_end, 0.285, "graphite", 14)
            builder.cylinder(f"{label} actuator rear trunnion", p_out - axis*.10, p_out + axis*.19, 0.335, "steel", 14)
            builder.cylinder(f"{label} actuator gland", barrel_end - axis*.16, barrel_end + axis*.08, 0.325, "alloy", 14)
            builder.cylinder(f"{label} actuator piston rod", barrel_end, p_in, 0.145, "alloy", 12)
            builder.cylinder(f"{label} actuator rod eye", p_in - axis*.10, p_in + axis*.08, 0.235, "steel", 12)
        builder.box(f"{label} clevis slot", pt(outer + 0.41, 0, center_z + 0.05),
                    (0.17, saddle_width * 0.49, 0.47), angle, "recess")


def _side_braces(builder, shape):
    """Panelize each spar's sidewall with longitudinal chords and diagonals."""
    start = shape["inner_r"]
    for index in range(7):
        stations,widths=arm_stations(shape,index)
        span=stations[-1]-start

        def halfwidth(radius):
            for (first,inside),(second,outside) in zip(zip(stations,widths),zip(stations[1:],widths[1:])):
                if radius<=second:
                    return inside+(outside-inside)*(radius-first)/(second-first)
            return widths[-1]

        for side in (-1, 1):
            def heading(radius):
                return arm_angle_at(shape,index,radius)

            def point(radius, fraction, outward=0):
                top=arm_height(radius,shape,index)
                bottom=min(top-.94,arm_floor(radius,top,shape))
                return _at(heading(radius),radius,side*(halfwidth(radius)+outward),
                           bottom+.36+(top-.60-bottom-.36)*fraction)
            def bar(label, radius_a, height_a, radius_b, height_b, width, material):
                builder.beam(f"Arm {index + 1:02d} • side {label}",
                             point(radius_a,height_a,.025), point(radius_b,height_b,.025),
                             width, material)

            for panel in range(9):
                left = start + span * (.105 + panel * .081)
                right = left + span * .074
                for height in (.07,.49,.90):
                    bar("chord",left,height,right,height,.11,"alloy" if height != .49 else "steel")
                bar("stiffener",left,.03,left,.93,.19,"alloy")
                bar("diagonal",left,.09,right,.44,.112,"steel")
                bar("diagonal",left,.87,right,.54,.112,"steel")
                rad = (right+left)/2
                builder.box(f"Arm {index + 1:02d} • side inspection port",
                            point(rad,.49,-.012),(.22,.096,.23),heading(rad),"recess")


def _cup_vanes(builder, shape):
    """Build the real stepped cup interior: fluted wall, guide rings, vanes."""
    top = shape["crown_top"]
    radius = shape["crown_r"]
    floor = top - 4.2
    wall_radius = radius * 0.765
    wall_top = top - 0.52
    wall_bottom = top - 3.34
    wall_height = wall_top - wall_bottom
    wall_center = (wall_top + wall_bottom) / 2

    # Alternating deep heat-shield ribs and narrow channels.  Every rib is a
    # radial wall anchored into the cup, visible from above when unlit.
    for index in range(56):
        theta = 2 * pi * index / 56
        primary = index % 2 == 0
        depth = 0.31 if primary else 0.175
        span = 0.245 if primary else 0.115
        centered_radius = wall_radius - depth / 2 + 0.022
        builder.box(
            f"Cup fluting {index + 1:02d} • {'primary' if primary else 'channel'}",
            _at(theta, centered_radius, 0, wall_center),
            (depth, span, wall_height),
            angle=theta, material="alloy" if primary else "steel"
        )

    # The stepped floor carries recessed guide rings and radial stiffening
    # vanes, meeting at a raised ignition hub.
    for ring_index, fraction in enumerate((0.272, 0.438, 0.592)):
        ring_radius = radius * fraction
        half_width = radius * (0.015 if ring_index == 1 else 0.011)
        z_low = floor + 0.015
        builder.lathe(
            f"Cup floor guide ring {ring_index + 1}",
            [(ring_radius-half_width, z_low), (ring_radius+half_width, z_low),
             (ring_radius+half_width, z_low + 0.105), (ring_radius-half_width, z_low + 0.105)],
            "graphite", segments=112
        )

    # M07 replaces the original 14 floor beams by real wedge-shaped primary
    # and secondary blades in crown_detail.add_cup_emitter_hardware().

    builder.lathe(
        "Cup centre ignition hub",
        [(.001, floor+.035), (radius*.098, floor+.035), (radius*.11, floor+.075),
         (radius*.11, floor+.215), (radius*.083, floor+.305), (radius*.035, floor+.35), (.001, floor+.35)],
        "emitter_white", segments=64
    )
    builder.lathe(
        "Cup hub lock collar",
        [(radius*.043, floor+.351), (radius*.068, floor+.351),
         (radius*.068, floor+.395), (radius*.043, floor+.395)],
        "graphite", segments=48
    )


def _rim_slats(builder, shape):
    """Radial flutes on the sloping outer face of the retaining ring."""
    previous_group = builder.group
    builder.group = "rim"
    r_low, z_low = shape["rim_lower_radius"], shape["rim_top"] + shape["rim_lower_z"]
    r_high, z_high = shape["rim_chamfer"], shape["rim_top"]
    dr, dz = r_high-r_low, z_high-z_low
    length = (dr*dr + dz*dz) ** .5
    count = 168
    for index in range(count):
        theta = 2*pi*index/count
        c, s = cos(theta), sin(theta)
        radial = np.array([c,s,0.])
        up = np.array([0.,0.,1.])
        along = (dr*radial + dz*up)/length
        outward = (dz*radial - dr*up)/length
        if index % 7 == 0:
            first, last, width, material = .045, .955, .20, "alloy"
            label = "keystone flute"
        elif index % 2 == 0:
            first, last, width, material = .085, .915, .125, "steel"
            label = "flute"
        else:
            first, last, width, material = .10, .90, .085, "graphite"
            label = "recess flute"
        # Thin raised flutes: the beam is embedded in the ring except for
        # about a centimetre of relief, so it cannot inflate the silhouette.
        lower = radial*r_low + up*z_low + along*length*first + outward*.0005
        upper = radial*r_low + up*z_low + along*length*last + outward*.0005
        builder.beam(
            f"Rim radial slat {index+1:03d} • {label}",
            lower, upper, width, material=material, normal=outward, depth=.018
        )
    builder.group = previous_group


def add_details(builder, shape):
    """Add crown intakes, armature panels and surface services to the model."""
    _crown_panels(builder, shape)
    add_crown_hierarchy(builder, shape)
    _cup_vanes(builder, shape)
    add_cup_emitter_hardware(builder, shape)
    _rim_slats(builder, shape)
    add_rim_hardware(builder, shape)
    add_tower_base_details(builder, shape)
    arm_deck_kit(builder, shape)
    arm_bay_kit(builder, shape)
    arm_root_kit(builder, shape)
    arm_ventral_kit(builder, shape)
    arm_boot_kit(builder, shape)
    _deck_panels(builder, shape)
    _side_braces(builder, shape)
    add_shoulder_clamps(builder, shape)
    add_platform_details(builder, shape)
