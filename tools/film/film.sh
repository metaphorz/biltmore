#!/bin/zsh
# film.sh [RAYS] [-q] : builds the film's own copy of the house in out/fm (more trees, woods on the hills; tools/film/forest.py), takes the finished light over from out/all, works out only what is new, renews materials and textures. -q: leave the light alone
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out/fm/bake; FILM=1 OUT=out/fm node --max-old-space-size=6000 build.mjs all 2>&1 | grep -E "written|rror|woods"; [ $pipestatus[1] -eq 0 ] || exit 1
Z=$(node -e '
const fs=require("fs"),M=JSON.parse(fs.readFileSync("out/fm/scene/scene.json")),A="out/all/bake/",B="out/fm/bake/",l=[];
for(const z of M.zones){const f=z.id+".bin";let ok=false;if(fs.existsSync(A+f)){const h=Buffer.alloc(16),d=fs.openSync(A+f);fs.readSync(d,h,0,16,0);fs.closeSync(d);ok=h.readInt32LE(4)===z.lw&&h.readInt32LE(8)===z.lh&&h.readInt32LE(12)===z.nv}
 let link=false;try{link=fs.lstatSync(B+f).isSymbolicLink()}catch{} if(ok){if(!link){fs.rmSync(B+f,{force:true});fs.symlinkSync("../../all/bake/"+f,B+f)}}else{if(link)fs.rmSync(B+f);l.push(z.id)}}
console.log(l.join(","))')
echo "own light for: ${Z:-nothing}"; [ "$2" = -q ] || [ "$1" = -q ] || { [ -n "$Z" ] && OUT=out/fm ./out/bakebin light $Z ${1:-256} 2>&1 | tail -1; rm -f out/fm/bake/ao.bin; OUT=out/fm ./out/bakebin ao 2>&1 | tail -1; }
node tools/film/mats.mjs; .venv/bin/python tools/film/assets.py out/fm
