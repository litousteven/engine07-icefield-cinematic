"""Lighting, snowstorm particles, steam volumes and atmosphere for WEE-07."""

import math
import random

import bpy
from mathutils import Vector

from wee_common import (
    Builder, obj_from_builder, make_world_overcast, setup_compositor,
    add_point_light, add_area_light, add_sun_light, add_spot_light,
)


def build_world_and_compositor(scene, M):
    make_world_overcast(scene)
    setup_compositor(scene, fog_color_hex='#b8c7d3', mist_strength=0.17,
                     bloom_strength=0.30, bloom_threshold=1.20)
    # EEVEE settings
    try:
        scene.eevee.taa_render_samples = 32
        scene.eevee.use_shadows = True
        scene.eevee.use_volumetric_shadows = False
        scene.eevee.volumetric_start = 1.0
        scene.eevee.volumetric_end = 2600.0
        scene.eevee.volumetric_tile_size = '4'
        scene.eevee.volumetric_samples = 48
        scene.eevee.use_raytracing = False
    except Exception as exc:
        print('WEE_EEVEE_SETTINGS_WARN', exc)


def build_lighting(M, C):
    lighting = C['WEE_60_Lighting']
    scene = bpy.context.scene

    # overcast soft sun from the south-east
    add_sun_light('WEE_Sun_Overcast', (-0.42, 0.55, -0.82), 1.9, '#e4eef6',
                  angle_deg=24.0, collection=lighting)

    # plasma beam / engine key light (large scale)
    add_point_light('WEE_Light_PlasmaHigh', (0.0, 0.0, 760.0), 2.2e7, '#8fe4ff',
                    radius=120.0, shadow=False, collection=lighting)
    add_point_light('WEE_Light_PlasmaMid', (0.0, -20.0, 210.0), 3.2e6, '#9fe8ff',
                    radius=40.0, shadow=False, collection=lighting)
    # base deck cyan accents + collar amber inspection lights
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        add_point_light(f'WEE_Light_Collar_{deg}', (82.0 * math.cos(a), 82.0 * math.sin(a), 104.0),
                        2.2e5, '#ffab55', radius=4.0, shadow=False, collection=lighting)
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        add_point_light(f'WEE_Light_DeckCyan_{deg}', (126.0 * math.cos(a), 126.0 * math.sin(a), 11.2),
                        1.1e5, '#9fe8ff', radius=2.5, shadow=False, collection=lighting)
    # E injector warm glow
    add_point_light('WEE_Light_InjectorWarm', (0.0, -55.0, 13.2), 1.3e4, '#ffb05a',
                    radius=3.5, shadow=True, collection=lighting)
    add_point_light('WEE_Light_InjectorFill', (0.0, -55.0, 11.5), 1600.0, '#ffe1b4',
                    radius=1.5, shadow=False, collection=lighting)
    add_point_light('WEE_Light_InjectorColumn', (0.0, -55.0, 24.0), 4500.0, '#ffb05a',
                    radius=2.0, shadow=False, collection=lighting)
    # warm glow under the south bay overhang
    for sx in (-25.0, 25.0):
        add_point_light(f'WEE_Light_UnderCrown_{int(sx)}', (sx, -66.0, 54.0), 3.0e4, '#ffab55',
                        radius=4.0, shadow=False, collection=lighting)
    # red aircraft-warning lights on tower
    for zz, energy in ((180.0, 700.0), (330.0, 900.0), (600.0, 1500.0)):
        add_point_light(f'WEE_Light_TowerBeacon_{int(zz)}', (0.0, -55.0, zz), energy, '#ff4a32',
                        radius=1.5, shadow=False, collection=lighting)

    # checkpoint floodlights
    add_spot_light('WEE_Light_Checkpoint_Flood_W', (-12.5, -184.0, 10.1), (0.0, -163.0, 0.0),
                   26000.0, '#e8f2fa', size_deg=58.0, blend=0.35, radius=0.5,
                   shadow=False, collection=lighting)
    add_spot_light('WEE_Light_Checkpoint_Flood_E', (12.5, -184.0, 10.1), (0.0, -167.0, 0.0),
                   26000.0, '#e8f2fa', size_deg=58.0, blend=0.35, radius=0.5,
                   shadow=False, collection=lighting)
    add_spot_light('WEE_Light_Checkpoint_Amber_W', (-12.0, -149.5, 10.1), (0.0, -166.0, 0.0),
                   15000.0, '#ffac5c', size_deg=54.0, blend=0.3, radius=0.5,
                   shadow=False, collection=lighting)
    add_point_light('WEE_Light_Booth_W', (-9.8, -167.3, 2.6), 320.0, '#ffc27d',
                    radius=0.5, shadow=False, collection=lighting)
    add_point_light('WEE_Light_Booth_E', (9.8, -167.3, 2.6), 320.0, '#ffc27d',
                    radius=0.5, shadow=False, collection=lighting)

    # exterior lamp posts
    lamp_posts = [
        (-18.0, -259.0, 9.5, '#eaf4ff', 2500.0), (18.0, -259.0, 9.5, '#eaf4ff', 2500.0),
        (41.5, -292.0, 10.8, '#eaf4ff', 3200.0), (-134.5, -96.0, 8.8, '#ffb266', 1600.0),
        (-190.0, -107.5, 7.8, '#ffb266', 1600.0), (147.0, -127.0, 10.8, '#eaf4ff', 3200.0),
        (147.0, -73.0, 10.8, '#eaf4ff', 3200.0), (151.0, 14.0, 8.8, '#ffb266', 1800.0),
        (202.0, 54.0, 8.8, '#eaf4ff', 2200.0), (-15.5, 148.0, 9.0, '#ffb266', 1500.0),
        (32.0, -115.5, 16.4, '#ffb266', 1100.0), (-32.0, -115.5, 16.4, '#ffb266', 1100.0),
        (103.0, -18.0, 16.0, '#eaf4ff', 1200.0), (-103.0, -18.0, 16.0, '#eaf4ff', 1200.0),
    ]
    for i, (x, y, z, col, energy) in enumerate(lamp_posts):
        add_point_light(f'WEE_Light_Lamp_{i:02d}', (x, y, z), energy, col,
                        radius=0.5, shadow=False, collection=lighting)

    # interior pump hall (C): warm high bays + cool accents
    for i, (x, y) in enumerate(((-181.0, -95.0), (-165.0, -95.0), (-149.0, -95.0),
                                 (-181.0, -74.0), (-149.0, -74.0))):
        add_area_light(f'WEE_Light_PumpHall_Bay_{i}', (x, y, 16.0), (x, y, 0.0),
                       3400.0, '#ffae66', size=4.0, size_y=1.0, shadow=False, collection=lighting)
    add_area_light('WEE_Light_PumpHall_CoolFill', (-165.0, -88.0, 14.5), (-165.0, -88.0, 0.0),
                   550.0, '#cfe7f5', size=3.0, size_y=3.0, shadow=False, collection=lighting)
    for (x, y, z, e, col) in [(-141.0, -97.0, 2.0, 220.0, '#ffb05a'),
                               (-141.0, -94.0, 2.0, 220.0, '#ffb05a'),
                               (-176.0, -72.0, 8.0, 180.0, '#ffb05a'),
                               (-185.0, -86.0, 16.5, 350.0, '#ffb05a')]:
        add_point_light(f'WEE_Light_PumpHall_Pt_{x:.0f}_{y:.0f}', (x, y, z), e, col,
                        radius=0.4, shadow=False, collection=lighting)
    # interior hangar (F)
    for i, (x, y) in enumerate(((162.0, -102.0), (178.0, -102.0), (194.0, -102.0),
                                 (204.0, -88.0))):
        add_area_light(f'WEE_Light_Hangar_Bay_{i}', (x, y, 17.5), (x, y, 0.0),
                       6000.0, '#ffba76', size=5.0, size_y=1.0, shadow=False, collection=lighting)
    add_area_light('WEE_Light_Hangar_DayFill', (152.5, -100.0, 7.0), (178.0, -100.0, 5.0),
                   1200.0, '#d9eaf5', size=10.0, size_y=10.0, shadow=False, collection=lighting)
    add_point_light('WEE_Light_Hangar_Work', (198.0, -112.0, 3.0), 280.0, '#ffb05a',
                    radius=0.5, shadow=False, collection=lighting)
    # interior control bunker (D)
    for i, (x, y, z) in enumerate(((164.0, 32.0, 11.0), (172.0, 42.0, 11.0),
                                    (186.0, 30.0, 11.0), (182.0, 42.0, 11.0))):
        add_area_light(f'WEE_Light_Bunker_Ceiling_{i}', (x, y, z), (x, y, 0.0),
                       1700.0, '#ffdcae', size=3.0, size_y=0.8, shadow=False, collection=lighting)
    add_area_light('WEE_Light_Bunker_WindowDay', (155.0, 35.0, 6.8), (172.0, 35.0, 3.5),
                   900.0, '#cfe4f2', size=10.0, size_y=3.0, shadow=False, collection=lighting)
    add_point_light('WEE_Light_Bunker_ScreenCyan', (160.0, 35.0, 2.4), 160.0, '#7be0f2',
                    radius=0.5, shadow=False, collection=lighting)
    add_point_light('WEE_Light_Bunker_ScreenAmber', (170.0, 48.0, 2.5), 150.0, '#ffb15c',
                    radius=0.5, shadow=False, collection=lighting)
    # evac shaft / A outpost accents
    add_point_light('WEE_Light_Evac', (-7.5, 152.0, 4.8), 900.0, '#ffb05a',
                    radius=0.6, shadow=False, collection=lighting)
    add_point_light('WEE_Light_OutpostA', (-36.0, -290.5, 3.0), 450.0, '#ffbf7a',
                    radius=0.5, shadow=False, collection=lighting)
    add_point_light('WEE_Light_OutpostTower', (36.0, -297.0, 24.0), 600.0, '#ff4433',
                    radius=0.7, shadow=False, collection=lighting)
    return lighting


