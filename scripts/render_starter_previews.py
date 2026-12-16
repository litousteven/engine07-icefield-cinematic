"""Render the starter scaffold's documentation previews.

Usage:
/Applications/Blender.app/Contents/MacOS/Blender -b blender/wandering_earth_planetary_engine.blend -P scripts/render_starter_previews.py
"""

import bpy
import os

ROOT = '/Users/lixiangyu07/Documents/deepseek-harness/default-workspace/wandering-earth-engine'
scene = bpy.context.scene
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1400
scene.render.resolution_y = 788
scene.render.resolution_percentage = 100

views = [
    ('WEE_Camera_Overview', 'starter_overview.png'),
    ('WEE_Camera_GroundUp', 'starter_ground.png'),
    ('WEE_Camera_Context', 'starter_context.png'),
]

for cam_name, filename in views:
    scene.camera = bpy.data.objects[cam_name]
    scene.render.filepath = os.path.join(ROOT, 'docs', filename)
    bpy.ops.render.render(write_still=True)

print('WEE_STARTER_PREVIEWS_DONE')
