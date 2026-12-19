"""M07: primary/secondary crown hierarchy and mechanical emitter internals."""

from math import cos, sin, pi, radians

import numpy as np

from geometry import Builder


def _at(angle, radius, tangent, height):
    return (cos(angle) * radius - sin(angle) * tangent,
            sin(angle) * radius + cos(angle) * tangent,
            height)


def _merge(temp, builder, name, material):
    vertices, faces, offset = [], [], 0
    for part in temp.parts:
        vertices.extend(part.vertices)
        faces.extend(tuple(index + offset for index in face) for face in part.faces)
        offset += len(part.vertices)
    if vertices:
        builder.mesh(name, vertices, faces, material)


def _exterior_radius(shape, height):
    radius = shape["crown_r"]
    top = shape["crown_top"]
    stations = ((top - 5.30, radius * 1.04), (top - 2.00, radius * 1.015),
                (top - 0.60, radius * 0.965), (top, radius * 0.91))
    for (z0, r0), (z1, r1) in zip(stations, stations[1:]):
        if height <= z1:
            fraction = max(0.0, (height - z0) / (z1 - z0))
            return r0 + (r1 - r0) * fraction
    return stations[-1][1]


def add_crown_hierarchy(builder, shape):
    """Seven primary bays get ladders/shear straps/copper runs; 14 get pods."""
    radius = shape["crown_r"]
    top = shape["crown_top"]
    knee = shape["deck_z"]
    bay_count = 21
    width = 2 * pi * radius * 0.77 / bay_count
    bottom = top - 5.16
    middle = top - 3.72
    brace_top = top - 1.72
    depth = radius * 0.027
    ladders = Builder()
    pipes = Builder()
    pods = Builder()
    pod_insets = Builder()
    rivets = Builder()
    for index in range(bay_count):
        angle = 2 * pi * (index + 0.5) / bay_count
        radial = np.array([cos(angle), sin(angle), 0.0])
        major = index % 3 == 0
        if major:
            major_index = index // 3 + 1
            side = -1 if major_index % 2 else 1
            def cp(tangent, height, offset):
                return _at(angle, _exterior_radius(shape, height) + depth * offset,
                           tangent, height)
            low = middle + .19
            high = brace_top - .085
            rung_a = side * width * .322
            rung_b = side * width * .218
            for rail_t in (rung_a, rung_b):
                ladders.beam(f"primary {major_index} ladder rail",
                             cp(rail_t, low, .292), cp(rail_t, high, .292),
                             .051, "alloy", normal=radial, depth=.060)
            for rung in range(7):
                h = low + (high - low) * (rung + .5) / 7
                ladders.beam(f"primary {major_index} ladder rung",
                             cp(rung_a, h, .326), cp(rung_b, h, .326),
                             .035, "steel", normal=radial, depth=.055)
            # Paired shear straps stand just proud of the existing diagonals.
            for sign in (-1, 1):
                upright = sign * width * .48
                p0 = cp(sign * width * .035, middle + .16, .285)
                q0 = cp(upright - sign * width * .075, brace_top - .16, .285)
                ladders.beam(f"primary {major_index} twin shear strap",
                             p0, q0, .043, "alloy", normal=radial, depth=.100)
            # One real copper service run per primary bay, kinked over the
            # upper truss and clipped behind the rail at both ends.
            pipe_t = -side * width * .325
            path_heights = (bottom + .34, middle + .11, brace_top - .06)
            path_points = [cp(pipe_t, h, .350) for h in path_heights]
            for k in range(len(path_points) - 1):
                pipes.cylinder(f"primary {major_index} copper conduit",
                               path_points[k], path_points[k + 1], .048,
                               "warm", 10)
            for point in (path_points[0], path_points[-1]):
                p = np.asarray(point)
                pipes.cylinder(f"primary {major_index} conduit gland",
                               p - radial * .035, p + radial * .055, .081,
                               "alloy", 10)
        else:
            # 14 secondary bays: a small hooded instrumentation pod on each
            # with an inset dark grille and two protruding alloy fins.
            side = -1 if index % 2 else 1
            h = top - 2.67 + .10 * ((index + 1) % 3 - 1)
            tangent = side * width * .228
            base_r = _exterior_radius(shape, h)
            # Recessed, flush-fitting housing: the fitted crown silhouette is
            # defined by the existing rails/louvres, so the instrument pod is
            # kept entirely inside that envelope instead of bolting a lamp on
            # top of it.
            core = _at(angle, base_r + depth * .480, tangent, h)
            pods.box(f"secondary bay pod {index+1:02d}",
                     core, (depth * .300, width * .205, .355),
                     angle, "alloy")
            outer = _at(angle, base_r + depth * .636, tangent, h)
            pod_insets.box(f"secondary bay pod {index+1:02d} inset",
                           outer, (depth * .026, width * .148, .230),
                           angle, "recess")
            for dz in (-.058, .058):
                pods.box(f"secondary bay pod {index+1:02d} louvre",
                         _at(angle, base_r + depth * .657, tangent, h + dz),
                         (depth * .018, width * .126, .025),
                         angle, "steel")
        # Rivet rows on the intake rail of every bay.  Merged into a single
        # mesh so visually small hardware does not inflate the object count.
        for tangent_fraction in (-.42, -.265, -.105, .105, .265, .42):
            h = middle + .02
            p = np.array(_at(angle, _exterior_radius(shape, h) + depth * .555,
                             tangent_fraction * width, h))
            rivets.cylinder(f"bay {index+1:02d} rail rivet",
                            tuple(p), tuple(p + radial * depth * .095),
                            .041, "steel", 8)
    _merge(ladders, builder, "Crown • primary bays ladder cages and twin straps", "alloy")
    _merge(pipes, builder, "Crown • primary bays copper service runs", "warm")
    _merge(pods, builder, "Crown • secondary bays hooded instrument pods", "alloy")
    _merge(pod_insets, builder, "Crown • secondary bay recessed vent insets", "recess")
    _merge(rivets, builder, "Crown • intake rail rivet batch", "steel")


