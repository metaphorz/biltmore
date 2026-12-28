#!/bin/zsh
# facing.sh OUTDIR [min] : find surfaces that a visitor would look through because they face the wrong way or are missing. Pictures: OUTDIR/facing/*.jpg (magenta), sheet OUTDIR/facing.jpg
cd "$(dirname "$0")/.."; export OUT=$1; node --max-old-space-size=5000 tools/reach.mjs $1 .16 --eyes $1/eyes.json | grep -E "eyes|NOT|places"; ./out/bakebin facing $1/eyes.json $1/facing.bin; .venv/bin/python tools/facing.py $1 ${2:-40} ${3} || exit 1; rm -rf $1/facing; ./out/bakebin still $1/facing.json $1/facing | tail -1; .venv/bin/python tools/facesheet.py $1
