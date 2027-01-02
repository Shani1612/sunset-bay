#!/bin/bash
# The models as they were before the big fixing (commit 201cbc1) into city/assets/before (not in git), for the studio's two side by side: tools/test/models_before.sh   (only after the new ones have taken their place)
cd "$(dirname "$0")/../.."; B=201cbc1
for f in $(git diff --name-only $B -- 'city/assets/*.glb' 'city/assets/**/*.glb'); do git cat-file -e $B:$f 2>/dev/null || continue; o=city/assets/before/${f#city/assets/}; mkdir -p "$(dirname $o)"; git show $B:$f >$o; echo $o; done
