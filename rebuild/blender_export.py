"""Build the camera-matched engine in Blender and optionally render PNGs.

Example from the project root:
    ./run --python-exit-code 1 -P rebuild/blender_export.py -- --render both
"""

import argparse
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector


FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER))
from geometry import build  # noqa: E402


VIEWS = {
    "top": ("01 | Overhead", "image-1.png", True),
    "oblique": ("02 | Three-quarter", "image-2.png and image-4.png", True),
    "front": ("03 | Low close view", "image-3.png", False),
}

GROUP_NAMES = {
    "engine": "Engine | Drum and seven structural arms",
    "rim": "Engine | Retaining ring",
    "plinth": "Engine | Recessed display floor",
    "detail": "Engine | Plating, braces and conduits",
}

# M09 appearance palette (linear RGB base colour, roughness, metallic).
# Grey-diagnostic renders keep using the exact pre-M09 neutral values below.
GREY_MATERIALS = {
    "steel": ((0.33, 0.36, 0.38), 0.44, 0.30),
    "alloy": ((0.50, 0.52, 0.52), 0.39, 0.25),
    "graphite": ((0.17, 0.18, 0.19), 0.47, 0.21),
    "recess": ((0.035, 0.04, 0.046), 0.58, 0.10),
    "foundation": ((0.25, 0.26, 0.27), 0.76, 0.08),
    "warm": ((0.42, 0.15, 0.042), 0.47, 0.14),
    "ceramic": ((0.64, 0.66, 0.67), 0.46, 0.15),
    # Packed snow and exposed blue-grey ice ridges for the seven snow bays.
    "snow": ((0.47, 0.52, 0.56), 0.82, 0.00),
    "snow_packed": ((0.265, 0.315, 0.36), 0.78, 0.00),
    "ice_ridge": ((0.075, 0.105, 0.135), 0.66, 0.00),
}

MATERIALS = {
    "steel": ((0.155, 0.185, 0.215), 0.42, 0.55),
    "alloy": ((0.285, 0.305, 0.295), 0.40, 0.48),
    "graphite": ((0.060, 0.070, 0.082), 0.50, 0.34),
    "recess": ((0.014, 0.018, 0.023), 0.62, 0.16),
    "foundation": ((0.105, 0.122, 0.134), 0.76, 0.08),
    "warm": ((0.315, 0.102, 0.028), 0.36, 0.62),
    "ceramic": ((0.395, 0.390, 0.345), 0.47, 0.16),
    "snow": ((0.360, 0.400, 0.435), 0.86, 0.00),
    "snow_packed": ((0.190, 0.235, 0.275), 0.80, 0.00),
    "ice_ridge": ((0.045, 0.068, 0.092), 0.66, 0.00),
    # Layered fusion aperture: dark glass rim, blue petals, cyan secondary
    # vanes and a near-white central core.  Emission strength remains modest
    # so the metal blades and copper busbars stay readable.
    "emitter_core": ((0.010, 0.025, 0.050), 0.28, 0.22),
    "emitter_blue": ((0.015, 0.060, 0.180), 0.23, 0.00),
    "emitter_cyan": ((0.020, 0.165, 0.320), 0.20, 0.00),
    "emitter_white": ((0.520, 0.740, 0.900), 0.20, 0.00),
}

EMISSION = {
    "emitter_core": ((0.006, 0.050, 0.110), 0.65),
    "emitter_blue": ((0.025, 0.250, 0.950), 4.2),
    "emitter_cyan": ((0.060, 0.560, 1.000), 3.6),
    "emitter_white": ((0.680, 0.890, 1.000), 6.5),
}

# Procedural wear/grain networks used only in the coloured M09 appearance.
# name: dark colour, light colour, noise scale, detail, distortion,
#       roughness, bump strength, bump distance.
TEXTURE = {
    "steel": ((.085, .105, .130), (.225, .245, .265), 28, 3.2, .25, .44, .26, .035),
    "alloy": ((.165, .180, .190), (.395, .405, .370), 17, 3.0, .32, .40, .20, .024),
    "graphite": ((.028, .034, .041), (.105, .116, .126), 34, 3.4, .30, .50, .24, .035),
    "recess": ((.008, .011, .014), (.028, .034, .040), 22, 2.6, .25, .62, .16, .030),
    "foundation": ((.052, .065, .076), (.170, .185, .190), 9, 3.0, .45, .78, .28, .055),
    "warm": ((.140, .085, .046), (.475, .205, .060), 19, 3.0, .58, .36, .19, .020),
    "ceramic": ((.235, .250, .220), (.510, .490, .420), 13, 3.5, .42, .49, .22, .028),
    "snow": ((.300, .340, .375), (.440, .485, .500), 7, 4.0, .36, .86, .20, .045),
}

GREY_MAP = {
    "emitter_core": "recess",
    "emitter_blue": "steel",
    "emitter_cyan": "steel",
    "emitter_white": "alloy",
}