def build_steam_volumes(M, C):
    vfx = C['WEE_70_VFX']

    def add_volume_obj(name, shape, center, mat, size=None, radius=None, depth=None, segs=24):
        b = Builder()
        if shape == 'box':
            b.box((0.0, 0.0, 0.0), size, mat)
        else:
            b.cylinder((0.0, 0.0, 0.0), radius, depth, mat, segments=segs)
        ob = obj_from_builder(b, name, vfx, location=center)
        ob['wee_asset'] = 'volume'
        return ob

    # E injector well rising steam (warm lit)
    add_volume_obj('WEE_FX_Steam_E', 'cylinder', (0.0, -55.0, 15.5), M['steam_loose'],
                   radius=6.5, depth=13.0)
    # pump hall interior steam near ventricle vents
    add_volume_obj('WEE_FX_Steam_PumpHall', 'box', (-177.0, -87.0, 7.0), M['steam'],
                   size=(11.0, 6.0, 9.0))
    add_volume_obj('WEE_FX_Steam_PumpVent', 'cylinder', (-184.0, -64.0, 20.5), M['steam'],
                   radius=2.4, depth=9.0)
    # evac shaft vent
    add_volume_obj('WEE_FX_Steam_Evac', 'cylinder', (8.0, 166.0, 14.0), M['steam_loose'],
                   radius=2.8, depth=13.0)
    # a vent near hangar roof
    add_volume_obj('WEE_FX_Steam_HangarRoof', 'cylinder', (184.0, -92.0, 24.6), M['steam_loose'],
                   radius=2.2, depth=6.0)
    # base buttress steam vent (southwest buttress)
    add_volume_obj('WEE_FX_Steam_BaseVent', 'cylinder', (-118.0, -118.0, 12.0), M['steam_loose'],
                   radius=2.2, depth=12.0)


