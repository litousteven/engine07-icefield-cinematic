"""Mechanical details shared by the seven radial arms and annular crown."""

from math import cos, pi, sin

import numpy as np

from geometry import deck_height, arm_angle_at, arm_floor, arm_height, arm_stations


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
            strut("diagonal", (0, middle), (upright, brace_top), width * 0.045, plate)
            strut("diagonal", (upright, middle), (0, brace_top), width * 0.036, steel)
            for fin_index in range(3):
                tangent = side * width * (0.10 + fin_index * 0.13)
                strut("parapet rib", (tangent, brace_top), (tangent, cap_top),
                      width * 0.035, plate)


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


def add_details(builder, shape):
    """Add crown intakes, armature panels and surface services to the model."""
    _crown_panels(builder, shape)
    _deck_panels(builder, shape)
    _side_braces(builder, shape)
    add_shoulder_clamps(builder, shape)
