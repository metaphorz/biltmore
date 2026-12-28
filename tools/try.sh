#!/bin/zsh
# try.sh TAG rooms|all|shot cams.json|auto|auto:id,id:1 [rays] : build, light, pack and photograph some rooms with the real viewer.
# 'shot' as room list = only new pictures of what is already built. 'auto' = a camera in a corner of every room of the list. Pictures: out/TAG/shot/NAME.jpg, contact sheet out/TAG/sheet.jpg. Runs one at a time (shared lock).
cd "$(dirname "$0")/.." || exit 1
TAG=$1; ROOMS=$2; CAMS=$3; RAYS=${4:-96}; export OUT=out/$TAG DIST=out/$TAG/dist; L=out/.lock
[[ $CAMS == auto* ]] || node -e "JSON.parse(require('fs').readFileSync('$CAMS','utf8'))" || { echo "camera file is not valid JSON"; exit 1; }
mkdir -p $OUT $DIST; rm -f $OUT/sheet.jpg; n=0; while ! mkdir $L 2>/dev/null; do sleep 1; n=$((n+1)); [ $n -gt 240 ] && { echo "lock busy"; exit 1; }; done; trap 'rmdir '$PWD/$L' 2>/dev/null' EXIT INT TERM
if [ "$ROOMS" != shot ]; then
rm -rf $OUT/bake; node --max-old-space-size=5000 build.mjs $ROOMS --warn || exit 1
./out/bakebin light all $RAYS || exit 1; [[ ,$ROOMS, == *,ext,* || $ROOMS == all ]] && ./out/bakebin windows 96; ./out/bakebin ao || exit 1
node --max-old-space-size=5000 pack.mjs || exit 1
fi
if [[ $CAMS == auto* ]]; then ids=${CAMS#auto}; ids=${ids#:}; [ -z "$ids" ] && ids=$ROOMS; node tools/autocam.mjs $OUT/cams.json ${(s:,:)ids} || exit 1; CAMS=$OUT/cams.json; fi
cp dist/dev.html dist/dev.js dist/w.js $DIST/
rm -f $OUT/shot/*.jpg(N); node tools/shot.mjs $CAMS $OUT/shot | grep -v favicon; ls $OUT/shot/*.jpg >/dev/null 2>&1 && .venv/bin/python tools/sheet.py $OUT/sheet.jpg ${W:-900} $OUT/shot/*.jpg
