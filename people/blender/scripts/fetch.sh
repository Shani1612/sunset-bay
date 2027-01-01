#!/bin/bash
# the free source material of the street people, all CC0. Usage: PW=workdir fetch.sh
#  - Blender Studio's Human Base Meshes 1.4.1 (bodies by Dan Ulrich and others, CC0: written on each asset in the file)
#  - Blender itself (GPL), when there is none
set -e; W=${PW:?set PW to a work folder}; mkdir -p $W/dl $W/hbm; cd $W
A="-fsSL -A game-asset-builder/1.0"
[ -f dl/hbm.zip ] || curl $A -o dl/hbm.zip https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
ls hbm/*/human_base_meshes_bundle.blend >/dev/null 2>&1 || unzip -qo dl/hbm.zip -d hbm
[ -x bl/blender ] || { mkdir -p bl; curl $A https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar -xJ -C bl --strip-components=1; }
#  - MakeHuman's MPFB2: shape targets, its base mesh and weights (assets CC0)
[ -d dl/mpfb2 ] || git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 dl/mpfb2
