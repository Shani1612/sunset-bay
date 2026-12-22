#!/bin/bash
# the people's free source material (all CC0): MakeHuman 1.3.0's data (from the Nix binary cache), MPFB2 (its base mesh,
# targets and rigs; also enabled as a Blender extension), and Poly Haven's fabrics. Usage: PEOPLE_WORK=dir fetch.sh
set -e; W=${PEOPLE_WORK:?set PEOPLE_WORK}; mkdir -p $W/dl $W/tex $W/r $W/fab; cd $W/dl
[ -d mpfb2 ] || git clone --depth 1 https://github.com/makehumancommunity/mpfb2
if [ ! -d mhx ]; then
  N=0ck7z1jrsymc80n57vh4ng40kn38rl2a1856qr6837a23ng6pwr3
  curl -fsSL -o mh.nar.xz https://cache.nixos.org/nar/$N.nar.xz
  [ "$(nix-hash --type sha256 --flat --base32 mh.nar.xz)" = $N ]; xz -d < mh.nar.xz | nix-store --restore mhx
fi
E=/root/.config/blender/5.3/extensions/user_default; mkdir -p $E; ln -sfn $W/dl/mpfb2/src/mpfb $E/mpfb
