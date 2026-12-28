#!/bin/sh
# loc_get.sh <size letter> <outdir> <id like ppmscd/04600/04690> ...   politely, one at a time
s=$1; o=$2; shift 2
for i in "$@"; do
  f="$o/$(echo $i | tr '/' '_')$s.jpg"
  [ -s "$f" ] && file "$f" | grep -q JPEG && continue
  for t in 1 2 3 4; do
    curl -s -m 40 -A "house-model-research/1.0" "https://tile.loc.gov/storage-services/service/pnp/$i$s.jpg" -o "$f"
    if file "$f" | grep -q JPEG; then echo "ok $i $(sips -g pixelWidth -g pixelHeight $f | tail -2 | tr -d '\n')"; break; else rm -f "$f"; sleep 3; fi
  done
  sleep 1.2
done
