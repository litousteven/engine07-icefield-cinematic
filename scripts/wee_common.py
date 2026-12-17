"""Shared helpers for the WEE-07 Blender build and render scripts.

All geometry is generated procedurally with bpy/bmesh; reference media is never
used as textures or geometry.  Works with Blender 5.3.1.
"""

import os
import math
import random

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND_PATH = os.path.join(ROOT, 'blender', 'wandering_earth_planetary_engine.blend')

COLLECTIONS = [
    'WEE_00_Terrain',
    'WEE_10_Engine',
    'WEE_11_DistantEngines',
    'WEE_20_BaseStructures',
    'WEE_30_Interiors',
    'WEE_40_Props',
    'WEE_50_Vehicles',
    'WEE_60_Lighting',
    'WEE_70_VFX',
    'WEE_80_Cameras',
    'WEE_90_Layout',
    'WEE_95_LayoutOverlay',
]


def srgb_channel(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def color(hex_value, alpha=1.0):
    """sRGB hex string -> linear RGBA tuple for Blender node sockets."""
    h = hex_value.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (srgb_channel(r), srgb_channel(g), srgb_channel(b), alpha)


def scale_color(rgba, factor):
    return (min(1.0, rgba[0] * factor), min(1.0, rgba[1] * factor),
            min(1.0, rgba[2] * factor), rgba[3])


FONT_PATHS = {
    'cn': '/System/Library/Fonts/Hiragino Sans GB.ttc',
    'cn_bold': '/System/Library/Fonts/STHeiti Medium.ttc',
    'default': None,
}
_FONT_CACHE = {}


def get_font(kind='cn'):
    if kind in _FONT_CACHE:
        return _FONT_CACHE[kind]
    path = FONT_PATHS.get(kind)
    font = None
    if path and os.path.exists(path):
        try:
            font = bpy.data.fonts.load(path, check_existing=True)
        except Exception:
            font = None
    _FONT_CACHE[kind] = font
    return font


def clear_scene_keep_none():
    """Build from a clean factory scene: remove all objects / collections / data."""
    scene = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                  bpy.data.lights, bpy.data.cameras, bpy.data.images,
                  bpy.data.node_groups):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    return scene


def ensure_collections():
    scene = bpy.context.scene
    root = bpy.data.collections.get('WEE_PlanetaryEngine07')
    if root is None:
        root = bpy.data.collections.new('WEE_PlanetaryEngine07')
        scene.collection.children.link(root)
    out = {}
    for name in COLLECTIONS:
        coll = bpy.data.collections.get(name)
        if coll is None:
            coll = bpy.data.collections.new(name)
            root.children.link(coll)
        out[name] = coll
    return out


def coll(name):
    return bpy.data.collections[name]


def obj_from_builder(builder, name, collection, location=(0.0, 0.0, 0.0)):
    builder.bm.normal_update()
    bmesh.ops.recalc_face_normals(builder.bm, faces=list(builder.bm.faces))
    me = bpy.data.meshes.new(name)
    builder.bm.to_mesh(me)
    builder.bm.free()
    for m in builder.mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    ob.location = location
    return ob


