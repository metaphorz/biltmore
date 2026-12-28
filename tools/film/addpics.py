# addpics.py NEWSCENE [again=NAME,…] : packs pictures that the new house has behind those already in out/film/pics.raw (their places stay, so a film under way can go on). Pictures must keep their numbers: build with PICS=out/fm. again= writes a redrawn picture of the same size over its old place (only while the film is stopped); a rug's film size lies in out/film/art
import json, os, re, shutil, sys
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); B = json.load(open(sys.argv[1] + '/scene/scene.json')); A = json.load(open('out/film/assets.json')); P = 'out/film/pics.raw'; n = len(A['pics']); l = A['pics'][-1]
assert l['off'] + l['pw'] * l['ph'] * 4 == os.path.getsize(P), 'pics.raw does not end with the last picture'; O = json.load(open('out/fm/scene/scene.json'))['pics']; assert [p['f'] for p in O[:n]] == [p['f'] for p in B['pics'][:n]], 'numbers have moved'
def load(f):
    q = 'out/film/art/' + os.path.basename(f); im = Image.open(q if os.path.exists(q) else 'src/' + f).convert('RGBA')
    if re.search(r'rug|ushak|smyrna|ziegler', f) and not re.search('savonn|louis15', f): a = np.asarray(im).astype(np.float32); c = a[..., :3]; l = (c @ np.float32([.3, .59, .11]))[..., None]; a[..., :3] = np.clip((l + (c - l) * .80) * .74, 0, 255); im = Image.fromarray(a.astype(np.uint8), 'RGBA') # as muted() in assets.py
    return im
for a in sys.argv[2:]:
    assert a.startswith('again='), a
    for w in a[6:].split(','):
        i = [i for i, p in enumerate(B['pics'][:n]) if os.path.basename(p['f']).split('.')[0] == w]; assert len(i) == 1, (w, i); q = A['pics'][i[0]]; im = load(B['pics'][i[0]]['f']); assert im.size == (q['pw'], q['ph']), (w, im.size, q)
        with open(P, 'r+b') as f: f.seek(q['off']); f.write(np.asarray(im)[::-1].tobytes())
        print('again', i[0], w, im.size)
if len(B['pics']) == n: print('no new pictures'); sys.exit()
shutil.copy('out/film/assets.json', f'out/film/assets_{n}.json')
with open(P, 'ab') as f:
    for p in B['pics'][n:]:
        im = load(p['f'])
        off = f.tell(); f.write(np.asarray(im)[::-1].tobytes()); A['pics'].append(dict(off=off, pw=im.size[0], ph=im.size[1], w=p.get('w', 1), h=p.get('h', 1), m=p['m'], fl=0)); print('picture', len(A['pics']) - 1, p['f'], im.size, B['mats'][p['m']]['n'])
json.dump(A, open('out/film/assets.json', 'w'))
