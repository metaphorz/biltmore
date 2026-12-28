#!/bin/sh
# waits for the interior download to finish, then fetches the exterior set at the same gentle pace
cd "$(dirname "$0")/.."
while pgrep -f "commons_interior.json ref/photos/int" >/dev/null; do sleep 3; done
python3 -I tools/commons_dl.py ref/web/commons_outside.json ref/photos/ext 1280 > ref/photos/ext.log 2>&1