def parse_arguments():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=FOLDER / "fit.json")
    parser.add_argument("--output", type=Path, default=FOLDER / "Engine07-Rebuild.blend")
    parser.add_argument("--render", choices=["none", "preview", "mask", "both"], default="none")
    parser.add_argument("--render-dir", type=Path, default=FOLDER / "renders")
    parser.add_argument("--views", nargs="+", choices=list(VIEWS), default=list(VIEWS))
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--base-only", action="store_true")
    parser.add_argument("--grey", action="store_true",
                        help="render with frozen neutral diagnostic palette; default is final colour")
    return parser.parse_args(args)


def surface_material(name, grey=False):
    if grey:
        name = GREY_MAP.get(name, name)
        color, roughness, metallic = GREY_MATERIALS.get(name, GREY_MATERIALS["steel"])
    else:
        color, roughness, metallic = MATERIALS.get(name, MATERIALS["steel"])
    material = bpy.data.materials.new(name.title())
    material.use_nodes = True
    material.diffuse_color = (*color, 1)
    tree = material.node_tree
    surface = tree.nodes.get("Principled BSDF")
    surface.inputs["Base Color"].default_value = (*color, 1)
    surface.inputs["Roughness"].default_value = roughness
    surface.inputs["Metallic"].default_value = metallic
    if not grey and name in TEXTURE:
        dark, light, scale, detail, distortion, rough, strength, distance = TEXTURE[name]
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "3D"
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = detail
        noise.inputs["Roughness"].default_value = .62
        noise.inputs["Distortion"].default_value = distortion
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "EASE"
        ramp.color_ramp.elements[0].position = .28
        ramp.color_ramp.elements[0].color = (*dark, 1)
        ramp.color_ramp.elements[1].position = .76
        ramp.color_ramp.elements[1].color = (*light, 1)
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = distance
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"], surface.inputs["Base Color"])
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], surface.inputs["Normal"])
        surface.inputs["Roughness"].default_value = rough
    if not grey and name in EMISSION:
        emission_color, strength = EMISSION[name]
        surface.inputs["Emission Color"].default_value = (*emission_color, 1)
        surface.inputs["Emission Strength"].default_value = strength
    return material


def create_model(shape, details, grey=False):
    collections = {key: bpy.data.collections.new(label) for key, label in GROUP_NAMES.items()}
    materials = {}
    for part in build(shape, details=details).parts:
        mesh = bpy.data.meshes.new(part.name)
        mesh.from_pydata(part.vertices, [], part.faces)
        mesh.update()
        edit_mesh = bmesh.new()
        edit_mesh.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(edit_mesh, faces=list(edit_mesh.faces))
        edit_mesh.to_mesh(mesh)
        edit_mesh.free()
        if part.smooth:
            mesh.polygons.foreach_set("use_smooth", [1] * len(mesh.polygons))
            mesh.update()
        if part.material not in materials:
            materials[part.material] = surface_material(part.material, grey)
        mesh.materials.append(materials[part.material])
        obj = bpy.data.objects.new(part.name, mesh)
        collections[part.group].objects.link(obj)
    return collections


def make_camera(params, rig):
    azimuth = math.radians(params["az"])
    elevation = math.radians(params["elev"])
    roll = math.radians(params["roll"])
    cos_az, sin_az = math.cos(azimuth), math.sin(azimuth)
    cos_el, sin_el = math.cos(elevation), math.sin(elevation)

    outward = Vector((cos_el * cos_az, cos_el * sin_az, sin_el))
    right = Vector((-sin_az, cos_az, 0))
    up = Vector((-sin_el * cos_az, -sin_el * sin_az, cos_el))
    rolled_right = right * math.cos(roll) + up * math.sin(roll)
    rolled_up = up * math.cos(roll) - right * math.sin(roll)

    width, height = params["width"], params["height"]
    distance, scale = params["distance"], params["scale"]
    if distance <= 0 or scale <= 0:
        raise ValueError("Camera distance and scale must be positive")
    optical = bpy.data.cameras.new("Reference camera")
    optical.sensor_fit = "HORIZONTAL"
    optical.sensor_width = 36.0
    optical.clip_end = max(1000.0, distance + 250.0)
    optical.shift_x = 0.5 - params["cx"] / width
    optical.shift_y = (params["cy"] - 0.5 * height) / width
    if params.get("projection") == "orthographic":
        optical.type = "ORTHO"
        optical.ortho_scale = width / scale
    else:
        optical.lens = optical.sensor_width * scale * distance / width

    camera = bpy.data.objects.new("Reference camera", optical)
    rig.objects.link(camera)
    camera.matrix_world = Matrix((rolled_right, rolled_up, outward)).transposed().to_4x4()
    camera.matrix_world.translation = outward * distance
    return camera, rolled_right, rolled_up, outward