def build_snow_particles(M, C):
    vfx = C['WEE_70_VFX']
    # tiny snow streak instance mesh
    ib = Builder()
    ib.box((0.0, 0.0, 0.0), (0.045, 0.045, 1.0), M['snowflake'], rot=(0.25, 0.2, 0.0))
    inst = obj_from_builder(ib, 'WEE_PFX_SnowStreak', vfx, location=(0.0, 0.0, -800.0))
    try:
        inst.hide_viewport = True
    except Exception:
        pass

    random.seed(31)
    emitters = [
        # name, center, size, count  (open-air regions, excluding building interiors)
        ('SouthApproach', (0.0, -185.0, 29.0), (170.0, 140.0, 46.0), 5200),
        ('SouthA', (0.0, -292.0, 29.0), (180.0, 126.0, 46.0), 2200),
        ('DeckSouth', (0.0, -90.0, 32.0), (130.0, 95.0, 50.0), 2800),
        ('WestCorridor', (-112.0, -10.0, 30.0), (42.0, 210.0, 50.0), 1500),
        ('EastCorridor', (118.0, -15.0, 30.0), (56.0, 230.0, 50.0), 1800),
        ('WestOuter', (-245.0, -20.0, 30.0), (80.0, 240.0, 50.0), 700),
        ('EastOuter', (248.0, -20.0, 30.0), (76.0, 240.0, 50.0), 700),
        ('North', (0.0, 175.0, 30.0), (200.0, 90.0, 50.0), 1800),
        ('NearApproach', (0.0, -195.0, 12.0), (70.0, 70.0, 24.0), 900),
    ]
    for (name, center, size, count) in emitters:
        b = Builder()
        b.box((0.0, 0.0, 0.0), size, M['snow'])
        em = obj_from_builder(b, f'WEE_PFX_SnowEmitter_{name}', vfx, location=center)
        try:
            em.show_instancer_for_render = False
            em.show_instancer_for_viewport = False
        except Exception:
            em.hide_render = True
        mod = em.modifiers.new('SnowParticles', 'PARTICLE_SYSTEM')
        ps = em.particle_systems[-1]
        st = ps.settings
        st.type = 'EMITTER'
        st.count = count
        st.frame_start = -180
        st.frame_end = 900
        st.lifetime = 88
        st.lifetime_random = 0.35
        st.emit_from = 'VOLUME'
        st.physics_type = 'NEWTON'
        st.normal_factor = 0.0
        st.factor_random = 1.6
        try:
            st.effector_weights.gravity = 0.16
        except Exception:
            pass
        st.render_type = 'OBJECT'
        st.instance_object = inst
        st.particle_size = 1.25
        st.size_random = 0.55
        try:
            st.use_rotations = False
        except Exception:
            pass
        try:
            st.display_method = 'DOT'
        except Exception:
            pass


def build_vfx(M, C):
    build_world_and_compositor(bpy.context.scene, M)
    build_lighting(M, C)
    build_steam_volumes(M, C)
    build_snow_particles(M, C)
