#!/bin/sh
# insidecheck.sh OUTDIR [min] : build the whole house (geometry only), walk it, list the surfaces a visitor would see from behind; close-ups in OUTDIR/facing, list OUTDIR.facing.txt, walk report OUTDIR.reach.txt, low places OUTDIR.head.txt
cd "$(dirname "$0")/.." && export OUT=${1:-out/n1}
[ "$NOBUILD" ] || node --max-old-space-size=6000 build.mjs all --warn > $OUT.log 2>&1 || { echo "BUILD FAILED"; tail -12 $OUT.log | cut -c1-240; exit 1; }
grep -vE "^no space|no wall" $OUT.log | grep -vE "^[0-9.]+s " | cut -c1-200
node --max-old-space-size=5000 tools/reach.mjs $OUT .16 --eyes $OUT/eyes.json > $OUT.reach.txt 2>&1; tail -9 $OUT.reach.txt | cut -c1-700
./out/bakebin facing $OUT/eyes.json $OUT/facing.bin > /dev/null 2>&1; .venv/bin/python tools/facing.py $OUT ${2:-40} > $OUT.facing.txt 2>&1; ./out/bakebin headroom $OUT/eyes.json > $OUT.head.txt 2>&1
cut -c1-180 $OUT.facing.txt
{ echo '-- inside, with something close behind'; .venv/bin/python tools/thin.py $OUT .003 .14 in 30; echo '-- outside'; .venv/bin/python tools/thin.py $OUT .003 99999 ext 60; } > $OUT.thin.txt 2>&1; echo "more in $OUT.thin.txt"
