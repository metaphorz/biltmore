#!/bin/zsh
# exchange.sh ZONE,ZONE… : while the film is stopped, makes the house of the sources ready as out/fm2 (pictures keep their numbers), lights the named zones and all that no longer fit, packs new pictures and materials, writes the cameras that belong to it into out/film/cam_new. TEX="layer layer" writes new or redrawn cloths into the film's textures, AGAIN=rug_a,rug_b pictures redrawn at the same size. Exchange the folders afterwards (docs/FILM.md)
cd "$(dirname "$0")/../.." || exit 1
pgrep -f "filmbin film" >/dev/null && { echo "the camera is still filming: touch out/film/STOP and wait"; exit 1 }
(PICS=out/fm FILM=1 OUT=out/fm2 node --max-old-space-size=6000 build.mjs all) 2>&1 | grep -E "written|rror" | cut -c1-200
echo "zones that differ:"; node --max-old-space-size=6000 tools/film/diff.mjs out/fm/scene out/fm2/scene 2>&1 | tail -3 | cut -c1-300
Z=$(node tools/film/links.mjs out/fm out/fm2 $1 | tail -1); echo "to light: $Z"
(OUT=out/fm2 ./out/bakebin light $Z 384) 2>&1 | tail -1 | cut -c1-160; (OUT=out/fm2 ./out/bakebin ao) 2>&1 | tail -1 | cut -c1-160
node tools/film/mats.mjs; [ -n "$TEX" ] && { .venv/bin/python tools/film/addtex.py ${=TEX} || exit 1 }; .venv/bin/python tools/film/addpics.py out/fm2 ${AGAIN:+again=$AGAIN} || exit 1
OUT=out/fm2 CAMS=out/film/cam_new/ node tools/film/path.mjs -q | grep "!!" | cut -c1-160
.venv/bin/python - <<'P'
import json, glob, os, numpy as np
A, B = [json.load(open('out/%s/scene/scene.json' % d)) for d in ('fm', 'fm2')]; k = len(A['mats']); print('materials keep their numbers', [m['n'] for m in A['mats']] == [m['n'] for m in B['mats']][:k], '; doors', len(A['doors']), len(B['doors']), json.dumps(A['doors']) == json.dumps(B['doors']))
for f in sorted(glob.glob('out/film/cam_new/*.f32')):
    n = os.path.basename(f); a, b = [np.fromfile(p, np.float32).reshape(-1, 20) for p in ('out/film/cam/' + n, f)]; r = b[:, 7] / a[:, 7]; i = np.where(np.abs(r - 1) > .03)[0]; m = np.abs(a[:, :7] - b[:, :7]).max(); g = []
    for j in i:
        if g and j - g[-1][1] < 30: g[-1][1] = int(j)
        else: g.append([int(j), int(j)])
    if m > 1e-4 or g: print(n[:-4], 'path moved %.4f;' % m, 'exposure differs more than 3 %:', ', '.join('%d-%d %.2f' % (x, y, r[x:y + 1].max() if r[x:y + 1].max() > 1.03 else r[x:y + 1].min()) for x, y in g))
P