def audit_projection(scene, camera, right, up, outward, params):
    """Check the exported camera against the fit's projection at probe vertices."""
    width, height = params["width"], params["height"]
    distance, scale = params["distance"], params["scale"]
    max_error = 0.0
    for coordinates in [(0, 0, 0), (19, -6, 3), (-22, 17, 15), (0, 4, 21)]:
        point = Vector(coordinates)
        corrected_scale = scale
        if camera.data.type == "PERSP":
            corrected_scale *= distance / (distance - point.dot(outward))
        px = params["cx"] + point.dot(right) * corrected_scale
        py = params["cy"] - point.dot(up) * corrected_scale
        normalized = world_to_camera_view(scene, camera, point)
        error = math.hypot(normalized.x * width - px, (1.0 - normalized.y) * height - py)
        max_error = max(max_error, error)
    if max_error > 0.025:
        raise ValueError(f"{scene.name} camera differs from fit by {max_error:.5f} pixels")
    print(f"{scene.name} camera projection max error {max_error:.6f} px", flush=True)


def create_lighting(rig):
    for name, position, size, power in [
        ("Key softbox", (-40, -70, 95), 65.0, 250000.0),
        ("Fill softbox", (65, 13, 55), 90.0, 170000.0),
        ("Overhead rim light", (2, 70, 90), 50.0, 200000.0),
    ]:
        light = bpy.data.lights.new(name, "AREA")
        light.shape = "DISK"
        light.size = size
        light.energy = power
        lamp = bpy.data.objects.new(name, light)
        lamp.location = position
        lamp.rotation_euler = (-lamp.location).to_track_quat("-Z", "Y").to_euler()
        rig.objects.link(lamp)
    world = bpy.data.worlds.new("Neutral studio")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.38, 0.38, 0.38, 1)
    background.inputs["Strength"].default_value = 0.48
    return world


def make_scene(key, params, collections, lighting, world, samples, scene=None):
    label, reference, show_rim = VIEWS[key]
    scene = scene if scene is not None else bpy.data.scenes.new(label)
    scene.name = label
    for group in ("engine", "detail", "rim", "plinth"):
        if group in ("rim", "plinth") and not show_rim:
            continue
        scene.collection.children.link(collections[group])
    scene.collection.children.link(lighting)
    camera_rig = bpy.data.collections.new(f"Camera | {label}")
    scene.collection.children.link(camera_rig)
    camera, right, up, outward = make_camera(params, camera_rig)
    camera["reference"] = reference
    scene.camera = camera
    scene.world = world
    scene.render.resolution_x = params["width"]
    scene.render.resolution_y = params["height"]
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.use_adaptive_sampling = False
    scene.view_settings.view_transform = "AgX"
    scene.render.filter_size = 1.0
    # Flush updated transforms before verifying Blender's active projection.
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    audit_projection(scene, camera, right, up, outward, params)
    return scene


def render_stills(scenes, plinth, args):
    args.render_dir.mkdir(parents=True, exist_ok=True)
    mask = bpy.data.materials.new("Silhouette render override")
    mask.use_nodes = True
    nodes = mask.node_tree.nodes
    nodes.clear()
    emission = nodes.new("ShaderNodeEmission")
    output = nodes.new("ShaderNodeOutputMaterial")
    mask.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    for key in args.views:
        scene = scenes[key]
        bpy.context.window.scene = scene
        if args.render in ("preview", "both"):
            scene.render.filepath = str((args.render_dir / f"{key}-preview.png").resolve())
            bpy.ops.render.render(write_still=True, scene=scene.name)

        if args.render in ("mask", "both"):
            layer = scene.view_layers[0]
            layer.material_override = mask
            scene.cycles.use_denoising = False
            scene.cycles.samples = 8
            paths = [(True, f"{key}-machine.png")]
            if VIEWS[key][2]:
                paths.append((False, f"{key}-outline.png"))
            for hide_floor, filename in paths:
                plinth.hide_render = hide_floor
                scene.render.filepath = str((args.render_dir / filename).resolve())
                bpy.ops.render.render(write_still=True, scene=scene.name)
            plinth.hide_render = False


def main():
    args = parse_arguments()
    fit = json.loads(args.input.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)

    asset = create_model(fit["shape"], details=not args.base_only, grey=args.grey)
    lighting = bpy.data.collections.new("Studio lights")
    world = create_lighting(lighting)
    opening_scene = bpy.context.scene
    scenes = {
        key: make_scene(key, fit["cameras"][key], asset, lighting, world, args.samples,
                        opening_scene if key == "oblique" else None)
        for key in VIEWS
    }
    bpy.context.window.scene = scenes["oblique"]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = "MATERIAL"
    info = bpy.data.texts.new("Camera fit.json")
    info.write(json.dumps(fit, ensure_ascii=False, indent=2) + "\n")
    bpy.context.preferences.filepaths.save_version = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), compress=True)

    if args.render != "none":
        render_stills(scenes, asset["plinth"], args)


if __name__ == "__main__":
    main()
