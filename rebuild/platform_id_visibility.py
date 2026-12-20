"""Render G5 diagnostic object-ID masks for Platform* authored geometry.

Run in Blender on a candidate .blend:
  blender -b candidate.blend --python rebuild/platform_id_visibility.py -- \
     --out-dir /abs/path/idvis-trial35 --label trial35

Every non-platform mesh is assigned a black emission surface (it still
occludes), while authored platform meshes get one flat emission colour per
subsystem. Three existing scenes (low, three-quarter, overhead) are rendered
with film transparency, standard view, no lighting/denoising. This produces
diagnostic visibility only; it is not a human coverage signoff.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy


PALETTE = {
    "crown_armor_petals": (1.0, .05, .40),
    "radiator_bands": (0.0, .75, 1.0),
    "gothic_buttresses": (1.0, .80, .0),
    "cooling_cowls_and_flyers": (.10, 1.0, .10),
    "roof_exchanger_outer_grilles": (.10, .25, 1.0),
    "rim_compressor_intake_grilles": (0.0, 1.0, .50),
    "outer_shoulder_face_grilles": (1.0, .30, 0.0),
    "shoulder_pipe_bundles": (.65, .10, 1.0),
    "other_roof_machinery": (1.0, 1.0, 1.0),
    "underside_subsystem": (.45, .25, .08),
    "crown_ring_carriers_and_turntable": (.50, .50, .50),
    "other_platform": (.85, .55, .65),
}


def category(name):
    n = name.lower()
    if "petal" in n or "crown armor" in n:
        return "crown_armor_petals"
    if "radiator" in n or "lower turret radial cooling" in n:
        return "radiator_bands"
    if "bay housing outer-face" in n:
        return "roof_exchanger_outer_grilles"
    if "outer shoulder face" in n:
        return "outer_shoulder_face_grilles"
    if "rim compressor outer-face" in n:
        return "rim_compressor_intake_grilles"
    if "heavy shoulder pipe bundles" in n or "pipe bundle elbows" in n:
        return "shoulder_pipe_bundles"
    if "cooling cowl" in n or "flying buttress" in n or "heavy flying buttress" in n:
        return "cooling_cowls_and_flyers"
    if "bay roof" in n:
        return "other_roof_machinery"
    if "underside" in n:
        return "underside_subsystem"
    if "gothic" in n:
        return "gothic_buttresses"
    if "turntable" in n or "crown-seat" in n or "stepped" in n:
        return "crown_ring_carriers_and_turntable"
    return "other_platform"


def emission(name, rgb, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args(argv)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    palette_mats = {k: emission("G5_ID_" + k, v) for k, v in PALETTE.items()}
    black = emission("G5_ID_occluder_black", (0.0, 0.0, 0.0))
    counts = {}
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        cat = category(o.name) if o.name.startswith("Platform") else None
        if cat:
            counts[cat] = counts.get(cat, 0) + 1
            m = palette_mats[cat]
        else:
            m = black
        o.data.materials.clear()
        o.data.materials.append(m)
    views = []
    for sc in sorted(bpy.data.scenes, key=lambda s: s.name):
        lname = sc.name.lower()
        key = ("low" if "low" in lname else "overhead" if "overhead" in lname
               else "threequarter" if "three-quarter" in lname else lname)
        bpy.context.window.scene = sc
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 1
        sc.cycles.use_denoising = False
        sc.cycles.max_bounces = 0
        sc.cycles.diffuse_bounces = 0
        sc.cycles.glossy_bounces = 0
        sc.cycles.transparent_max_bounces = 0
        sc.render.film_transparent = True
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.image_settings.color_depth = "8"
        sc.render.image_settings.compression = 30
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.render.filepath = str(out / ("idvis-" + key + ".png"))
        bpy.ops.render.render(write_still=True, scene=sc.name)
        views.append({"key": key, "scene": sc.name,
                      "width": sc.render.resolution_x, "height": sc.render.resolution_y,
                      "file": "idvis-" + key + ".png"})
        print("IDVIS_VIEW", key, sc.name, sc.render.resolution_x, sc.render.resolution_y)
    meta = {"schema": "m10-platform-id-visibility-mask-v1", "label": args.label,
            "source_file": bpy.data.filepath, "claimed_gate_pass": False,
            "status": "DIAGNOSTIC_ID_MASKS_ONLY_NOT_G5_OR_HUMAN_SIGNOFF",
            "encoding": "linear emission colours, Standard view, film transparent; RGB=palette, A=visibility",
            "palette_linear_emission": PALETTE, "nonplatform_occluders": "black emission",
            "platform_object_counts_by_category": counts, "views": views}
    (out / "idvis-meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("IDVIS_DONE", json.dumps({"label": args.label, "counts": counts, "views": len(views)}))


if __name__ == "__main__":
    main()
