"""Create the v0.1 starter scene for EARTH ENGINE 07.

This is a SCALE AND LAYOUT SCAFFOLD only: placeholder engine, ground plane,
zone pads, reference cameras and guide labels. It is not final art.

Run:
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/00_starter_scene.py
"""

import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

ROOT = '/Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine'
BLEND = os.path.join(ROOT, 'blender', 'wandering_earth_planetary_engine.blend')

# ---------------------------------------------------------------- clean scene
scene = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for coll in list(bpy.data.collections):
    bpy.data.collections.remove(coll)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)

scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
valid_engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
for engine_id in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    if engine_id in valid_engines:
        scene.render.engine = engine_id
        break
try:
    scene.eevee.taa_render_samples = 64
except Exception:
    pass
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.0
except Exception:
    pass

# ---------------------------------------------------------------- collections
root = bpy.data.collections.new('WEE_PlanetaryEngine07')
scene.collection.children.link(root)

def subcoll(name):
    c = bpy.data.collections.new(name)
    root.children.link(c)
    return c

c_terrain = subcoll('WEE_00_Terrain')
c_engine = subcoll('WEE_10_Engine')
c_distant = subcoll('WEE_11_DistantEngines')
c_base = subcoll('WEE_20_BaseStructures')
c_interior = subcoll('WEE_30_Interiors')
c_props = subcoll('WEE_40_Props')
c_vehicles = subcoll('WEE_50_Vehicles')
c_lighting = subcoll('WEE_60_Lighting')
c_vfx = subcoll('WEE_70_VFX')
c_cameras = subcoll('WEE_80_Cameras')
c_layout = subcoll('WEE_90_Layout')
c_layout.hide_render = True   # guide pads/labels: viewport only

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.7, metal=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if emission is not None:
        try:
            bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        except Exception:
            pass
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    m.diffuse_color = (*color, 1.0)
    return m

M_snow = mat('WEE_Mat_Placeholder_Snow', (0.58, 0.68, 0.78), 0.82)
M_concrete = mat('WEE_Mat_Placeholder_Concrete', (0.30, 0.33, 0.36), 0.82)
M_dark = mat('WEE_Mat_Placeholder_DarkSteel', (0.10, 0.12, 0.15), 0.55, 0.35)
M_steel = mat('WEE_Mat_Placeholder_Steel', (0.34, 0.39, 0.44), 0.50, 0.45)
M_beam = mat('WEE_Mat_Placeholder_Plasma', (0.02, 0.05, 0.08), 0.5, 0.0, emission=(0.35, 0.82, 1.0), emission_strength=12.0)
M_beam_core = mat('WEE_Mat_Placeholder_PlasmaCore', (0.02, 0.05, 0.08), 0.5, 0.0, emission=(0.75, 0.95, 1.0), emission_strength=28.0)
M_label = mat('WEE_Mat_LayoutLabel', (0.9, 0.95, 1.0), 0.5, 0.0, emission=(0.9, 0.95, 1.0), emission_strength=1.0)
M_guide_orange = mat('WEE_Mat_LayoutGuide', (0.8, 0.35, 0.08), 0.7, 0.0, emission=(0.8, 0.35, 0.08), emission_strength=0.5)
zone_mats = {
    'A': mat('WEE_Mat_Layout_A', (0.06, 0.26, 0.36), 0.7),
    'B': mat('WEE_Mat_Layout_B', (0.38, 0.22, 0.06), 0.7),
    'C': mat('WEE_Mat_Layout_C', (0.10, 0.32, 0.20), 0.7),
    'D': mat('WEE_Mat_Layout_D', (0.32, 0.14, 0.32), 0.7),
    'F': mat('WEE_Mat_Layout_F', (0.20, 0.23, 0.42), 0.7),
    'G': mat('WEE_Mat_Layout_G', (0.25, 0.25, 0.25), 0.7),
}

