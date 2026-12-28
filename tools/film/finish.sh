#!/bin/zsh
# finish.sh [PARTS=out/film/final] : from the filmed parts to the finished files. Checks the parts, cuts the 4K film, makes a 1080p copy out of it and four small parts for a phone (each under 30 MiB), measures the sound.
cd "$(dirname $0)/../.." || exit 1; D=${1:-out/film/final}; O=out/film/finished; mkdir -p $O
.venv/bin/python tools/film/watch.py $D all || exit 1
node tools/film/cut.mjs $D $O/biltmore_4k.mp4 || exit 1
ffmpeg -hide_banner -loglevel error -y -hwaccel videotoolbox -i $O/biltmore_4k.mp4 -map 0:v:0 -map 0:a:0 -map '0:s?' -map_metadata 0 -map_chapters 0 -vf "scale=1920:1080:flags=lanczos+accurate_rnd,format=p010le" -c:v hevc_videotoolbox -profile:v main10 -b:v 14M -tag:v hvc1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -c:s copy -movflags +faststart $O/biltmore_1080p.mp4 || exit 1
zsh tools/film/phone.sh $O/biltmore_1080p.mp4 $O || exit 1
for f in $O/biltmore_4k.mp4 $O/biltmore_1080p.mp4; do ffmpeg -hide_banner -nostats -i $f -map 0:a:0 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ *(I|LRA|Peak):" | tr '\n' ' '; ls -la $f | awk '{printf "%.0f MB\n", $5/1e6}'; done