def _wedge_blade(builder, shape, name, theta, fractions, widths, heights,
                 base_z, material):
    radius = shape["crown_r"]
    # Octagonal thick section: flat-ish underside, bevelled shoulders, crown.
    section = [(-.72, -1.0), (.72, -1.0), (1.0, -.55), (1.0, .45),
               (.56, 1.0), (-.56, 1.0), (-1.0, .45), (-1.0, -.55)]
    loops = []
    for fraction, half_width, half_height in zip(fractions, widths, heights):
        zc = base_z + half_height
        loops.append([_at(theta, radius * fraction, ns * half_width,
                          zc + nz * half_height) for ns, nz in section])
    builder.loft(name, loops, material)


def _petal_loop(shape, theta_center, half_angle, radius_factor, z, count=5):
    radius = shape["crown_r"] * radius_factor
    return [((radius * cos(theta_center + (-half_angle + 2 * half_angle * i / (count - 1)))),
             (radius * sin(theta_center + (-half_angle + 2 * half_angle * i / (count - 1)))),
             z) for i in range(count)]


def add_cup_emitter_hardware(builder, shape):
    """Seven primary wedge blades, 14 secondary blades, petals and jaws."""
    top = shape["crown_top"]
    radius = shape["crown_r"]
    floor = top - 4.2
    base_z = floor + .098
    primary_fractions = (.102, .20, .36, .51, .635, .702)
    primary_widths = (.230, .249, .187, .127, .070, .026)
    primary_heights = (.195, .285, .302, .232, .110, .037)
    for k in range(7):
        theta = 2 * pi * k / 7
        _wedge_blade(builder, shape, f"Cup emitter • primary wedge blade {k+1:02d}",
                     theta, primary_fractions, primary_widths, primary_heights,
                     base_z, "alloy")
    secondary_fractions = (.145, .245, .38, .50, .595, .663)
    secondary_widths = (.048, .083, .096, .077, .047, .019)
    secondary_heights = (.034, .091, .137, .116, .067, .026)
    secondary_number = 0
    for k in range(7):
        for step in (1, 2):
            theta = 2 * pi * k / 7 + step * pi / 21
            secondary_number += 1
            _wedge_blade(builder, shape,
                         f"Cup emitter • secondary wedge blade {secondary_number:02d}",
                         theta, secondary_fractions, secondary_widths,
                         secondary_heights, floor + .101, "emitter_cyan")

    # Fourteen segmented emitter petals in gaps adjacent to primary blades.
    petals = Builder()
    petal_in, petal_out = radius * .142, radius * .692
    petal_bottom, petal_top = floor + .146, floor + .205
    for k in range(7):
        primary_angle = 2 * pi * k / 7
        for side in (-1, 1):
            center = primary_angle + side * pi / 42
            half_angle = pi / 42 * .86
            inner = [((petal_in * cos(center + (-half_angle + 2 * half_angle * i / 4))),
                      (petal_in * sin(center + (-half_angle + 2 * half_angle * i / 4))),
                      z) for z in (petal_bottom,) for i in range(5)]
            outer = [((petal_out * cos(center + (-half_angle + 2 * half_angle * i / 6))),
                      (petal_out * sin(center + (-half_angle + 2 * half_angle * i / 6))),
                      z) for z in (petal_bottom,) for i in range(7)]
            # closed annular-sector outline; reverse outer arc for a simple
            # counter-clockwise convex-like polygon.
            bottom = inner + list(reversed(outer))
            top = [(x, y, petal_top) for x, y, _z in bottom]
            petals.loft(f"emitter petal {k+1}-{side:+d}", [bottom, top], "emitter_blue")
    _merge(petals, builder, "Cup emitter • 14 segmented floor petals", "emitter_blue")

    # Seven copper busbars in the remaining dark gaps between secondary blades.
    bars = Builder()
    for k in range(7):
        theta = 2 * pi * k / 7 + pi / 14
        p = (radius * .132 * cos(theta), radius * .132 * sin(theta), floor + .196)
        q = (radius * .701 * cos(theta), radius * .701 * sin(theta), floor + .196)
        bars.beam(f"emitter copper busbar {k+1}", p, q, .086,
                  "warm", depth=.056)
    _merge(bars, builder, "Cup emitter • 7 copper radial busbars", "warm")

    # Twenty-eight jaw clamps and their alloy caps around the outer gate ring.
    jaws = Builder()
    caps = Builder()
    for k in range(28):
        theta = 2 * pi * (k + .5) / 28
        center = _at(theta, radius * .715, 0, floor + .184)
        jaws.box(f"emitter jaw {k+1:02d}", center, (.205, .137, .218), theta, "graphite")
        caps.box(f"emitter jaw cap {k+1:02d}", _at(theta, radius * .716, 0, floor + .326),
                 (.135, .177, .074), theta, "alloy")
    _merge(jaws, builder, "Cup emitter • 28 clamp jaws", "graphite")
    _merge(caps, builder, "Cup emitter • 28 clamp caps", "alloy")
