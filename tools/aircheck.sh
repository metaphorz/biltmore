#!/bin/sh
# aircheck.sh OUTDIR : build the whole house (geometry only) and list the places where its inside shows from the air
cd "$(dirname "$0")/.." && export OUT=${1:-out/n1} && node --max-old-space-size=6000 build.mjs all --warn > $OUT.log 2>&1 || { echo "BUILD FAILED"; tail -12 $OUT.log | cut -c1-240; exit 1; }
grep -vE "^no space|no wall" $OUT.log | cut -c1-200
node tools/air.mjs $OUT > /dev/null && ./out/bakebin facing $OUT/air.json $OUT/airf.bin > /dev/null 2>&1 && .venv/bin/python tools/airlist.py $OUT 12 60 > $OUT.air.txt 2>&1; cut -c1-170 $OUT.air.txt
