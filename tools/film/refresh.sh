#!/bin/zsh
# refresh.sh [ZONES] [RAYS] : after a change in the source: rebuild into out/n5, find the rooms that changed, take the scene over into out/all, light these rooms (and ZONES, a comma list) again, shade the library meshes again when they moved, renew the film's materials and textures. -t also draws the 1024-px textures that are named after it: refresh.sh "" 384 -t bilceil,gravel ; STALE=1 before it lights only rooms whose light no longer fits (after a tiny shift everywhere, such as 12 mm at every door case)
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out/n5; OUT=out/n5 node --max-old-space-size=6000 build.mjs all 2>&1 | grep -E "written|rror" ; [ $pipestatus[1] -eq 0 ] || exit 1
D=("${(@f)$(node tools/film/diff.mjs out/all/scene out/n5/scene)}"); Z=${D[1]}; echo "changed: ${Z:-nothing} ${D[2]}"
cp out/n5/scene/* out/all/scene/; [ -n "$STALE" ] && Z=$(node tools/film/stale.mjs out/all) && echo "light no longer fits: ${Z:-nowhere}"; [ -n "$1" ] && Z=${Z:+$Z,}$1
[ -n "$Z" ] && { OUT=out/all ./out/bakebin light $Z ${2:-384} 2>&1 | tail -1; }
[ "${D[2]}" = ao ] && { OUT=out/all ./out/bakebin ao 2>&1 | tail -1; }
if [ "$3" = -t ]; then for s in "512 out/tex" "1024 out/tex1k"; do q=(${=s}); TEXN=$q[1] TEXOUT=$q[2] .venv/bin/python src/tex/make.py ${(s:,:)4} || exit 1; done; node -e 'for(const d of ["out/tex","out/tex1k"]) console.log(d, JSON.parse(require("fs").readFileSync(d+"/layers.json")).length, "layers")'; fi
node tools/film/mats.mjs; .venv/bin/python tools/film/assets.py out/all
