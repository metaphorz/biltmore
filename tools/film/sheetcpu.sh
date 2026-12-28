#!/bin/zsh
# sheetcpu.sh CAM.f32 SCENEDIR ZONES OUT.jpg frame,frame,… [w=640 h=360] : what a camera path sees, drawn on the CPU by peek.mjs (no graphics chip: works beside a running film)
cd "$(dirname "$0")/../.." || exit 1
T=$(mktemp -d); W=${6:-640}; H=${7:-360}
node -e 'const fs=require("fs"),b=fs.readFileSync(process.argv[1]),r=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),P=(x,y,z)=>[(x/.1088+517).toFixed(3),(z/.1072+283).toFixed(3),y.toFixed(3)].join(",");for(const f of process.argv[2].split(",").map(Number)){const o=f*20;console.log(`eye=${P(r[o],r[o+1],r[o+2])} look=${P(r[o]+r[o+3]*5,r[o+1]+r[o+4]*5,r[o+2]+r[o+5]*5)} fov=${r[o+6].toFixed(1)}`)}' $1 $5 > $T/a
i=0; while read -r l; do nice -n 8 node tools/film/peek.mjs $2 $T/$(printf %03d $i).ppm $3 ${=l} w=$W h=$H > /dev/null; i=$((i+1)); done < $T/a
.venv/bin/python - $T "$4" $5 <<'P'
import sys, glob
from PIL import Image, ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/*.ppm')); n=sys.argv[3].split(','); I=[Image.open(f) for f in F]; w,h=I[0].size; c=3; o=Image.new('RGB',(c*(w+6)-6,((len(I)+c-1)//c)*(h+6)-6)); d=ImageDraw.Draw(o)
for i,p in enumerate(I): x,y=(i%c)*(w+6),(i//c)*(h+6); o.paste(p,(x,y)); d.text((x+8,y+6),n[i],fill=(255,60,40))
o.save(sys.argv[2],quality=88)
P
rm -rf $T
