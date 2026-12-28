#!/bin/zsh
# phone.sh FILM.mp4 OUTDIR [PARTS=4] [HEIGHT=720] : the film in small parts, each under 30 MiB, cut in the pauses between spoken lines (parts.py)
FILM=$1; O=$2; N=${3:-4}; H=${4:-720}; P=out/film/cut/phone; mkdir -p $P $O
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $FILM); i=1
.venv/bin/python tools/film/parts.py $N $L | while read a b; do
  d=$(python3 -c "print(round($b-$a,3))"); v=$(python3 -c "print(int((28.6*8388608/$d-132000)*.98))"); e=$(python3 -c "print(round($d-.4,3))")
  F="scale=-2:${H}:flags=lanczos,format=yuv420p"; T=$O/biltmore_part$i.mp4; X=(-c:v libx264 -preset slow -b:v $v -maxrate $(( v * 2 )) -bufsize $(( v * 4 )) -profile:v high -g 90 -passlogfile $P/l$i)
  nice -n 5 ffmpeg -nostdin -hide_banner -loglevel error -y -hwaccel videotoolbox -ss $a -t $d -i $FILM -vf $F -an $X -pass 1 -f null /dev/null || exit 1
  nice -n 5 ffmpeg -nostdin -hide_banner -loglevel error -y -hwaccel videotoolbox -ss $a -t $d -i $FILM -map 0:v:0 -map 0:a:0 -map_chapters -1 -vf $F $X -pass 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac_at -b:a 128k -af "afade=t=in:d=0.25,afade=t=out:st=${e}:d=0.4" -movflags +faststart $T || exit 1
  ls -la $T | awk -v a=$a -v b=$b '{printf "%s %.1f MiB, %s to %s s\n", $9, $5/1048576, a, b}'; i=$(( i + 1 ))
done