class Builder:
    """Accumulates geometry into one bmesh with per-face material indices."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []
        self._mat_index = {}

    def mat(self, material):
        if material.name not in self._mat_index:
            self._mat_index[material.name] = len(self.mats)
            self.mats.append(material)
        return self._mat_index[material.name]

    def _set_faces(self, faces, material, smooth=False):
        idx = self.mat(material)
        for f in faces:
            f.material_index = idx
            f.smooth = smooth

    def _new_faces(self, ret, material, smooth=False, smooth_quads=False):
        faces = set()
        for v in ret.get('verts', []):
            for f in v.link_faces:
                faces.add(f)
        idx = self.mat(material)
        for f in faces:
            f.material_index = idx
            f.smooth = smooth or (smooth_quads and len(f.verts) == 4)
        return faces

    def box(self, center, size, material, rot=(0.0, 0.0, 0.0), rot_z=None, smooth=False):
        if rot_z is not None:
            rot = (0.0, 0.0, rot_z)
        R = Euler(rot, 'XYZ').to_matrix().to_4x4()
        M = Matrix.Translation(Vector(center)) @ R @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        return self._new_faces(ret, material, smooth=smooth)

    def cylinder(self, center, radius, depth, material, segments=24, top_radius=None,
                 axis='Z', rot=None, smooth=True):
        if top_radius is None:
            top_radius = radius
        if axis == 'Z' and rot is None:
            R = Matrix.Identity(4)
        elif axis == 'X':
            R = Euler((0.0, math.pi / 2.0, 0.0), 'XYZ').to_matrix().to_4x4()
        elif axis == 'Y':
            R = Euler((math.pi / 2.0, 0.0, 0.0), 'XYZ').to_matrix().to_4x4()
        elif rot is not None:
            R = Euler(rot, 'XYZ').to_matrix().to_4x4()
        else:
            R = Matrix.Identity(4)
        M = Matrix.Translation(Vector(center)) @ R
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=radius, radius2=top_radius, depth=depth, matrix=M,
        )
        return self._new_faces(ret, material, smooth_quads=smooth, smooth=False) if False else self._new_faces_cylinder(ret, material, smooth)

    def _new_faces_cylinder(self, ret, material, smooth):
        faces = set()
        for v in ret.get('verts', []):
            for f in v.link_faces:
                faces.add(f)
        idx = self.mat(material)
        for f in faces:
            f.material_index = idx
            # side quads smooth, cap ngons flat
            f.smooth = smooth and len(f.verts) == 4
        return faces

    def cylinder_between(self, p1, p2, radius, material, segments=16, top_radius=None, smooth=True):
        p1 = Vector(p1)
        p2 = Vector(p2)
        d = p2 - p1
        length = d.length
        if length <= 1e-6:
            return
        if top_radius is None:
            top_radius = radius
        mid = (p1 + p2) * 0.5
        q = d.to_track_quat('Z', 'Y')
        R = q.to_matrix().to_4x4()
        M = Matrix.Translation(mid) @ R
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=radius, radius2=top_radius, depth=length, matrix=M,
        )
        return self._new_faces_cylinder(ret, material, smooth)

    def sphere(self, center, radius, material, segments=12, rings=8):
        M = Matrix.Translation(Vector(center))
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segments, v_segments=rings,
                                        radius=radius, matrix=M)
        return self._new_faces(ret, material, smooth=True)

    def cone(self, center, r1, r2, depth, material, segments=16, axis='Z', smooth=True):
        return self.cylinder(center, r1, depth, material, segments=segments,
                             top_radius=r2, axis=axis, smooth=smooth)

    def prism(self, stations, angle, material, cap=True):
        """Add a radial buttress-like prism.
        stations: list of (r, z_bottom, z_top, half_width) ordered inner->outer.
        angle: rotation around Z in radians.
        """
        ca, sa = math.cos(angle), math.sin(angle)

        def tf(r, y, z):
            return (r * ca - y * sa, r * sa + y * ca, z)

        vs_prev = None
        faces_all = []
        for (r, zb, zt, hw) in stations:
            ring = [
                self.bm.verts.new(tf(r, -hw, zb)),
                self.bm.verts.new(tf(r, hw, zb)),
                self.bm.verts.new(tf(r, hw, zt)),
                self.bm.verts.new(tf(r, -hw, zt)),
            ]
            if vs_prev is not None:
                for i in range(4):
                    j = (i + 1) % 4
                    f = self.bm.faces.new((vs_prev[i], vs_prev[j], ring[j], ring[i]))
                    faces_all.append(f)
            else:
                faces_all.append(self.bm.faces.new(tuple(reversed(ring))))
            vs_prev = ring
        # end cap
        if cap:
            faces_all.append(self.bm.faces.new(tuple(vs_prev)))
        idx = self.mat(material)
        for f in faces_all:
            f.material_index = idx
            f.smooth = False
        return faces_all

    def flat_ring(self, center, r_inner, r_outer, z, material, segments=64, thickness=0.0):
        """Annulus (or short annular wall if thickness>0) in XY plane."""
        cx, cy = center[0], center[1]
        z0 = z
        z1 = z + thickness
        faces = []
        for i in range(segments):
            a0 = 2.0 * math.pi * i / segments
            a1 = 2.0 * math.pi * (i + 1) / segments
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            if thickness <= 0.001:
                v = [self.bm.verts.new((cx + r_inner * c0, cy + r_inner * s0, z0)),
                     self.bm.verts.new((cx + r_outer * c0, cy + r_outer * s0, z0)),
                     self.bm.verts.new((cx + r_outer * c1, cy + r_outer * s1, z0)),
                     self.bm.verts.new((cx + r_inner * c1, cy + r_inner * s1, z0))]
                faces.append(self.bm.faces.new(v))
            else:
                # outer wall + top + inner wall (closed-ish ring)
                vo0 = self.bm.verts.new((cx + r_outer * c0, cy + r_outer * s0, z0))
                vo1 = self.bm.verts.new((cx + r_outer * c1, cy + r_outer * s1, z0))
                vo2 = self.bm.verts.new((cx + r_outer * c1, cy + r_outer * s1, z1))
                vo3 = self.bm.verts.new((cx + r_outer * c0, cy + r_outer * s0, z1))
                vi0 = self.bm.verts.new((cx + r_inner * c0, cy + r_inner * s0, z0))
                vi1 = self.bm.verts.new((cx + r_inner * c1, cy + r_inner * s1, z0))
                vi2 = self.bm.verts.new((cx + r_inner * c1, cy + r_inner * s1, z1))
                vi3 = self.bm.verts.new((cx + r_inner * c0, cy + r_inner * s0, z1))
                faces.append(self.bm.faces.new((vo0, vo1, vo2, vo3)))
                faces.append(self.bm.faces.new((vo3, vo2, vi2, vi3)))
                faces.append(self.bm.faces.new((vi0, vi3, vi2, vi1)))
        idx = self.mat(material)
        for f in faces:
            f.material_index = idx
            f.smooth = False
        return faces

    def strip(self, points, width, z, material, thickness=0.05):
        """Flat ribbon mesh along XY polyline, slightly raised at z."""
        for i in range(len(points) - 1):
            x0, y0 = points[i]
            x1, y1 = points[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            if L <= 1e-6:
                continue
            nx, ny = -dy / L * width * 0.5, dx / L * width * 0.5
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            ang = math.atan2(dy, dx)
            self.box((cx, cy, z + thickness * 0.5), (L, width, thickness), material, rot_z=ang)


def make_pbr(name, base_hex, metallic=0.0, roughness=0.6, noise_scale=None,
             noise_amount=0.18, bump=0.0, bump_scale=None, emission_hex=None,
             emission_strength=0.0, tag='pbr'):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        nodes.clear()
        out = nodes.new('ShaderNodeOutputMaterial')
        bsdf = nodes.new('ShaderNodeBsdfPrincipled')
        links.new(bsdf.outputs[0], out.inputs['Surface'])
    base = color(base_hex)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if emission_hex:
        bsdf.inputs['Emission Color'].default_value = color(emission_hex)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    if noise_scale or bump:
        tex = nodes.new('ShaderNodeTexCoord')
        noise = nodes.new('ShaderNodeTexNoise')
        ns = noise_scale if noise_scale else (bump_scale if bump_scale else 0.25)
        noise.inputs['Scale'].default_value = ns
        noise.inputs['Detail'].default_value = 5.0
        noise.inputs['Roughness'].default_value = 0.62
        links.new(tex.outputs['Object'], noise.inputs['Vector'])
        if noise_amount > 0:
            ramp = nodes.new('ShaderNodeValToRGB')
            e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
            e0.position = 0.28
            e0.color = scale_color(base, 1.0 - noise_amount)
            e1.position = 0.72
            e1.color = scale_color(base, 1.0 + noise_amount * 0.55)
            links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
            links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Base Color'].default_value = base
        if bump:
            bump_node = nodes.new('ShaderNodeBump')
            bump_node.inputs['Strength'].default_value = bump
            bump_node.inputs['Distance'].default_value = 0.08 if bump_scale is None else bump_scale
            links.new(noise.outputs['Fac'], bump_node.inputs['Height'])
            links.new(bump_node.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        bsdf.inputs['Base Color'].default_value = base
    m['wee_mat'] = tag
    return m


def make_emission_material(name, base_hex, strength=10.0, core_hex=None,
                           noise_scale=1.5, noise_contrast=0.45, animated=False,
                           tag='emission'):
    """Emission material; optional procedural noise flow along local Z.

    Returns (material, emission_strength_socket, noise_w_socket_if_any).
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    em = nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength
    tex = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value = (1.0, 1.0, 0.35)
    links.new(tex.outputs['Generated'], mapping.inputs['Vector'])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.noise_dimensions = '4D'
    noise.inputs['Scale'].default_value = noise_scale
    noise.inputs['Detail'].default_value = 4.0
    noise.inputs['Roughness'].default_value = 0.6
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[0].color = color(base_hex)
    ramp.color_ramp.elements[1].color = color(core_hex or base_hex)
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], em.inputs['Color'])
    links.new(em.outputs[0], out.inputs['Surface'])
    m['wee_mat'] = tag
    m['wee_emission_node'] = em.name
    return m, em.inputs['Strength'], noise.inputs['W']


