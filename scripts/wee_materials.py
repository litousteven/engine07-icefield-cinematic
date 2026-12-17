"""Procedural materials for WEE-07 (snowstorm daylight palette)."""

import bpy
from wee_common import make_pbr, make_emission_material, make_volume_material


def build_materials():
    M = {}
    # ---------------------------------------------------------------- surfaces
    M['snow'] = make_pbr('WEE_Mat_Snow', '#bfcdd8', roughness=0.86,
                         noise_scale=0.09, noise_amount=0.22, bump=0.30)
    M['snow_cap'] = make_pbr('WEE_Mat_SnowCap', '#c9d6df', roughness=0.82,
                             noise_scale=0.18, noise_amount=0.16, bump=0.25)
    M['ice_road'] = make_pbr('WEE_Mat_IceRoad', '#7d919f', roughness=0.42,
                             noise_scale=0.08, noise_amount=0.24, bump=0.16)
    M['ice_track'] = make_pbr('WEE_Mat_IceTrack', '#4f6372', roughness=0.38,
                              noise_scale=0.12, noise_amount=0.20, bump=0.12)
    M['concrete'] = make_pbr('WEE_Mat_Concrete', '#4d565d', roughness=0.90,
                             noise_scale=0.16, noise_amount=0.20, bump=0.35)
    M['concrete_dark'] = make_pbr('WEE_Mat_ConcreteDark', '#2d343a', roughness=0.9,
                                  noise_scale=0.2, noise_amount=0.20, bump=0.30)
    M['steel_dark'] = make_pbr('WEE_Mat_SteelDark', '#1a2127', metallic=0.30,
                               roughness=0.62, noise_scale=0.35, noise_amount=0.18, bump=0.15)
    M['steel'] = make_pbr('WEE_Mat_Steel', '#36444f', metallic=0.32, roughness=0.58,
                          noise_scale=0.3, noise_amount=0.18, bump=0.12)
    M['steel_light'] = make_pbr('WEE_Mat_SteelLight', '#6d7c88', metallic=0.32,
                                roughness=0.5, noise_scale=0.4, noise_amount=0.14, bump=0.10)
    # Engine exterior hull palette: cool silver-grey armor suited to the
    # reference-12 snow daylight concept (less dark than the general steel).
    M['hull'] = make_pbr('WEE_Mat_Hull', '#6a7782', metallic=0.48, roughness=0.55,
                         noise_scale=0.20, noise_amount=0.16, bump=0.10)
    M['hull_mid'] = make_pbr('WEE_Mat_HullMid', '#525f6a', metallic=0.50, roughness=0.58,
                             noise_scale=0.22, noise_amount=0.16, bump=0.12)
    M['hull_dark'] = make_pbr('WEE_Mat_HullDark', '#333d47', metallic=0.48, roughness=0.62,
                              noise_scale=0.25, noise_amount=0.18, bump=0.14)
    M['hull_light'] = make_pbr('WEE_Mat_HullLight', '#87949f', metallic=0.45, roughness=0.50,
                               noise_scale=0.16, noise_amount=0.14, bump=0.08)
    M['hull_shadow'] = make_pbr('WEE_Mat_HullShadow', '#1f2831', metallic=0.42, roughness=0.66,
                                noise_scale=0.30, noise_amount=0.15, bump=0.10)
    M['grille'] = make_pbr('WEE_Mat_Grille', '#10161c', metallic=0.25, roughness=0.62,
                           noise_scale=0.5, noise_amount=0.10)
    M['snow_soft'] = make_pbr('WEE_Mat_SnowSoft', '#b9c8d3', roughness=0.88,
                              noise_scale=0.18, noise_amount=0.12, bump=0.18)
    M['warm_rust'] = make_pbr('WEE_Mat_WarmRust', '#6d4734', metallic=0.22, roughness=0.82,
                              noise_scale=0.28, noise_amount=0.26, bump=0.24)
    M['rust'] = make_pbr('WEE_Mat_Rust', '#5f3220', metallic=0.15, roughness=0.85,
                         noise_scale=0.25, noise_amount=0.28, bump=0.28)
    M['heat_metal'] = make_pbr('WEE_Mat_HeatMetal', '#6a4533', metallic=0.55,
                               roughness=0.55, noise_scale=0.22, noise_amount=0.25, bump=0.18)
    M['paint_orange'] = make_pbr('WEE_Mat_PaintOrange', '#a84e1b', metallic=0.1,
                                 roughness=0.55, noise_scale=0.35, noise_amount=0.18, bump=0.10)
    M['paint_yellow'] = make_pbr('WEE_Mat_PaintYellow', '#b58a22', metallic=0.1,
                                 roughness=0.55, noise_scale=0.35, noise_amount=0.16, bump=0.10)
    M['paint_red'] = make_pbr('WEE_Mat_PaintRed', '#8a241e', metallic=0.1,
                              roughness=0.55, noise_scale=0.35, noise_amount=0.16, bump=0.10)
    M['paint_white'] = make_pbr('WEE_Mat_PaintWhite', '#b4bdc3', metallic=0.05,
                                roughness=0.58, noise_scale=0.35, noise_amount=0.15, bump=0.08)
    M['paint_blue'] = make_pbr('WEE_Mat_PaintBlue', '#27475a', metallic=0.12,
                               roughness=0.55, noise_scale=0.35, noise_amount=0.15, bump=0.08)
    M['rubber'] = make_pbr('WEE_Mat_Rubber', '#11151a', roughness=0.9,
                           noise_scale=0.6, noise_amount=0.12)
    M['glass_dark'] = make_pbr('WEE_Mat_GlassDark', '#14222d', metallic=0.35,
                               roughness=0.13, noise_scale=0.2, noise_amount=0.08)
    M['floor_dark'] = make_pbr('WEE_Mat_FloorDark', '#2f363c', roughness=0.68,
                               noise_scale=0.15, noise_amount=0.22, bump=0.18)
    M['water_dark'] = make_pbr('WEE_Mat_ShadowVoid', '#0a0f14', roughness=0.7)
    # ---------------------------------------------------------------- emissive
    M['window_glow'] = make_emission_material('WEE_Mat_WindowGlowCool', '#9fd2eb',
                                              strength=1.2, noise_scale=0.6,
                                              noise_contrast=0.2)[0]
    M['window_warm'] = make_emission_material('WEE_Mat_WindowGlowWarm', '#ffbf73',
                                              strength=2.0, noise_scale=0.75,
                                              noise_contrast=0.2)[0]
    M['lamp_amber'], M['_lamp_amber_strength'], _ = make_emission_material(
        'WEE_Mat_LampAmber', '#ff9a3b', strength=6.0, noise_scale=0.8, noise_contrast=0.1)
    M['lamp_cyan'] = make_emission_material('WEE_Mat_LampCyan', '#79d9ff',
                                            strength=4.5, noise_scale=0.8,
                                            noise_contrast=0.1)[0]
    M['lamp_white'] = make_emission_material('WEE_Mat_LampWhite', '#e4f0f7',
                                             strength=6.0, noise_scale=0.8,
                                             noise_contrast=0.05)[0]
    M['beacon_red'], M['_beacon_strength'], _ = make_emission_material(
        'WEE_Mat_BeaconRed', '#ff3a2a', strength=9.0, noise_scale=0.8, noise_contrast=0.0)
    M['warm_core'], M['_warm_strength'], M['_warm_w'] = make_emission_material(
        'WEE_Mat_WarmCore', '#ff5f0c', strength=1.2, core_hex='#ffbe70',
        noise_scale=2.2, noise_contrast=0.5, tag='emission_warm')
    M['warm_core_out'], _, _ = make_emission_material(
        'WEE_Mat_WarmCoreOuter', '#ff7820', strength=0.55, core_hex='#ff9a44',
        noise_scale=1.5, noise_contrast=0.4, tag='emission_warm')
    M['beam_core'], M['_beam_core_strength'], M['_beam_core_w'] = make_emission_material(
        'WEE_Mat_BeamCore', '#d9f6ff', strength=48.0, core_hex='#ffffff',
        noise_scale=2.6, noise_contrast=0.3, tag='emission_beam')
    M['beam_outer'], M['_beam_outer_strength'], M['_beam_outer_w'] = make_emission_material(
        'WEE_Mat_BeamOuter', '#2f8fc9', strength=8.5, core_hex='#8fe4ff',
        noise_scale=1.7, noise_contrast=0.45, tag='emission_beam')
    M['emitter_cap'], M['_emitter_cap_strength'], M['_emitter_cap_w'] = make_emission_material(
        'WEE_Mat_EmitterCap', '#57b7dc', strength=5.2, core_hex='#e8fbff',
        noise_scale=3.2, noise_contrast=0.32, tag='emitter_cap')
    M['beam_far_a'], M['_beam_far_a_strength'], M['_beam_far_a_w'] = make_emission_material(
        'WEE_Mat_BeamFarA', '#3a90b8', strength=5.0, core_hex='#8fdcf4',
        noise_scale=1.4, noise_contrast=0.35, tag='emission_beam_far')
    M['beam_far_b'], M['_beam_far_b_strength'], M['_beam_far_b_w'] = make_emission_material(
        'WEE_Mat_BeamFarB', '#3384aa', strength=4.0, core_hex='#7fd0ea',
        noise_scale=1.8, noise_contrast=0.35, tag='emission_beam_far')
    M['snowflake'] = make_pbr('WEE_Mat_Snowflake', '#eaf2f7', roughness=0.7,
                              emission_hex='#e8f3fa', emission_strength=0.85)
    # screens (will be animated)
    M['screen_cyan'], M['_screen_strength'], M['_screen_w'] = make_emission_material(
        'WEE_Mat_ScreenCyan', '#1b6f86', strength=2.8, core_hex='#7be4f2',
        noise_scale=4.0, noise_contrast=0.4, tag='screen')
    M['screen_amber'], M['_screen_amber_strength'], M['_screen_amber_w'] = make_emission_material(
        'WEE_Mat_ScreenAmber', '#a14a1d', strength=2.6, core_hex='#ffbb69',
        noise_scale=3.5, noise_contrast=0.4, tag='screen')
    # overlay materials
    M['route_central'], M['_route_central_strength'], M['_route_central_w'] = make_emission_material(
        'WEE_Mat_RouteCentral', '#28c4f0', strength=5.0, core_hex='#9beeff',
        noise_scale=3.0, noise_contrast=0.25, tag='overlay')
    M['route_west'], M['_route_west_strength'], M['_route_west_w'] = make_emission_material(
        'WEE_Mat_RouteWest', '#ff8a2e', strength=5.0, core_hex='#ffd08a',
        noise_scale=3.0, noise_contrast=0.25, tag='overlay')
    M['route_east'], M['_route_east_strength'], M['_route_east_w'] = make_emission_material(
        'WEE_Mat_RouteEast', '#3fe0a0', strength=5.0, core_hex='#a9ffdc',
        noise_scale=3.0, noise_contrast=0.25, tag='overlay')
    M['target_ring'], M['_target_strength'], _ = make_emission_material(
        'WEE_Mat_TargetRing', '#ffb030', strength=7.0, core_hex='#fff4d8',
        noise_scale=0.6, noise_contrast=0.05, tag='overlay')
    M['target_pad'] = make_emission_material('WEE_Mat_TargetPad', '#ffb347',
                                             strength=1.4, noise_scale=0.5,
                                             noise_contrast=0.0)[0]
    M['overlay_white'] = make_emission_material('WEE_Mat_OverlayWhite', '#eaf7ff',
                                                strength=4.0, noise_scale=0.5,
                                                noise_contrast=0.0)[0]
    M['overlay_panel'] = make_pbr('WEE_Mat_OverlayPanel', '#07111c', roughness=0.75,
                                  emission_hex='#0a1622', emission_strength=0.35)
    # volume
    M['steam'], M['steam_mapping'], M['steam_noise'] = make_volume_material(
        'WEE_Mat_Steam', color_hex='#dfe8ed', density=0.12, noise_scale=0.25,
        emission_hex='#d7e4ec', emission_strength=0.08, tag='volume_steam')
    M['steam_loose'], M['steam_loose_mapping'], _ = make_volume_material(
        'WEE_Mat_SteamLoose', color_hex='#d5e0e6', density=0.05, noise_scale=0.18,
        tag='volume_steam')
    M['smoke_dark'], M['smoke_dark_mapping'], _ = make_volume_material(
        'WEE_Mat_ExhaustDark', color_hex='#7e8a92', density=0.13, noise_scale=0.28,
        tag='volume_steam')
    # sign material
    M['sign_white'] = make_pbr('WEE_Mat_SignWhite', '#dbe4ea', roughness=0.55,
                               emission_hex='#d7e6ee', emission_strength=0.5)
    M['sign_amber'] = make_pbr('WEE_Mat_SignAmber', '#e09a3d', roughness=0.55,
                               emission_hex='#ffab4d', emission_strength=0.5)
    M['sign_dark'] = make_pbr('WEE_Mat_SignDark', '#1b232a', roughness=0.6)
    return M
