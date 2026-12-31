#!/bin/zsh
# make.sh : the whole night film, from the house to video/*.mp4 (about an hour on an M4 Max). Needs: npm install, the Swift baker (out/bakebin), ffmpeg, Google Chrome,
# out/film/venv with kokoro, soundfile, tinysoundfont, numpy, scipy, pillow, and ref/MuseScore_General.sf2
set -e; cd "$(dirname $0)/.."; X=out/xm; PY=out/film/venv/bin/python
export FILMDIR=video FILMOUT=out/night NOMETER=1 DIST=$X/dist
export FILMTITLE='Biltmore House on a winter evening' SUBTITLE='A winter evening in a digital model, built in code'
export CREDITS='Initial model: Michael Lomuscio (michaellomuscio) and Claude Code|Extensions and edits: Paul Fishwick|Carols: traditional     Voice: Kokoro (synthetic)     Instruments: MuseScore General'
step () { [[ -z $ONLY || " $ONLY " == *" $1 "* ]] }        # ONLY="sound cut" zsh video/make.sh : some steps only: house path sound film cut
if step house; then export OUT=$X; XMAS=1 node --max-old-space-size=8000 build.mjs all; ./out/bakebin light all 256; ./out/bakebin ao; ./out/bakebin windows 256; node --max-old-space-size=12000 pack.mjs; unset OUT; fi
if step path; then $PY tools/film/voice.py; node tools/film/path.mjs -q; node --max-old-space-size=16000 video/near.mjs; node tools/film/edit.mjs; fi
if step sound; then $PY video/carols.py; $PY tools/film/mix.py; $PY tools/film/caps.py; fi
# every shot in a browser of its own: the rooms of all shots together do not fit into the graphics memory. Finished parts are kept; after a change to the house or the walks empty out/night/parts
if step film; then for id in $(node -e "import('./video/walks.mjs').then(m=>console.log(m.shots.map(s=>s.id).join('\n')))"); do for i in 1 2 3 4 5; do caffeinate -i node video/shoot.mjs film $id && break; done; done; fi
if step cut; then node tools/film/cut.mjs out/night/parts video/biltmore_night_1080p.mp4 w=1920 rate=14M; node tools/film/cut.mjs out/night/parts video/biltmore_night_4k.mp4 rate=45M; cp out/night/film.srt video/biltmore_night.srt; fi