def make_volume_material(name, color_hex='#dfe9ee', density=0.15, noise_scale=0.35,
                         emission_hex=None, emission_strength=0.0, tag='volume'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    vol = nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = color(color_hex)
    vol.inputs['Density'].default_value = density
    if 'Anisotropy' in vol.inputs:
        vol.inputs['Anisotropy'].default_value = 0.4
    if emission_hex and 'Emission Strength' in vol.inputs:
        vol.inputs['Emission Color'].default_value = color(emission_hex)
        vol.inputs['Emission Strength'].default_value = emission_strength
    # density noise
    tex = nodes.new('ShaderNodeTexCoord')
    mapping = nodes.new('ShaderNodeMapping')
    links.new(tex.outputs['Object'], mapping.inputs['Vector'])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = noise_scale
    noise.inputs['Detail'].default_value = 4.0
    noise.inputs['Roughness'].default_value = 0.6
    links.new(mapping.outputs['Vector'], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    mathn = nodes.new('ShaderNodeMath')
    mathn.operation = 'MULTIPLY'
    mathn.inputs[1].default_value = density
    links.new(ramp.outputs['Color'], mathn.inputs[0])
    # soft ellipsoidal falloff so volume boundaries never show as hard box edges
    tex_g = nodes.new('ShaderNodeTexCoord')
    sub = nodes.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    links.new(tex_g.outputs['Generated'], sub.inputs[0])
    length = nodes.new('ShaderNodeVectorMath')
    length.operation = 'LENGTH'
    links.new(sub.outputs['Vector'], length.inputs[0])
    m_radius = nodes.new('ShaderNodeMath')
    m_radius.operation = 'MULTIPLY'
    m_radius.inputs[1].default_value = 2.0
    links.new(length.outputs['Value'], m_radius.inputs[0])
    falloff = nodes.new('ShaderNodeMath')
    falloff.operation = 'SUBTRACT'
    falloff.use_clamp = True
    falloff.inputs[0].default_value = 1.0
    links.new(m_radius.outputs[0], falloff.inputs[1])
    density_final = nodes.new('ShaderNodeMath')
    density_final.operation = 'MULTIPLY'
    links.new(mathn.outputs[0], density_final.inputs[0])
    links.new(falloff.outputs[0], density_final.inputs[1])
    links.new(density_final.outputs[0], vol.inputs['Density'])
    links.new(vol.outputs[0], out.inputs['Volume'])
    m['wee_mat'] = tag
    return m, mapping, noise


def make_world_overcast(scene):
    world = bpy.data.worlds.get('WEE_World_SnowstormDaylight')
    if world is None:
        world = bpy.data.worlds.new('WEE_World_SnowstormDaylight')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputWorld')
    bg = nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = 0.92
    tex = nodes.new('ShaderNodeTexCoord')
    sep = nodes.new('ShaderNodeSeparateXYZ')
    links.new(tex.outputs['Generated'], sep.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    # horizon bright pale grey-blue -> zenith darker cold grey-blue
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = color('#d8dfe4')
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = color('#95a3ae')
    e = ramp.color_ramp.elements.new(0.5)
    e.color = color('#b9c5ce')
    links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.6
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.7
    cloudmap = nodes.new('ShaderNodeMapping')
    cloudmap.inputs['Scale'].default_value = (1.0, 1.0, 1.6)
    links.new(tex.outputs['Generated'], cloudmap.inputs['Vector'])
    links.new(cloudmap.outputs['Vector'], noise.inputs['Vector'])
    cloudramp = nodes.new('ShaderNodeValToRGB')
    cloudramp.color_ramp.elements[0].position = 0.35
    cloudramp.color_ramp.elements[0].color = color('#82929e')
    cloudramp.color_ramp.elements[1].position = 0.72
    cloudramp.color_ramp.elements[1].color = color('#e6ecef')
    links.new(noise.outputs['Fac'], cloudramp.inputs['Fac'])
    mix = nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MIX'
    mix.inputs[0].default_value = 0.55
    links.new(ramp.outputs['Color'], mix.inputs[6])
    links.new(cloudramp.outputs['Color'], mix.inputs[7])
    links.new(mix.outputs[2], bg.inputs['Color'])
    links.new(bg.outputs['Background'], out.inputs['Surface'])
    try:
        world.mist_settings.start = 120.0
        world.mist_settings.depth = 1900.0
        world.mist_settings.falloff = 'LINEAR'
    except Exception:
        pass
    return world


def make_camera(name, location, target, lens=28.0, collection=None,
                ortho=False, ortho_scale=1000.0, clip_end=12000.0, dof=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.1 if not ortho else 1.0
    cam_data.clip_end = clip_end
    cam_data.sensor_width = 36.0
    if ortho:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
    if dof:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = dof.get('focus', 20.0)
        cam_data.dof.aperture_fstop = dof.get('fstop', 8.0)
    ob = bpy.data.objects.new(name, cam_data)
    collection.objects.link(ob)
    ob.location = Vector(location)
    if ortho:
        ob.rotation_euler = (0.0, 0.0, 0.0)
    else:
        ob.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def aim_camera(ob, location, target):
    ob.location = Vector(location)
    ob.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()


def add_point_light(name, location, energy, color_hex, radius=1.0, shadow=False,
                    collection=None):
    data = bpy.data.lights.new(name, 'POINT')
    data.energy = energy
    data.color = color(color_hex)[:3]
    data.shadow_soft_size = radius
    data.use_shadow = shadow
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.location = Vector(location)
    return ob


def add_spot_light(name, location, target, energy, color_hex, size_deg=45.0,
                   blend=0.25, radius=0.8, shadow=False, collection=None):
    data = bpy.data.lights.new(name, 'SPOT')
    data.energy = energy
    data.color = color(color_hex)[:3]
    data.spot_size = math.radians(size_deg)
    data.spot_blend = blend
    data.shadow_soft_size = radius
    data.use_shadow = shadow
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.location = Vector(location)
    ob.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def add_area_light(name, location, target, energy, color_hex, size=5.0, size_y=None,
                   shadow=False, collection=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color(color_hex)[:3]
    data.size = size
    if size_y is not None:
        data.shape = 'RECTANGLE'
        data.size_y = size_y
    data.use_shadow = shadow
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.location = Vector(location)
    ob.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def add_sun_light(name, direction, energy, color_hex, angle_deg=12.0, collection=None):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = energy
    data.color = color(color_hex)[:3]
    data.angle = math.radians(angle_deg)
    data.use_shadow = True
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    d = Vector(direction).normalized()
    ob.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    return ob


def add_text(name, body, location, normal=(0, -1, 0), size=4.0, material=None,
             collection=None, font='cn', extrude=0.03, align='CENTER', up=(0, 0, 1)):
    """Create original 3D text converted to a mesh (self-contained .blend)."""
    cu = bpy.data.curves.new(name + '_curve', 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.resolution_u = 2
    f = get_font(font)
    if f is not None:
        cu.font = f
    ob = bpy.data.objects.new(name + '_tmp', cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(location)
    n = Vector(normal).normalized()
    u = Vector(up).normalized()
    if abs(n.dot(u)) > 0.98:
        u = Vector((0, 1, 0))
    x_axis = u.cross(n).normalized()
    y_axis = n.cross(x_axis).normalized()
    mat = Matrix((
        (x_axis.x, y_axis.x, n.x, location[0]),
        (x_axis.y, y_axis.y, n.y, location[1]),
        (x_axis.z, y_axis.z, n.z, location[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    ob.matrix_world = mat
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    new_ob = bpy.data.objects.new(name, me)
    collection.objects.link(new_ob)
    new_ob.matrix_world = mat
    if material is not None:
        me.materials.append(material)
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    return new_ob


def iter_fcurves(id_data):
    ad = getattr(id_data, 'animation_data', None)
    if ad is None or ad.action is None:
        return
    act = ad.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    yield fc


def set_interpolation(id_data, mode='BEZIER', extrapolation=None):
    for fc in iter_fcurves(id_data):
        for kp in fc.keyframe_points:
            kp.interpolation = mode
        if extrapolation:
            fc.extrapolation = extrapolation


def keyframe_socket(socket, frames_values, interpolation='LINEAR'):
    for frame, value in frames_values:
        socket.default_value = value
        socket.keyframe_insert('default_value', frame=frame)
    # find owner animation data (material node tree or object)


def animate_socket_owner(owner, mode='LINEAR'):
    set_interpolation(owner, mode)


def setup_compositor(scene, fog_color_hex='#c2d0da', mist_strength=0.55,
                     bloom_strength=0.4, bloom_threshold=1.2):
    """Blender 5.3 compositor NodeGroup: Mist fog + Glare Bloom + lens."""
    scene.view_layers[0].use_pass_mist = True
    old = bpy.data.node_groups.get('WEE_Compositor_Main')
    if old is not None:
        bpy.data.node_groups.remove(old)
    tree = bpy.data.node_groups.new('WEE_Compositor_Main', 'CompositorNodeTree')
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    nodes, links = tree.nodes, tree.links

    rl = nodes.new('CompositorNodeRLayers')
    rl.location = (-900, 0)

    # factor = clamp(mist * mist_strength)
    mul = nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.use_clamp = True
    mul.inputs[1].default_value = mist_strength
    links.new(rl.outputs['Mist'], mul.inputs[0])
    mul.label = 'MistStrength'
    mul.name = 'WEE_Comp_MistStrength'
    mul.location = (-600, -200)

    fog = nodes.new('ShaderNodeMix')
    fog.data_type = 'RGBA'
    fog.blend_type = 'MIX'
    fog.inputs[7].default_value = color(fog_color_hex)
    links.new(mul.outputs[0], fog.inputs[0])
    links.new(rl.outputs['Image'], fog.inputs[6])
    fog.location = (-350, 0)
    fog.name = 'WEE_Comp_Fog'

    glare = nodes.new('CompositorNodeGlare')
    for sock_name, value in (('Type', 'Bloom'), ('Quality', 'High'),
                             ('Threshold', bloom_threshold),
                             ('Strength', bloom_strength), ('Size', 0.6)):
        try:
            glare.inputs[sock_name].default_value = value
        except Exception:
            pass
    glare.location = (-50, 0)
    links.new(fog.outputs[2], glare.inputs['Image'])

    lens = nodes.new('CompositorNodeLensdist')
    lens.inputs['Distortion'].default_value = -0.003
    lens.inputs['Dispersion'].default_value = 0.008
    try:
        lens.inputs['Fit'].default_value = True
    except Exception:
        pass
    lens.location = (250, 0)
    links.new(glare.outputs['Image'], lens.inputs['Image'])

    hue = nodes.new('CompositorNodeHueSat')
    hue.inputs['Saturation'].default_value = 1.02
    hue.location = (520, 0)
    links.new(lens.outputs['Image'], hue.inputs['Image'])

    grade = nodes.new('CompositorNodeBrightContrast')
    grade.inputs['Brightness'].default_value = -0.015
    grade.inputs['Contrast'].default_value = 0.14
    grade.location = (650, 0)
    links.new(hue.outputs['Image'], grade.inputs['Image'])

    gout = nodes.new('NodeGroupOutput')
    gout.location = (800, 0)
    links.new(grade.outputs['Image'], gout.inputs['Image'])

    scene.compositing_node_group = tree
    try:
        scene.render.use_compositing = True
    except Exception:
        pass
    return tree
