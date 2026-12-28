# texcpu.py [NAME …] : surfaces and pictures for peek.mjs as plain bytes. Without names: every layer of out/tex/layers.json (256 px) into out/film/cpu/tex.raw. With names: these pictures (at most 384 px) into out/film/cpu/pic_NAME.raw (width, height as two 32-bit numbers, then RGB)
import json, os, sys
import numpy as np
from PIL import Image
D='out/film/cpu'; os.makedirs(D,exist_ok=True)
if len(sys.argv)==1:
    L=json.load(open('out/tex/layers.json')); n=256
    with open(D+'/tex.raw','wb') as f:
        for l in L: f.write(np.asarray(Image.open(f'out/tex/{l}_a.webp').convert('RGB').resize((n,n),Image.BOX)).tobytes())
    json.dump(L,open(D+'/tex.json','w'))
    for l in L: # cut-out surfaces: what is leaf and what is air
        i=Image.open(f'out/tex/{l}_a.webp')
        if i.mode=='RGBA' and i.getextrema()[3][0]<128: open(f'{D}/cut_{l}.raw','wb').write(np.asarray(i.getchannel('A').resize((n,n),Image.BOX)).tobytes())
for a in sys.argv[1:]:
    i=Image.open(f'src/art/{a}.webp').convert('RGB'); i.thumbnail((384,384),Image.LANCZOS)
    with open(f'{D}/pic_{a}.raw','wb') as f: f.write(np.array(i.size,dtype='<u4').tobytes()); f.write(np.asarray(i).tobytes())
