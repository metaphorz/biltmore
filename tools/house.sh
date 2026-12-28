#!/bin/zsh
# house.sh TAG RAYS : build, light and pack the whole house into out/TAG (no pictures). Prints the time of every step.
cd "$(dirname "$0")/.." || exit 1
export OUT=out/$1 DIST=out/$1/dist; L=out/.lock; mkdir -p $OUT $DIST; n=0; while ! mkdir $L 2>/dev/null; do sleep 1; n=$((n+1)); [ $n -gt 600 ] && { echo "lock busy"; exit 1; }; done; trap 'rmdir '$PWD/$L' 2>/dev/null' EXIT INT TERM
t0=$SECONDS; rm -rf $OUT/bake
node --max-old-space-size=6000 build.mjs all 2>&1 | grep -vE "no space|no wall|no place" | tail -12 || exit 1; echo "build $((SECONDS-t0)) s"
./out/bakebin light all ${2:-48} 2>&1 | tail -4 || exit 1; echo "light $((SECONDS-t0)) s"
./out/bakebin windows 256 2>&1 | tail -1 || exit 1; ./out/bakebin ao 2>&1 | tail -2 || exit 1; echo "ao $((SECONDS-t0)) s"
node --max-old-space-size=6000 pack.mjs 2>&1 | tail -6 || exit 1; echo "pack $((SECONDS-t0)) s"; du -sh $DIST/data
