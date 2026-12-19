"""M05: deterministic feather-ice height fields for the seven snow bays.

The snow is real, smooth-shaded polar mesh geometry, not an image decal or
bump material.  Each bay carries a fan of curved fronds with pinnae; ridges
rise above a gently drifted packed-snow bed.  The mesh stays under the
fitted arms/ring and inside the existing display foundation radius.
"""

from math import cos, sin, pi, sqrt

import numpy as np


R0 = 13.0
R1 = 45.18
RADIAL_ROWS = 156
ANGULAR_COLUMNS = 184
SNOW_SEED = 780031


def _splat_ridge(ridge, xx, yy, p, q, sigma, amplitude):
    """Max-combine one tapered Gaussian ridge segment on a polar grid."""
    if amplitude <= 1e-5 or sigma <= 1e-4:
        return
    px, py = float(p[0]), float(p[1])
    qx, qy = float(q[0]), float(q[1])
    vx, vy = qx - px, qy - py
    length2 = vx * vx + vy * vy
    if length2 <= 1e-12:
        return
    margin = 3.1 * sigma
    mask = ((xx >= min(px, qx) - margin) & (xx <= max(px, qx) + margin) &
            (yy >= min(py, qy) - margin) & (yy <= max(py, qy) + margin))
    if not mask.any():
        return
    xs, ys = xx[mask], yy[mask]
    t = ((xs - px) * vx + (ys - py) * vy) / length2
    t = np.clip(t, 0.0, 1.0)
    dx = xs - (px + t * vx)
    dy = ys - (py + t * vy)
    contribution = amplitude * np.exp(-(dx * dx + dy * dy) / (2.0 * sigma * sigma))
    ridge[mask] = np.maximum(ridge[mask], contribution)


def _frond_polyline(root, beta, length, bend, count=17):
    t = np.linspace(0.0, 1.0, count)
    heading = beta * (1.0 - bend * t)
    ds = length / (count - 1.0)
    xs = [float(root[0])]
    ys = [float(root[1])]
    for i in range(count - 1):
        theta = 0.5 * (heading[i] + heading[i + 1])
        xs.append(xs[-1] + ds * cos(theta))
        ys.append(ys[-1] + ds * sin(theta))
    return np.column_stack([xs, ys]), heading


def _snow_bay(seed):
    rng = np.random.default_rng(seed)
    radii = np.linspace(R0, R1, RADIAL_ROWS)
    offsets = np.linspace(-pi / 7.0, pi / 7.0, ANGULAR_COLUMNS)
    rr, dd = np.meshgrid(radii, offsets, indexing="ij")
    xx = rr * np.cos(dd)
    yy = rr * np.sin(dd)
    t = (rr - R0) / (R1 - R0)

    # Uneven, gently drifted snow platform.  Taper to zero at the inner seam
    # so it meets the existing foundation without an exposed cliff.
    inner_fade = np.clip((rr - R0) / 1.15, 0.0, 1.0) ** 1.35
    phase = rng.uniform(0.0, 2.0 * pi)
    base = (
        0.105 + 0.135 * t
        + 0.050 * np.sin((2.15 + .17 * rng.random()) * pi * t + phase)
        + 0.030 * np.sin(8.3 * dd + phase * .57) * np.sin(pi * t)
    )
    base = np.clip(base, 0.025, None) * inner_fade
    ridge = np.zeros_like(rr)

    # Root sits inside the inner third of the bay.  Each arm adds a small
    # deterministic variation so the seven fans differ without looking noisy.
    r_root = 21.6 + rng.uniform(-1.7, 1.8)
    y_root = rng.uniform(-2.5, 2.5)
    root = (sqrt(max(1.0, r_root * r_root - y_root * y_root)), y_root)
    dxroot, dyroot = xx - root[0], yy - root[1]
    mound = 0.29 * np.exp(-(dxroot * dxroot + dyroot * dyroot) / (2.0 * 2.05 ** 2))
    frond_count = 13
    bias = -np.arcsin(np.clip(y_root / r_root, -.9, .9)) * .52
    beta_center = bias + rng.uniform(-.14, .11)
    spread = rng.uniform(1.05, 1.23)  # +/-60..70 degrees fan
    beta_values = beta_center + spread * np.linspace(-1.0, 1.0, frond_count)
    beta_values += rng.normal(0.0, .028, frond_count)

    for frond_index, beta in enumerate(beta_values):
        outward = np.array([cos(beta), sin(beta)])
        projection = root[0] * outward[0] + root[1] * outward[1]
        discriminant = projection * projection + R1 * R1 - (root[0] ** 2 + root[1] ** 2)
        reach = max(8.0, -projection + sqrt(max(1.0, discriminant)))
        length = min(reach * rng.uniform(.79, .985), reach)
        bend = rng.uniform(.17, .54)
        points, headings = _frond_polyline(root, beta, length, bend)
        central_weight = 1.0 - .35 * abs(beta - beta_center) / spread
        sigma_root = rng.uniform(.102, .152)
        amp_root = rng.uniform(.245, .355) * central_weight
        # Continuous bent rachis ridge
        for i in range(len(points) - 1):
            f = (i + .5) / (len(points) - 1)
            sigma = sigma_root * (1.0 - .58 * f) + .018
            amplitude = amp_root * (1.0 - .48 * f)
            _splat_ridge(ridge, xx, yy, points[i], points[i + 1], sigma, amplitude)
        # Feather pinnae on both sides of the curved rachis, angled forward.
        barb_count = 13
        barbs_t = np.linspace(.095, .945, barb_count)
        alpha_base = np.deg2rad(rng.uniform(43.0, 56.0))
        barb_scale = rng.uniform(.083, .126)
        for station_index, ts in enumerate(barbs_t):
            tf = ts * (len(points) - 1)
            lo = min(int(np.floor(tf)), len(points) - 2)
            fraction = tf - lo
            anchor = points[lo] * (1.0 - fraction) + points[lo + 1] * fraction
            tangent = headings[lo] * (1.0 - fraction) + headings[lo + 1] * fraction
            sin_shape = max(.07, sin(pi * ts))
            barb_length = length * barb_scale * (sin_shape ** .55)
            for sign in (-1.0, 1.0):
                # A little deterministic left/right variation; same density
                # every bay but not copy-pasted geometry.
                angle = alpha_base * (0.93 + .11 * sin(station_index * 1.73 + frond_index * .83 + sign))
                curl = rng.uniform(.14, .43)
                pts = [anchor]
                for u in range(1, 4):
                    uu = u / 3.0
                    theta = tangent + sign * angle * (1.0 - curl * (uu - .5))
                    review = pts[-1] + (barb_length / 3.0) * np.array([cos(theta), sin(theta)])
                    pts.append(review)
                sigma_b = rng.uniform(.055, .078) * (1.0 - .25 * ts)
                amp_b = amp_root * rng.uniform(.43, .69) * (sin_shape ** .34) * (1.0 - .24 * ts)
                for i in range(3):
                    u0 = i / 3.0
                    fade = 1.0 - .32 * (u0 + .17)
                    _splat_ridge(ridge, xx, yy, pts[i], pts[i + 1],
                                 sigma_b * fade + .010, amp_b * fade)
    height = base + mound * inner_fade + ridge
    return rr, dd, height, ridge


