#!/bin/zsh
# web.sh [FILM=out/film/finished/biltmore_4k.mp4] : copies of the film for its page (tools/site.mjs) -> out/film/web. film_hd.mp4 is 1920 x 1080 in HEVC for browsers that play it, film.mp4 1280 x 720 in H.264 for all others;
# both stay below the 100 MiB that GitHub allows for one file. The subtitles lie beside them, not inside. film.jpg is the title picture. About half an hour on a MacBook Air with an M4
cd "$(dirname "$0")/../.." || exit 1; I=${1:-out/film/finished/biltmore_4k.mp4}; O=out/film/web; mkdir -p $O; T=${THREADS:-6}
Q=(ffmpeg -hide_banner -loglevel error -nostats -y); C=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv); M=(-map_metadata -1 -map_chapters -1 -movflags +faststart)
F="ref=1:max-merge=1:rect=0:amp=0:fast-intra=1:me=dia:subme=2:early-skip=1:rd=2" # a quick first pass: x265 has a switch for it that does nothing through ffmpeg
$Q -ss 3.4 -i $I -frames:v 1 -vf scale=1280:720:flags=lanczos -q:v 3 $O/film.jpg || exit 1
two () { # name, size, encoder and options, parameter switch, first pass, second pass
  local n=$1 s=$2 x=$3 p=$4 a=$5 b=$6; shift 6
  $Q -hwaccel videotoolbox -i $I -map 0:v:0 -an -sn -vf "scale=${s}:flags=lanczos+accurate_rnd,format=$x" "$@" $p "$a" -f null - && $Q -hwaccel videotoolbox -i $I -map 0:v:0 -map 0:a:0 -sn -vf "scale=${s}:flags=lanczos+accurate_rnd,format=$x" "$@" $p "$b" $C -c:a aac -b:a 128k $M $O/$n.part.mp4 && mv $O/$n.part.mp4 $O/$n.mp4 } # a half-made copy must not get onto the page
[ -n "$ONLY" -a "$ONLY" != sd ] || two film 1280:720 yuv420p -pass 1 2 -passlogfile $O/sd -threads $T -c:v libx264 -preset slow -profile:v high -level 4.0 -b:v 990k -maxrate 3M -bufsize 6M -g 150 || exit 1
[ -n "$ONLY" -a "$ONLY" != hd ] || two film_hd 1920:1080 yuv420p10le -x265-params "pass=1:stats=$O/hd.log:pools=$T:log-level=error:$F" "pass=2:stats=$O/hd.log:pools=$T:log-level=error" -c:v libx265 -preset medium -profile:v main10 -tag:v hvc1 -b:v 990k -maxrate 3M -bufsize 6M -g 150 || exit 1
for f in $O/film.mp4 $O/film_hd.mp4; do [ -f $f ] || continue; n=$(stat -f %z $f); echo "$f $n bytes"; [ $n -lt 104857600 ] || { echo "too large for GitHub"; exit 1 } done
