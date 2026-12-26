#!/bin/bash
# The published page's files from the repo, all of them: tools/test/pub.sh PUB   (CLAUDE.md, Publishing). Models: Draco off, gzip, base64; the people as they are, base64
set -e; cd "$(dirname "$0")/../.."; PUB=$1; mkdir -p "$PUB/assets" "$PUB/.t"
python3 city/build_page.py city/index.html "$PUB/index.html"
one(){ f=$1; PUB=$2; o="$PUB/${f#city/}.txt"; [ "$o" -nt "$f" ] && exit 0; mkdir -p "$(dirname "$o")"
  # (no Draco in it: as it is; the copy would drop the all-zero morph targets, and then the person fails to load)
  if ! grep -aq KHR_draco "$f"; then gzip -9 <"$f" | base64 -w0 >"$o"; exit 0; fi
  case $f in city/assets/npc/*) base64 -w0 "$f" >"$o";; *) t="$PUB/.t/$(echo "$f" | tr / _)"; npx --yes @gltf-transform/cli copy --vertex-layout separate "$f" "$t" >/dev/null 2>&1; case $f in city/assets/car/*) "${PY:-python3}" tools/test/glb_round.py "$t" "$t";; esac; gzip -9 <"$t" | base64 -w0 >"$o"; rm "$t";; esac; }
export -f one; find city/assets -name '*.glb' ! -name 'cars.glb' ! -name '*_parts.glb' | xargs -P 3 -I{} bash -c 'one "$1" "$2"' _ {} "$PUB"
(cd city && find assets -type f ! -name '*.glb') | while read f; do mkdir -p "$PUB/$(dirname "$f")"; cp -u "city/$f" "$PUB/$f"; done
# the cars: the light models in one file for computers and one for phones (a line each; the skins with the first), the big parts files and the dials (inside the page) stay out
rm -f "$PUB"/assets/car/*_parts.glb.txt "$PUB/assets/car/dials.png" "$PUB/assets/cars.glb.txt"
KINDS='hatch city sedan wagon cross suv pickup van coupe'
for w in light: phone:_m; do { echo; for k in $KINDS; do printf '%s ' $k; cat "$PUB/assets/car/$k${w#*:}.glb.txt"; echo; done; } >"$PUB/assets/car/${w%%:*}.txt"; done
{ printf 'skins '; base64 -w0 city/assets/car/skins.jpg; echo; } >>"$PUB/assets/car/light.txt"; rm -f "$PUB/assets/car/skins.jpg"
for k in $KINDS; do rm -f "$PUB/assets/car/$k.glb.txt" "$PUB/assets/car/${k}_m.glb.txt"; done
rmdir "$PUB/.t"; find "$PUB" -type f | wc -l
