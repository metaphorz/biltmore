"""luma.py SHEETDIR FPS : mean brightness of each contact sheet picture (0-100), to find stretches that are too dark or too bright"""
import sys, glob, re, numpy as np
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + '/*_[0-9][0-9][0-9][0-9][0-9].jpg')); fps = float(sys.argv[2]); r = []
for p in f:
    a = np.asarray(Image.open(p).convert('L').resize((128, 72)), float) / 2.55; r.append((int(re.findall(r'(\d+)\.jpg', p)[0]) / fps, a.mean(), np.percentile(a, 95)))
L = ''
for t, m, h in r: L += f'{t:6.0f}s {m:4.0f}/{h:3.0f}' + ('*' if m < 17 else ' '); L += '\n' if len(L.split('\n')[-1]) > 125 else ''
print(L); print('mean', round(float(np.mean([x[1] for x in r])), 1))
