# assets.py OUTDIR : textures and pictures as plain bytes for the film camera (bottom row first, as the viewer loads them)
import json, os, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out = os.path.join(root, sys.argv[1]); dst = os.path.join(root, 'out/film'); os.makedirs(dst, exist_ok=True)
man = json.load(open(out + '/scene/scene.json')); T = root + ('/out/tex1k' if os.path.exists(root + '/out/tex1k/layers.json') else '/out/tex'); layers = json.load(open(root + '/out/tex/layers.json')); N = Image.open(f'{T}/{layers[0]}_a.webp').size[0] # out/tex1k: the same drawings at twice the size (TEXN=1024 TEXOUT=out/tex1k src/tex/make.py)
for k in 'an':
    with open(f'{dst}/tex_{k}.raw', 'wb') as f:
        for l in layers:
            im = Image.open(f'{T}/{l}_{k}.webp').convert('RGBA'); assert im.size == (N, N), (l, im.size); f.write(np.asarray(im)[::-1].tobytes())
def muted(im): # old wool carpets: darker and less loud than their patterns were drawn
    a = np.asarray(im).astype(np.float32); c = a[..., :3]; l = (c @ np.float32([.3, .59, .11]))[..., None]; a[..., :3] = np.clip((l + (c - l) * .80) * .74, 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
from crisp import crisp
from scipy import ndimage as nd
share = None
if sys.argv[1] == 'out/fm': # the film's copy: no picture larger than the camera can see (need.py)
    try: os.chdir(root); sys.path.insert(0, root + '/tools/film'); import need; share = need.shares('out/fm')
    except Exception as e: print('pictures stay whole:', e)
pics, off = [], 0
with open(dst + '/pics.raw', 'wb') as f:
    for p in man['pics']:
        n = p['f'].split('/')[-1]; big = share is not None and os.path.exists(dst + '/art/' + n); im = Image.open(dst + '/art/' + n if big else root + '/src/' + p['f']).convert('RGBA')
        k = {'tap_faith.webp': .5, 'tap_prudence.webp': .25}.get(n, 0) # photographs a telephone has sharpened: contours back to woven wool
        if k: c = np.asarray(im).astype(np.float32); g = [nd.gaussian_filter(c[..., :3], (z, z, 0)) for z in (.8, 3.2)]; c[..., :3] -= k * (g[0] - g[1]); im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), 'RGBA')
        q = 1 if share is None else share[len(pics)] / (im.size[0] * im.size[1]) ** .5 # points the camera can see for every point there is, each way
        if q > 1.7 and not big and not p.get('cut') and not p.get('rep') and max(im.size) > 200: im = crisp(im, min(2.6, q / 1.25, 5200 / max(im.size)))
        elif q < .92: im = im.resize((max(16, round(im.size[0] * q)), max(16, round(im.size[1] * q))), Image.LANCZOS)
        im = muted(im) if re.search(r'rug|ushak|smyrna|ziegler', p['f']) and not re.search('savonn|louis15', p['f']) else im; b = np.asarray(im)[::-1].tobytes(); f.write(b); pics.append(dict(off=off, pw=im.size[0], ph=im.size[1], w=p.get('w', 1), h=p.get('h', 1), m=p['m'], fl=(1 if p.get('cut') else 0) | (2 if p.get('rep') else 0))); off += len(b)
json.dump(dict(N=N, layers=len(layers), pics=pics), open(dst + '/assets.json', 'w')); print(len(layers), 'layers of', N, ';', len(pics), 'pictures', round(off / 1e6), 'MB')
