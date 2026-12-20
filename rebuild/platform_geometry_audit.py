"""Raw independent geometry audit for authored *Platform* objects.

Run inside Blender on a saved candidate .blend:
  blender -b candidate.blend --python rebuild/platform_geometry_audit.py -- \
      --out verification/platform/geometry-audit/trial35-raw.json --label trial35

This reports measured mesh facts only.  It does not invent a G4 PASS: the
acceptance thresholds for absolute geometry have not yet been frozen from a
positive/negative calibration set.  Mesh attributes are computed in world
space from the saved objects (not from the optical render).
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector


def quantile(values, q):
    if not values:
        return None
    vals = sorted(values)
    return float(vals[min(len(vals) - 1, max(0, int(round(q * (len(vals) - 1)))))])


def entropy_from_area(area_by_key):
    total = sum(area_by_key.values())
    if total <= 0:
        return None
    h = -sum((a / total) * math.log(a / total) for a in area_by_key.values() if a > 0)
    return {"bits": h, "effective_bins": math.exp(h), "occupied_bins": len(area_by_key)}


def analyse(objs):
    total_area = 0.0
    total_vertices = 0
    total_polys = 0
    total_tris = 0
    normal_bins = defaultdict(float)
    elevation = defaultdict(float)
    horiz = 0.0
    vert = 0.0
    sloped = 0.0
    max_area = 0.0
    areas = []
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    for obj in objs:
        me = obj.data
        mw = obj.matrix_world
        total_vertices += len(me.vertices)
        total_polys += len(me.polygons)
        for poly in me.polygons:
            a = float(poly.area)
            # Assume rigid/unscaled platform objects, but scale area by world
            # basis determinant magnitude for correctness.
            det = abs(mw.to_3x3().determinant())
            a *= det
            total_area += a
            total_tris += max(0, len(poly.vertices) - 2)
            max_area = max(max_area, a)
            if a >= .01:
                areas.append(a)
            n = (mw.to_3x3() @ poly.normal).normalized()
            # Area-weighted orientation distribution. Bins are directional,
            # not an assertion about whether faces should exist.
            key = (round(n.x * 5), round(n.y * 5), round(n.z * 5))
            normal_bins[key] += a
            c = mw @ poly.center
            elevation[round(c.z / .25) * .25] += a
            if abs(n.z) >= .95:
                horiz += a
            elif abs(n.z) <= .10:
                vert += a
            else:
                sloped += a
        for v in me.vertices:
            w = mw @ v.co
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    # Layers are height slabs carrying at least 0.5% of measured surface.
    sig_layers = sorted(z for z, a in elevation.items() if a >= total_area * .005)
    return {
        "objects": len(objs),
        "vertices": total_vertices,
        "polygons": total_polys,
        "triangles_equivalent": total_tris,
        "surface_area_world_units_squared": round(total_area, 4),
        "bounds_world_min": [round(v, 4) for v in lo],
        "bounds_world_max": [round(v, 4) for v in hi],
        "area_weighted_normal_bins": entropy_from_area(normal_bins),
        "normal_bins_definition": "unit normal components rounded to 0.2 in [-1,1]",
        "orientation_area_fraction": {
            "horizontal_abs_nz_ge_0.95": round(horiz / total_area, 4) if total_area else None,
            "vertical_abs_nz_le_0.10": round(vert / total_area, 4) if total_area else None,
            "sloped_intermediate": round(sloped / total_area, 4) if total_area else None,
        },
        "polygon_area": {
            "max_single_face": round(max_area, 5),
            "quantiles_over_0.01m2_q50_q90_q99": [
                quantile(areas, .50), quantile(areas, .90), quantile(areas, .99)
            ],
            "area_fraction_faces_ge_1m2": round(sum(a for a in areas if a >= 1.0) / total_area, 4),
            "area_fraction_faces_ge_2m2": round(sum(a for a in areas if a >= 2.0) / total_area, 4),
        },
        "elevation": {
            "0.25m_bin_count": len(elevation),
            "bins_with_ge_0.5_percent_surface_area": len(sig_layers),
            "min_significant_z": min(sig_layers) if sig_layers else None,
            "max_significant_z": max(sig_layers) if sig_layers else None,
            "area_fraction_highest_slab": round(max(elevation.values()) / total_area, 4) if elevation else None,
        },
        "limitations": [
            "Raw mesh facts only; no frozen G4 thresholds and no PASS claimed.",
            "Does not yet measure local depth variance, minimum plate thickness, connected solid separation, true openness of each slot, or suspended thin-sheet ratio.",
            "Polygon area is a diagnostic of plain flat faces, not by itself proof of fake detail.",
            "World bounds are authored world coordinates, corners may be chamfered.",
        ],
    }


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args(argv)
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Platform")]
    under = [o for o in meshes if "underside" in o.name.lower()]
    groups = {}
    keywords = {
        "underside_subsystem": "underside",
        "cooling_cowls": "cooling cowl",
        "main_exchanger_outer_faces": "housing outer-face",
        "rim_compressor_outer_faces": "rim compressor outer-face",
        "outer_shoulder_face_grilles": "outer shoulder face",
        "shoulder_pipe_bundles": "shoulder pipe bundle",
        "crown_petals": "petal",
        "crown_radiator_bands": "radiator",
        "gothic_buttresses": "buttress",
    }
    for key, kw in keywords.items():
        sel = [o for o in meshes if kw in o.name.lower()]
        if sel:
            groups[key] = analyse(sel)
    result = {
        "schema": "m10-platform-geometry-audit-raw-v1",
        "label": args.label,
        "file": bpy.data.filepath,
        "claimed_gate_pass": False,
        "status": "RAW_DIAGNOSTIC_ONLY_NOT_G4_SIGNOFF",
        "scene_mesh_object_total": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "platform_object_prefix": "Platform",
        "all_authored_platform": analyse(meshes) if meshes else None,
        "groups": groups,
    }
    out = Path(args.out)
    # Blender's script cwd may differ from repo; caller supplies absolute path.
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("GEOMETRY_RAW", json.dumps({
        "label": args.label,
        "objects": len(meshes),
        "surface_area": result["all_authored_platform"]["surface_area_world_units_squared"] if meshes else 0,
        "groups": {k: v["objects"] for k, v in groups.items()},
    }))


if __name__ == "__main__":
    main()