# ---------------------------------------------------------------- mesh helpers
def finish(name, bm, material, coll, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if material is not None:
        me.materials.append(material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def box(name, size, loc, material, coll, rot=(0, 0, 0)):
    bm = bmesh.new()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((size[0], size[1], size[2], 1.0)), verts=ret['verts'])
    return finish(name, bm, material, coll, loc, rot)

def cylinder(name, r, depth, base_z, material, coll, xy=(0, 0), seg=64, top_r=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=seg,
        radius1=r, radius2=(r if top_r is None else top_r), depth=depth,
    )
    return finish(name, bm, material, coll, loc=(xy[0], xy[1], base_z + depth / 2.0))

def text_obj(name, body, loc, size, material, coll, target=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    ob.location = loc
    if material:
        cu.materials.append(material)
    if target is not None:
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    return ob

# ---------------------------------------------------------------- terrain placeholder
box('WEE_Terrain_Ground', (4000.0, 4000.0, 0.5), (0.0, -150.0, -0.25), M_snow, c_terrain)
# A few simple ice-ridge silhouettes at the far south edge; replace with real terrain.
for i, (x, y, sx, sy, sz) in enumerate([
    (-1100, -1350, 900, 500, 160),
    (900, -1600, 1100, 600, 210),
    (-1600, 400, 1000, 500, 240),
    (1700, 700, 1200, 550, 180),
]):
    cylinder(f'WEE_Terrain_Ridge_{i:02d}', 1.0, sz, 0.0, M_snow, c_terrain, xy=(x, y), seg=10, top_r=0.18)

# ---------------------------------------------------------------- hero engine placeholder
# Base plinth: R130 m, deck +8 m
cylinder('WEE_Engine_Plinth', 130.0, 8.0, 0.0, M_concrete, c_engine, seg=72)
cylinder('WEE_Engine_ServiceDeck', 130.0, 0.6, 8.0, M_dark, c_engine, seg=72)

# Four radial buttress fins (placeholder wedges, at 45-degree diagonals)
for i, deg in enumerate((45, 135, 225, 315)):
    a = math.radians(deg)
    cx, cy = 100.0 * math.cos(a), 100.0 * math.sin(a)
    box(f'WEE_Engine_Buttress_{i:02d}', (120.0, 14.0, 80.0), (cx, cy, 40.0), M_steel, c_engine, rot=(0, 0, a))
    # vertical outrigger pylon at outer end
    ox, oy = 158.0 * math.cos(a), 158.0 * math.sin(a)
    box(f'WEE_Engine_Outrigger_{i:02d}', (11.0, 20.0, 110.0), (ox, oy, 55.0), M_dark, c_engine, rot=(0, 0, a))

# Main collar, shaft, mid rings and top engine head
cylinder('WEE_Engine_Collar', 70.0, 82.0, 8.0, M_dark, c_engine, seg=72)
cylinder('WEE_Engine_Collar_Flange', 82.0, 7.0, 88.0, M_steel, c_engine, seg=72)
cylinder('WEE_Engine_Shaft', 45.0, 330.0, 90.0, M_steel, c_engine, seg=64)
cylinder('WEE_Engine_ShaftRing_01', 51.0, 8.0, 160.0, M_dark, c_engine, seg=64)
cylinder('WEE_Engine_ShaftRing_02', 48.0, 8.0, 250.0, M_dark, c_engine, seg=64)
cylinder('WEE_Engine_ShaftRing_03', 47.0, 8.0, 340.0, M_dark, c_engine, seg=64)
cylinder('WEE_Engine_HeadRing_01', 62.0, 42.0, 420.0, M_dark, c_engine, seg=72)
cylinder('WEE_Engine_Head_02', 70.0, 80.0, 462.0, M_steel, c_engine, seg=72)
cylinder('WEE_Engine_HeadRing_03', 62.0, 40.0, 542.0, M_dark, c_engine, seg=72)
cylinder('WEE_Engine_Cap', 50.0, 38.0, 582.0, M_steel, c_engine, seg=72)

# Vertical external cable/pipe bundles, placeholder only
for i in range(6):
    a = math.radians(60 * i + 30)
    px, py = 49.0 * math.cos(a), 49.0 * math.sin(a)
    cylinder(f'WEE_Engine_PipeBundle_{i:02d}', 2.4, 300.0, 100.0, M_dark, c_engine, xy=(px, py), seg=12)

# Plasma beam (two layers; final VFX will replace with shaders/volumetrics)
cylinder('WEE_FX_BeamOuter', 20.0, 1600.0, 620.0, M_beam, c_vfx, seg=32)
cylinder('WEE_FX_BeamCore', 8.0, 1600.0, 620.0, M_beam_core, c_vfx, seg=24)

# ---------------------------------------------------------------- distant engine silhouettes
# Simple but readable silhouettes for scale; final pass should detail/ionize them.
for i, (x, y, h, base_r) in enumerate([
    (-1250, -1450, 620, 70),
    (1150, -1250, 620, 70),
    (-1700, 900, 700, 85),
    (1200, 1750, 650, 75),
    (2350, -420, 700, 85),
]):
    cylinder(f'WEE_DistantEngine_{i:02d}_Base', base_r, 10.0, 0.0, M_dark, c_distant, xy=(x, y), seg=32)
    cylinder(f'WEE_DistantEngine_{i:02d}_Shaft', base_r * 0.34, h * 0.62, 10.0, M_steel, c_distant, xy=(x, y), seg=24)
    cylinder(f'WEE_DistantEngine_{i:02d}_Head', base_r * 0.55, h * 0.14, 10.0 + h * 0.62, M_dark, c_distant, xy=(x, y), seg=32)
    cylinder(f'WEE_DistantEngine_{i:02d}_Beam', 10.0, 1600.0, h * 0.76 + 10.0, M_beam, c_distant, xy=(x, y), seg=16)

# ---------------------------------------------------------------- layout guide pads / zone marks
# All of this lives in WEE_90_Layout, hidden from final render. Delete or hide when building final art.
zones = [
    ('A', 0, -280, 120, 70, 'A  ICE SHELF OUTPOST'),
    ('B', 0, -165, 60, 30, 'B  SOUTH CHECKPOINT'),
    ('C', -165, -85, 55, 38, 'C  COOLANT PUMP HALL'),
    ('D', 175, 35, 45, 32, 'D  CONTROL BUNKER'),
    ('F', 180, -100, 60, 40, 'F  SERVICE HANGAR'),
    ('G', 0, 160, 30, 20, 'G  EVAC SHAFT'),
]
overview_loc = (720.0, -1020.0, 380.0)
for tag, x, y, w, d, label in zones:
    box(f'WEE_Layout_Zone_{tag}', (w, d, 0.20), (x, y, 0.11), zone_mats[tag], c_layout)
    text_obj(f'WEE_Layout_Label_{tag}', label, (x, y, 6.0), 9.0 if tag != 'B' else 7.0, M_label, c_layout, target=overview_loc)
# objective E on the service deck
cylinder('WEE_Layout_Zone_E', 26.0, 0.22, 8.51, zone_mats['A'], c_layout, xy=(0, -55), seg=48)
text_obj('WEE_Layout_Label_E', 'E  INJECTOR RING  (DECK +8m)', (0, -55, 14.0), 7.0, M_label, c_layout, target=overview_loc)
# spawn markers and scale references
text_obj('WEE_Layout_Label_SpawnSouth', 'ATTACKER SPAWN', (0, -337, 5.0), 7.0, M_guide_orange, c_layout, target=overview_loc)
text_obj('WEE_Layout_Label_SpawnNorth', 'DEFENDER SPAWN', (0, 192, 5.0), 7.0, M_label, c_layout, target=overview_loc)
# human-scale marker (1.8 m) and 40 ft container marker near checkpoint
box('WEE_Layout_HumanRef', (0.6, 0.4, 1.8), (22.0, -190.0, 0.9), M_guide_orange, c_layout)
box('WEE_Layout_ContainerRef', (6.06, 2.44, 2.59), (34.0, -190.0, 1.295), M_guide_orange, c_layout)
text_obj('WEE_Layout_Label_HumanScale', '1.8m', (22.0, -190.0, 2.6), 2.0, M_label, c_layout, target=overview_loc)
text_obj('WEE_Layout_Label_ContainerScale', '40ft container', (34.0, -190.0, 4.2), 2.5, M_label, c_layout, target=overview_loc)

# ---------------------------------------------------------------- world and placeholder lighting
world = bpy.data.worlds.new('WEE_World_Placeholder')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
if bg is not None:
    bg.inputs['Color'].default_value = (0.010, 0.017, 0.030, 1.0)
    bg.inputs['Strength'].default_value = 0.70

sun_data = bpy.data.lights.new('WEE_Sun_Placeholder', 'SUN')
sun_data.energy = 4.0
sun_data.color = (0.72, 0.82, 1.0)
sun_data.angle = 0.03
sun = bpy.data.objects.new('WEE_Sun_Placeholder', sun_data)
c_lighting.objects.link(sun)
# light traveling from the south-west toward the base
_light_dir = Vector((0.35, 0.75, -0.55)).normalized()
sun.rotation_euler = ((-_light_dir).to_track_quat('Z', 'Y')).to_euler()

# A bright cyan source above the engine to represent plasma glow on the blockout.
plasma_data = bpy.data.lights.new('WEE_Plasma_Glow_Placeholder', 'POINT')
plasma_data.energy = 9000000.0
plasma_data.color = (0.35, 0.80, 1.0)
plasma_data.shadow_soft_size = 40.0
plasma_data.use_shadow = False
plasma = bpy.data.objects.new('WEE_Plasma_Glow_Placeholder', plasma_data)
c_lighting.objects.link(plasma)
plasma.location = (0.0, 0.0, 760.0)

# ---------------------------------------------------------------- cameras
def add_camera(name, loc, target, lens):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.clip_start = 0.1
    d.clip_end = 10000.0
    o = bpy.data.objects.new(name, d)
    c_cameras.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

cam_overview = add_camera('WEE_Camera_Overview', overview_loc, (0, -50, 300), 26.0)
cam_ground = add_camera('WEE_Camera_GroundUp', (60.0, -260.0, 1.8), (0.0, -20.0, 200.0), 18.0)
cam_base = add_camera('WEE_Camera_Context', (26.0, -215.0, 2.0), (0.0, -80.0, 45.0), 32.0)
scene.camera = cam_overview

# ---------------------------------------------------------------- metadata + save
scene['wee_project'] = 'Wandering Earth — Earth Engine 07 / Icefield Maintenance Base'
scene['wee_stage'] = 'starter_blockout_v0.1'
scene['wee_engine_center'] = '0,0'
scene['wee_engine_top_m'] = 620
scene['wee_playfield_bounds_m'] = 'x:-280..280  y:-340..200'
scene['wee_prefix'] = 'WEE_'
scene['wee_notes'] = 'Starter scaffold only. See docs/DESIGN_REQUIREMENTS.md and docs/WORKFLOW.md before modifying.'
root['wee_root'] = 'All new objects should use the WEE_ prefix and live in one of these collections.'
c_layout['wee_layout'] = 'Guide pads and labels; hidden from render. Remove/replace when final art is built.'

os.makedirs(os.path.dirname(BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print('WEE_STARTER_SAVED', BLEND, 'objects', len(scene.objects), 'collections', len(bpy.data.collections))
