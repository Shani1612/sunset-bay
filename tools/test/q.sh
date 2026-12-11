#!/bin/bash
# evaluate a function body in the running game (h = g.hw): tools/test/q.sh 'return h.RSL'
D=$(cd "$(dirname "$0")" && pwd)
cd "$D" && NODE_PATH=/opt/node22/lib/node_modules node cg_eval.js "$D" "(()=>{const h=g.hw;$1})()" $2 2>&1 | tail -4