def _band_mesh(fields, cell_band):
    """Submit only faces of one tonal band with compact local vertices."""
    all_vertices, faces = fields
    used = {}
    band_vertices = []
    band_faces = []
    for i, j in cell_band:
        ids = []
        for key in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
            if key not in used:
                used[key] = len(band_vertices)
                band_vertices.append(all_vertices[key])
            ids.append(used[key])
        band_faces.append(tuple(ids))
    return band_vertices, band_faces


def add_icefield_details(builder, shape):
    """Append seven bays (3 tonal bands each) to the recessed plinth group."""
    previous_group = builder.group
    builder.group = "plinth"
    for bay in range(7):
        rr, dd, height, ridge = _snow_bay(SNOW_SEED + 131 * bay)
        mid_angle = 2.0 * pi * (bay + .5) / 7.0
        cm, sm = cos(mid_angle), sin(mid_angle)
        vertices = {}
        for i, radius in enumerate(np.linspace(R0, R1, RADIAL_ROWS)):
            for j, offset in enumerate(np.linspace(-pi / 7.0, pi / 7.0, ANGULAR_COLUMNS)):
                local_x = radius * cos(offset)
                local_y = radius * sin(offset)
                vertices[(i, j)] = (local_x * cm - local_y * sm,
                                    local_x * sm + local_y * cm,
                                    .02 + float(height[i, j]))
        # Determine a tonal band per quad from the geometric ridge strength.
        bands = {"ice_ridge": [], "snow_packed": [], "snow": []}
        for i in range(RADIAL_ROWS - 1):
            for j in range(ANGULAR_COLUMNS - 1):
                value = .25 * (ridge[i, j] + ridge[i + 1, j] + ridge[i + 1, j + 1] + ridge[i, j + 1])
                if value >= .103:
                    bands["ice_ridge"].append((i, j))
                elif value >= .033:
                    bands["snow_packed"].append((i, j))
                else:
                    bands["snow"].append((i, j))
        for material in ("snow", "snow_packed", "ice_ridge"):
            if not bands[material]:
                continue
            verts, faces = _band_mesh((vertices, None), bands[material])
            builder.mesh(
                f"Basin bay {bay+1} • {material} relief sheet",
                verts, faces, material, smooth=True
            )
    builder.group = previous_group
