"""M06: cooling grille hoods on the sloped crown-base shoulder.

Each of 21 hoods is a hollow, thick-walled trapezoidal housing whose foot is
embedded into the existing lathed dome.  The louvre blades and diagonal braces
are real geometry over a dark deep plate, not painted slot decals.
"""

from math import cos, sin, pi, radians

import numpy as np

from geometry import Builder


def _at(angle, radius, tangent, height):
    return (cos(angle) * radius - sin(angle) * tangent,
            sin(angle) * radius + cos(angle) * tangent,
            height)


def _dome_radius(z, shape):
    """Outer profile of the fitted lower tower dome at absolute height z."""
    d = shape["crown_r"]
    stations = [(shape["deck_z"] - 1.45, d * 1.20),
                (shape["deck_z"] + .70, d * 1.26),
                (shape["deck_z"] + 1.80, d * 1.18)]
    return float(np.interp(z, [p[0] for p in stations], [p[1] for p in stations]))


def _outline(half_height, bottom_width, top_width, bevel_bottom, bevel_top):
    z = half_height
    wb, wt = bottom_width, top_width
    cb, ct = bevel_bottom, bevel_top
    return [(-wb + cb, -z), (wb - cb, -z), (wb, -z + cb),
            (wt, z - ct), (wt - ct, z), (-wt + ct, z),
            (-wt, z - ct), (-wb, -z + cb)]


def _merge_temporary(temp, builder, name, material):
    vertices, faces = [], []
    offset = 0
    for part in temp.parts:
        vertices.extend(part.vertices)
        faces.extend(tuple(index + offset for index in face) for face in part.faces)
        offset += len(part.vertices)
    if vertices:
        builder.mesh(name, vertices, faces, material)


def _grille_insert(builder, shape, angle, z_center, half_height, bottom_width,
                   top_width, front_factor, slot, name):
    """Temporary Builder of horizontal louvre slats and diagonal stiffeners."""
    temp = Builder()
    radial = np.array([cos(angle), sin(angle), 0.0])
    for row in range(5):
        q = -0.72 + row * .36  # normalized height inside the front opening
        z_abs = z_center + half_height * front_factor * q
        radius = _dome_radius(z_abs, shape) + .285
        # Width of the tapered opening at this height, kept slightly inside
        # the inner walls so each blade seats into the frame.
        w = front_factor * (bottom_width + (top_width - bottom_width) * (q + 1) / 2)
        half = .925 * w
        p = _at(angle, radius, -half, z_abs)
        qpt = _at(angle, radius, half, z_abs)
        temp.beam(f"{name} • louvre {row+1}", p, qpt, .036,
                  "steel", normal=radial, depth=.070)
    # Some openings carry a diagonal gusset or X like the reference hoods.
    spans = []
    if slot == 1:
        spans = [(-.67, -.72, .67, .72), (.67, -.72, -.67, .72)]
    elif slot == 0:
        spans = [(-.64, -.72, .66, .72)]
    else:
        spans = [(.64, -.72, -.66, .72)]
    for index, (s0, q0, s1, q1) in enumerate(spans):
        z0 = z_center + half_height * front_factor * q0
        z1 = z_center + half_height * front_factor * q1
        w0 = front_factor * (bottom_width + (top_width - bottom_width) * (q0 + 1) / 2)
        w1 = front_factor * (bottom_width + (top_width - bottom_width) * (q1 + 1) / 2)
        r0 = _dome_radius(z0, shape) + .245
        r1 = _dome_radius(z1, shape) + .245
        p = _at(angle, r0, s0 * w0, z0)
        qpt = _at(angle, r1, s1 * w1, z1)
        temp.beam(f"{name} • diagonal {index+1}", p, qpt, .070,
                  "steel", normal=radial, depth=.080)
    _merge_temporary(temp, builder, f"{name} • louvre and diagonal insert", "steel")


def add_tower_base_details(builder, shape):
    """21 recessed trapezoidal cooling hoods in the seven inter-arm bays."""
    previous_group = builder.group
    builder.group = "engine"
    count = 0
    for bay in range(7):
        mid_angle = 2.0 * pi * (bay + .5) / 7.0 + radians(-.35)
        for slot, offset_deg in enumerate((-10.15, 0.0, 10.15)):
            count += 1
            angle = mid_angle + radians(offset_deg)
            name = f"Tower base cooling grille {count:02d}"
            scale_width = 1.0 if slot == 1 else .92
            scale_height = 1.0 if slot == 1 else .905
            z_center = 12.11 + (.045 if slot == 1 else -.015)
            half_height = .965 * scale_height
            bottom_width = .755 * scale_width
            top_width = 1.070 * scale_width
            bevel_bottom = .090 * scale_width
            bevel_top = .135 * scale_width
            outline = _outline(half_height, bottom_width, top_width,
                               bevel_bottom, bevel_top)
            # Front rim sits proud of the dome.  Back rim is embedded in the
            # fitted lathe; inner walls lead down to the dark deep plate.
            sf = .735
            sb = .605
            front_outer, front_inner, back_outer, back_inner = [], [], [], []
            for s, dz in outline:
                z = z_center + dz
                dome = _dome_radius(z, shape)
                front_outer.append(_at(angle, dome + .395, s, z))
                front_inner.append(_at(angle, dome + .375, s * sf, z_center + dz * sf))
                back_outer.append(_at(angle, dome - .060, s * 1.035, z_center + dz * 1.035))
                back_inner.append(_at(angle, dome + .080, s * sb, z_center + dz * sb))
            # 0..7 front outer, 8..15 front inner, 16..23 back outer, 24..31 back inner
            vertices = front_outer + front_inner + back_outer + back_inner
            faces = []
            for i in range(8):
                j = (i + 1) % 8
                fo, fj = i, j
                fio, fij = 8 + i, 8 + j
                bo, boj = 16 + i, 16 + j
                bio, bij = 24 + i, 24 + j
                # front lip, thick outer casing, inner funnel, closing rear rim
                faces.append((fo, fj, fij, fio))
                faces.append((fo, bo, boj, fj))
                faces.append((fio, fij, bij, bio))
                faces.append((bo, bio, bij, boj))
            builder.mesh(f"{name} • hollow frame", vertices, faces, "alloy")
            # Dark deep plate closes the bottom of the funnel.  Slightly
            # in front of its rim so no coincident faces z-fight.
            plate = []
            for i, (s, dz) in enumerate(outline):
                z = z_center + dz * sb
                dome = _dome_radius(z, shape)
                plate.append(_at(angle, dome + .085, s * sb * .995, z))
            builder.mesh(f"{name} • recessed dark plate", plate, [tuple(range(8))], "recess")
            _grille_insert(builder, shape, angle, z_center, half_height,
                           bottom_width, top_width, sf, slot, name)
    builder.group = previous_group
