# Line the floors up with each other: correlate solid-wall masks of each level against the main floor.
import numpy as np
from PIL import Image
a=np.asarray(Image.open('ref/plans/pl1.png').convert('L')).astype(float); b=np.asarray(Image.open('ref/plans/pl2.png').convert('L')).astype(float)
def mask(im,y0,y1): return (im[y0:y1]<90).astype(float)
main=np.zeros((620,1170)); main[:]=mask(a,30,650)
def corr(im,y0g,name):
    best=None
    ref=main[20:470]           # main rows 50..500
    for dy in range(-14,15):
        for dx in range(-4,5):
            y=y0g+dy
            seg=(im[y:y+450]<90).astype(float)
            seg=np.roll(seg,dx,1)
            s=(seg[:,60:1000]*ref[:,60:1000]).sum()
            if best is None or s>best[0]: best=(s,y-50,dx)
    print(name,'row offset from main:',best[1],'dx',best[2],'score',best[0])
corr(b,1400,'second'); corr(b,712,'third'); corr(b,52,'fourth'); corr(a,716,'basement'); corr(a,1400,'sub-basement')
