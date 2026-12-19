"""M08: segmented armour blocks on the inner bevel and landing saddles.

The first shallow treatment on the outer flat annulus still lifted the ring
crest in the oblique silhouette.  The accepted design therefore moves the
real relief onto the inward-facing fitted bevel below the crest, where it is
inside the silhouette but fully visible from the overhead camera.
"""

from math import cos, sin, pi, sqrt

from geometry import Builder, arm_angle_at
from tower_detail import _merge_temporary


def _at(angle, radius, tangent, height):
    return (cos(angle) * radius - sin(angle) * tangent,
            sin(angle) * radius + cos(angle) * tangent,
            height)


class _Bevel:
    """Linear radial-z surface of the existing inner retaining-ring slope."""

    def __init__(self, shape):
        self.r_inner = shape["rim_inner"]
        self.z_inner = shape["rim_inner_z"]
        self.r_outer = shape["rim_chamfer"] - .73
        self.z_outer = shape["rim_top"]
        self.slope = (self.z_outer - self.z_inner) / (self.r_outer - self.r_inner)
        length = sqrt(1.0 + self.slope * self.slope)
        # Outward normal of the solid ring at this clockwise inner bevel.
        self.nr = -self.slope / length
        self.nz = 1.0 / length

    def surface(self, radius):
        return self.z_inner + self.slope * (radius - self.r_inner)

    def point(self, theta, radius, tangent, offset):
        return _at(theta, radius + self.nr * offset, tangent,
                   self.surface(radius) + self.nz * offset)


def _pad(builder, bevel, name, theta, radial_center, radial_half, tangent_half,
         thickness, corner_r, corner_t, base_offset, material):
    w, t = radial_half, tangent_half
    cr, ct = corner_r, corner_t
    outline = [(-w + cr, -t), (w - cr, -t), (w, -t + ct), (w, t - ct),
               (w - cr, t), (-w + cr, t), (-w, t - ct), (-w, -t + ct)]
    loops = []
    for offset in (base_offset, base_offset + thickness):
        loops.append([bevel.point(theta, radial_center + ds, dt, offset)
                      for ds, dt in outline])
    builder.loft(name, loops, material)


def add_rim_hardware(builder, shape):
    previous_group = builder.group
    builder.group = "rim"
    bevel = _Bevel(shape)
    pools = {"alloy": Builder(), "steel": Builder(), "ceramic": Builder(),
             "graphite": Builder(), "recess": Builder(), "bolts": Builder(),
             "anchors": Builder(), "anchor_insets": Builder()}
    radial_center = 46.055
    for k in range(28):
        theta = 2.0 * pi * (k + .5) / 28.0
        if k % 4 == 0:
            material, thickness, radial_half, tangent_half = "ceramic", .066, .365, 4.08
            cr, ct = .080, .31
        elif k % 4 == 2:
            material, thickness, radial_half, tangent_half = "steel", .050, .335, 3.82
            cr, ct = .090, .34
        elif k % 4 == 3:
            material, thickness, radial_half, tangent_half = "graphite", .038, .300, 3.68
            cr, ct = .072, .30
        else:
            # Every fourth interval is left as a deliberate expansion gap:
            # a full-width alloy pad here would sit exactly on the oblique
            # silhouette crest and was measured to regress the mask.
            continue
        name = f"rim bevel pad {k+1:02d}"
        _pad(pools[material], bevel, name, theta, radial_center, radial_half,
             tangent_half, thickness, cr, ct, -.004, material)
        top = -.004 + thickness
        # The darker graphite covers get a short raised alloy inspection
        # handle strip; bright alloy pads get a narrow recessed dark slot.
        if material == "graphite":
            pools["alloy"].box(
                f"{name} pull handle",
                bevel.point(theta, radial_center + .015, 0, top + .010),
                (.235, .245, .020), theta, "alloy")
        elif material in ("alloy", "steel"):
            pools["recess"].box(
                f"{name} recessed slot insert",
                bevel.point(theta, radial_center - .012, 0, top + .0035),
                (.135, tangent_half * .66, .006), theta, "recess"
            )
        # Two hex anchors per pad, oriented along the bevel normal.
        for dt in (-tangent_half * .61, tangent_half * .61):
            p = bevel.point(theta, radial_center + .015, dt, top - .004)
            q = bevel.point(theta, radial_center + .015, dt, top + .024)
            pools["bolts"].cylinder(f"{name} hex anchor", p, q, .074, "alloy", 6)
    # Landing saddles / receiving sockets above the seven arm azimuths.
    for arm in range(7):
        theta = arm_angle_at(shape, arm, 47.0)
        axle = f"landing saddle {arm+1:02d}"
        _pad(pools["anchors"], bevel, axle, theta, radial_center + .015,
             .405, 2.28, .118, .118, .39, -.004, "alloy")
        top = -.004 + .118
        _pad(pools["anchor_insets"], bevel, axle + " wear strip", theta,
             radial_center + .012, .285, 1.78, .010, .080, .32, top - .002,
             "graphite")
        for dt in (-1.54, 1.54):
            for dr in (-.20, .20):
                p = bevel.point(theta, radial_center + dr, dt, top - .004)
                q = bevel.point(theta, radial_center + dr, dt, top + .032)
                pools["bolts"].cylinder(axle + " locking stud", p, q, .090, "steel", 8)
        for dr in (-.105, .105):
            p = bevel.point(theta, radial_center + dr, 0, top + .004)
            q = bevel.point(theta, radial_center + dr, 0, top + .030)
            pools["bolts"].cylinder(axle + " kingpin cap", p, q, .153, "alloy", 12)
    for key, material, name in (
        ("alloy", "alloy", "Rim • bevel alloy armour pads and handles"),
        ("steel", "steel", "Rim • bevel steel armour pads"),
        ("ceramic", "ceramic", "Rim • bevel heavy ceramic keystone pads"),
        ("graphite", "graphite", "Rim • bevel graphite service covers"),
        ("recess", "recess", "Rim • bevel dark slot inserts"),
        ("bolts", "alloy", "Rim • bevel hex anchors and locking pins"),
        ("anchors", "alloy", "Rim • bevel landing saddle housings"),
        ("anchor_insets", "graphite", "Rim • bevel saddle wear strips"),
    ):
        _merge_temporary(pools[key], builder, name, material)
    builder.group = previous_group
