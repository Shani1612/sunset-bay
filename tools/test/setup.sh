#!/bin/bash
# one-time setup in a fresh container: three.js r128 for the test pages, a Python venv with bpy for the Blender scripts
set -e
D=$(cd "$(dirname "$0")" && pwd); cd "$D"
if [ ! -f three.min.js ]; then npm pack -q three@0.128.0 >/dev/null 2>&1 && mkdir -p three && tar -xzf three-0.128.0.tgz -C three && rm three-0.128.0.tgz && cp three/package/build/three.min.js .; fi
if [ ! -x bvenv/bin/python ]; then python3 -m venv bvenv && bvenv/bin/pip install -q bpy numpy shapely scipy pillow; fi
mkdir -p cg
echo ready
