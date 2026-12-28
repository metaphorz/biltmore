#!/bin/zsh
# look.sh NAME COLS id id:1 … : quick path-traced pictures of rooms (automatic corner cameras) as one labelled sheet out/look/NAME.jpg. Uses the built scene of $OUT.
cd "$(dirname "$0")/.." || exit 1; export OUT=${OUT:-out/all}; n=$1; c=$2; shift 2; mkdir -p out/look
node --max-old-space-size=4000 tools/autocam.mjs out/look/$n.json "$@" | grep -v "^$" | head -5
node -e "const fs=require('fs'),f='out/look/$n.json',L=JSON.parse(fs.readFileSync(f));for(const c of L){c.w=${W:-520};c.h=${HH:-360};c.spp=${SPP:-24};if(c.yaw!==undefined&&!c.look){const y=c.yaw,p=c.pitch||0;c.look=[c.eye[0]+Math.cos(p)*Math.sin(y),c.eye[1]+Math.sin(p),c.eye[2]-Math.cos(p)*Math.cos(y)]}}fs.writeFileSync(f,JSON.stringify(L))"
rm -rf out/look/$n; ./out/bakebin still out/look/$n.json out/look/$n > /dev/null; .venv/bin/python - $n $c <<'PY'
import sys,json
from PIL import Image,ImageDraw,ImageFont
n,c=sys.argv[1],int(sys.argv[2]); L=json.load(open(f'out/look/{n}.json')); I=[(k['name'],Image.open(f'out/look/{n}/{k["name"]}.jpg')) for k in L]; w,h=I[0][1].size; r=-(-len(I)//c); S=Image.new('RGB',(c*(w+6),r*(h+6)),(20,20,20)); d=ImageDraw.Draw(S); F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
for i,(t,im) in enumerate(I): x,y=(i%c)*(w+6),(i//c)*(h+6); S.paste(im,(x,y)); d.rectangle([x,y,x+12+d.textlength(t,font=F),y+28],fill=(0,0,0)); d.text((x+6,y+2),t,fill=(255,230,120),font=F)
S.save(f'out/look/{n}.jpg',quality=86); print(S.size)
PY
