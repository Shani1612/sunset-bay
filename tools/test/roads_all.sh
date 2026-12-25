#!/bin/bash
# The roads built and checked, detached: roads_all.sh LOGDIR (PY: a python with shapely, scipy, numpy). b.log ends END, ck.txt ends DONE.
R=$(cd "$(dirname "$0")/../.." && pwd); L=${1:?log folder}; mkdir -p $L; cd $R; rm -f $L/ck.txt
timeout 2700 ${PY:-python3} -B tools/tlv/roads_build.py -v > $L/b.log 2>&1; echo "END $?" >> $L/b.log
timeout 1200 ${PY:-python3} -B tools/tlv/roads_check.py tools/tlv/raw-roads-dump.json -v > $L/ck.txt 2>&1; echo DONE >> $L/ck.txt
