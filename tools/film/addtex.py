# addtex.py LAYER… : puts newly drawn cloths and stones (out/tex1k) into the film's packed textures: a known layer is replaced, a new one goes to the end. For an exchange in the middle of a run, while the film is stopped (assets.py packs everything afresh)
import json, os, sys
import numpy as np
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(root)
A = json.load(open('out/film/assets.json')); L = json.load(open('out/tex/layers.json')); N, n0 = A['N'], A['layers']; b = N * N * 4
for k in 'an': assert os.path.getsize(f'out/film/tex_{k}.raw') == n0 * b, 'packed textures and assets.json do not belong together'
new = [l for l in L[n0:] if l not in sys.argv[1:]]; assert not new, f'also new: {new}'
for k in 'an':
    with open(f'out/film/tex_{k}.raw', 'r+b') as f:
        for l in sorted(sys.argv[1:], key=L.index):
            im = Image.open(f'out/tex1k/{l}_{k}.webp').convert('RGBA'); assert im.size == (N, N), (l, im.size); f.seek(L.index(l) * b); f.write(np.asarray(im)[::-1].tobytes())
A['layers'] = len(L); json.dump(A, open('out/film/assets.json', 'w')); print(n0, '->', len(L), 'layers;', ', '.join(sys.argv[1:]))
for k in 'an': assert os.path.getsize(f'out/film/tex_{k}.raw') == len(L) * b
