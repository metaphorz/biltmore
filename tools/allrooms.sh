#!/bin/zsh
# allrooms.sh TAG [COLS] [WIDTH] : viewer pictures of every room of out/TAG as labelled sheets out/TAG/rooms/sheetNN.jpg (automatic corner cameras)
cd "$(dirname "$0")/.." || exit 1; T=$1; C=${2:-6}; W=${3:-330}; export OUT=out/$T DIST=out/$T/dist; D=out/$T/rooms; mkdir -p $D; rm -f $D/*.jpg
node -e "
const S=JSON.parse(require('fs').readFileSync('$OUT/scene/scene.json')),o=[0,1,2,2.5,3,4,5,-1];const L=S.zones.filter(z=>z.room).sort((a,b)=>o.indexOf(a.level)-o.indexOf(b.level));console.log(L.flatMap(z=>z.room.area>70?[z.id,z.id+':1']:[z.id]).join('\n'))" > $D/list.txt
node --max-old-space-size=4000 tools/autocam.mjs $D/cams.json $(cat $D/list.txt | tr '\n' ' ' | xargs -n 100000 echo | sed 's/ *$//' | tr ' ' '\n') | tail -3
node -e "const fs=require('fs'),f='$D/cams.json',L=JSON.parse(fs.readFileSync(f));for(const c of L){c.w=640;c.h=440}const n=Math.ceil(L.length/2);fs.writeFileSync('$D/c0.json',JSON.stringify(L.slice(0,n)));fs.writeFileSync('$D/c1.json',JSON.stringify(L.slice(n)))"
node tools/shot.mjs $D/c0.json $D > $D/log0.txt 2>&1 & node tools/shot.mjs $D/c1.json $D > $D/log1.txt 2>&1 & wait
grep -hE "rror" $D/log0.txt $D/log1.txt | head -5
.venv/bin/python - $D $C $W <<'PY'
import sys,json
from PIL import Image,ImageDraw,ImageFont
D,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[k['name'] for k in json.load(open(D+'/cams.json'))]; h=int(w*440/640); N=c*6; F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',17)
for s in range(0,len(L),N):
    P=L[s:s+N]; S=Image.new('RGB',(c*(w+4),-(-len(P)//c)*(h+4)),(20,20,20)); d=ImageDraw.Draw(S)
    for i,t in enumerate(P):
        x,y=(i%c)*(w+4),(i//c)*(h+4)
        try: S.paste(Image.open(f'{D}/{t}.jpg').convert('RGB').resize((w,h)),(x,y))
        except Exception: pass
        d.rectangle([x,y,x+10+d.textlength(t,font=F),y+21],fill=(0,0,0)); d.text((x+5,y+2),t,fill=(255,230,120),font=F)
    S.save(f'{D}/sheet{s//N:02d}.jpg',quality=88)
print(len(L),'pictures',-(-len(L)//N),'sheets')
PY
