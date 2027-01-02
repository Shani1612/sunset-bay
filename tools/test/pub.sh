#!/bin/bash
# The published page's files from the repo, all of them: tools/test/pub.sh PUB   (CLAUDE.md, Publishing). Models: Draco off, gzip, base64; the people as they are, base64
set -e; cd "$(dirname "$0")/../.."; PUB=$1; mkdir -p "$PUB/assets" "$PUB/.t"
python3 city/build_page.py city/index.html "$PUB/index.html"
one(){ f=$1; PUB=$2; o="$PUB/${f#city/}.txt"; [ "$o" -nt "$f" ] && exit 0; mkdir -p "$(dirname "$o")"
  # (no Draco in it: as it is; the copy would drop the all-zero morph targets, and then the person fails to load)
  if ! grep -aq KHR_draco "$f"; then gzip -9 <"$f" | base64 -w0 >"$o"; exit 0; fi
  case $f in city/assets/npc/*) base64 -w0 "$f" >"$o";; *) t="$PUB/.t/$(echo "$f" | tr / _)"; npx --yes @gltf-transform/cli copy --vertex-layout separate "$f" "$t" >/dev/null 2>&1; case $f in city/assets/car/*) "${PY:-python3}" tools/test/glb_round.py "$t" "$t";; esac; gzip -9 <"$t" | base64 -w0 >"$o"; rm "$t";; esac; }
export -f one; find city/assets -name '*.glb' ! -name 'cars.glb' ! -name '*_parts.glb' | xargs -P 3 -I{} bash -c 'one "$1" "$2"' _ {} "$PUB"
(cd city && find assets -type f ! -name '*.glb' ! -path 'assets/bus/*' ! -path 'assets/tlv/t_*') | while read f; do mkdir -p "$PUB/$(dirname "$f")"; cp -u "city/$f" "$PUB/$f"; done
# the pictures: the same pixels in fewer bytes (libjpeg-turbo-progs; without it they go as they are)
export PUB; if command -v jpegtran >/dev/null; then find "$PUB/assets" -name '*.jpg' -size +30k $([ -f "$PUB/../pub.jt" ] && echo -newer "$PUB/../pub.jt") | xargs -r -P 4 -I{} bash -c 't=$(mktemp); jpegtran -copy none -optimize -progressive "$1" >"$t" && [ $(stat -c%s "$t") -lt $(stat -c%s "$1") ] && cat "$t" >"$1"; rm "$t"' _ {}; touch "$PUB/../pub.jt"; fi
# the cars: the light models in one file for computers and one for phones (a line each; the skins with the first), the big parts files and the dials (inside the page) stay out
rm -f "$PUB"/assets/car/*_parts.glb.txt "$PUB/assets/car/dials.png" "$PUB/assets/cars.glb.txt"
KINDS='hatch city sedan wagon cross suv pickup van coupe'
for w in light: phone:_m; do { echo; for k in $KINDS; do printf '%s ' $k; cat "$PUB/assets/car/$k${w#*:}.glb.txt"; echo; done; } >"$PUB/assets/car/${w%%:*}.txt"; done
{ printf 'skins '; base64 -w0 city/assets/car/skins.jpg; echo; } >>"$PUB/assets/car/light.txt"; rm -f "$PUB/assets/car/skins.jpg"
for k in $KINDS; do rm -f "$PUB/assets/car/$k.glb.txt" "$PUB/assets/car/${k}_m.glb.txt"; done
# the buses: the light levels in one file (a line each), the whole ones a file each; the map's squares in one file
rm -f "$PUB"/assets/bus.glb.txt "$PUB"/assets/bus_report.json "$PUB"/assets/tlv/t_*; mkdir -p "$PUB/assets/bus"
{ echo; for f in city/assets/bus/*_lod[12].glb.gz; do printf '%s ' "$(basename "$f" .glb.gz)"; "${PY:-python3}" tools/test/glb_shuf.py <"$f"; echo; done; } >"$PUB/assets/bus/light.txt"
for f in city/assets/bus/*_lod0.glb.gz; do "${PY:-python3}" tools/test/glb_shuf.py <"$f" >"$PUB/assets/bus/$(basename "$f" .glb.gz).txt"; done
{ echo; for f in city/assets/tlv/t_*.json.txt; do printf '%s ' "$(basename "$f" .json.txt)"; tr -d '\n' <"$f"; echo; done; } >"$PUB/assets/tlv/tiles.txt"
# the full cars and the Azrieli towers: packed smaller (a version holds 256 MB), once each
printf '%s\n' "$PUB"/assets/car/*_full.glb.txt "$PUB"/assets/{azn,dzout,dzin,dz_shops3,ctrware,player,tills,tlvstreet,seafront,ride,carmel,azrieli,streetbits,beach,dzsq,tlvlmd,tlvstreet2,tlvkit,tlvtrees}.glb.txt | xargs -P 4 -I{} bash -c 'set -eo pipefail; [ "$(head -c 1 "$1")" = "~" ] && exit 0; base64 -d "$1" | "${PY:-python3}" tools/test/glb_shuf.py >"$1.n"; mv "$1.n" "$1"' _ {}
# the people's parts: gzipped text (build_page.py: ppBuf is b64File there)
o="$PUB/assets/people/parts.bin.txt"; [ "$o" -nt city/assets/people/parts.bin ] || { gzip -9n <city/assets/people/parts.bin | base64 -w0 >"$o"; "${PY:-python3}" tools/test/b91.py "$o"; }; rm -f "$PUB/assets/people/parts.bin"
# the guns and the officers: packed smaller too
printf '%s\n' "$PUB"/assets/guns/*.glb.txt "$PUB"/assets/npc/p_pol*.glb.txt | xargs -P 4 -I{} bash -c 'set -eo pipefail; [ "$(head -c 1 "$1")" = "~" ] && exit 0; base64 -d "$1" | (case $(head -c 4 "$1") in H4sI) gzip -dc;; *) cat;; esac) | "${PY:-python3}" tools/test/glb_shuf.py >"$1.n"; mv "$1.n" "$1"' _ {}
# the biggest models: in denser letters (a version holds 256 MB)
"${PY:-python3}" tools/test/b91.py "$PUB"/assets/{dzin,dz_shops3,dizengoff,azn,ctrware,player,streetbits,dzout,towers,tlvtrees,dzsq,beach,tlvstreet,seafront}.glb.txt "$PUB"/assets/car/*_full.glb.txt "$PUB"/assets/guns/*.glb.txt "$PUB"/assets/npc/p_pol*.glb.txt "$PUB"/assets/bus/*_lod0.txt "$PUB"/assets/st/st_*.glb.txt
# the bigger data files: gzipped too (build_page.py's fetch unpacks them)
for f in "$PUB"/assets/tlv/tiles.txt $(find "$PUB/assets" -name '*.json.txt' -size +20k); do head -c 4 "$f" | grep -q '^H4sI\|^~' || { gzip -9n <"$f" | base64 -w0 >"$f.n"; mv "$f.n" "$f"; }; done
rmdir "$PUB/.t"; find "$PUB" -type f | wc -l
# (an emptied model must never go out)
E=$(find "$PUB/assets" -name '*.glb.txt' -size -1k); [ -z "$E" ] || { echo "EMPTY: $E"; exit 1; }
