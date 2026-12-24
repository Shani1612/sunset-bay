#!/bin/bash
# The road rules' check on the running game (see ROADS_RULES.md): roads_check.sh [-v].  Needs the test page on EVAL (az/st.sh's port 9099) and PY, a python with shapely 2.1.
D=$(cd "$(dirname "$0")" && pwd); O=${OUT:-/tmp/roads_dump.json}; curl -s -m 60 --data-binary @$D/roads_dump.js localhost:${EVAL:-9099}/eval > $O; ${PY:-python3} -B $D/../tlv/roads_check.py $O "$@"
