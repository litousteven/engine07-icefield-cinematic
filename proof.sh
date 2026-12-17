#!/bin/sh
set -e
./run Engine07.blend --python-exit-code 1 -P render.py --python-expr 'import bpy;s=bpy.context.scene;s.cycles.device="CPU";s.cycles.samples=3;s.render.resolution_percentage=50' -o //v3/f -f "$1" > review/proof.log 2>&1
