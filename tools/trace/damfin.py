import numpy as np, os
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, label, binary_dilation
S='out/trace/'
m=np.load(S+'dam_m.npy').copy(); cov=np.load(S+'dam_cov.npy')>.35; NV,NS=m.shape; H2=NV//2
bad=~cov; big=np.zeros_like(bad); big[573:772,0:92]=True; big[0:146,934:]=True; big[1196:,934:]=True
# thin strips between two copies: widen, then carry the rows from above and below into the middle
st=bad&~big; st=np.roll(binary_dilation(np.roll(st,300,0),structure=np.ones((5,5))),-300,0)&~big
for x in range(NS):
    c=st[:,x]
    if not c.any(): continue
    r=np.roll(c,300); q=np.roll(m[:,x],300); i=0
    while i<NV:
        if r[i]:
            j=i
            while j<NV and r[j]: j+=1
            h=(i+j)//2; q[i:h]=q[i-1]; q[h:j]=q[min(j,NV-1)]; i=j
        else: i+=1
    m[:,x]=np.roll(q,-300)
im=Image.fromarray((m*255).astype(np.uint8)); d=ImageDraw.Draw(im)
def poly(P,v=255): d.polygon([tuple(p) for p in P],fill=v)
def line(P,w,v=255): d.line([tuple(p) for p in P],fill=v,width=w,joint='curve')
def cub(a,b,c,e,n=24): t=np.linspace(0,1,n)[:,None]; a,b,c,e=map(np.array,(a,b,c,e)); return ((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*e).tolist()
# right of the axis: end of the arch, band, horn, small hook
d.rectangle((0,573,91,771),fill=0)
poly(cub((25,571),(22,612),(36,658),(70,688))+[(92,688),(92,571)])
line(cub((62,570),(64,584),(74,594),(93,596)),6,0); line(cub((93,675),(78,672),(64,662),(54,646)),6,0)
line(cub((-4,706),(26,705),(52,700),(80,684)),9)
poly(cub((20,772),(34,748),(50,728),(60,700))+cub((72,700),(77,724),(81,748),(82,772))); line(cub((35,772),(44,756),(52,742),(58,730)),5,0)
poly([(92,706),(92,731)]+cub((86,728),(80,722),(76,712),(72,696)))
# left of the axis, half a repeat higher
d.rectangle((934,0,1024,145),fill=0); d.rectangle((934,1196,1024,1254),fill=0)
poly([(933,1195)]+cub((999,1195),(999,1216),(997,1236),(994,1256))+[(933,1256)]); line(cub((975,1194),(975,1216),(968,1236),(956,1256)),6,0)
poly([(933,-2)]+cub((994,-2),(990,26),(976,46),(950,60))+[(933,58)]); line(cub((956,-2),(950,8),(942,14),(932,18)),5,0); line(cub((932,45),(946,45),(958,40),(968,30)),6,0)
line(cub((944,56),(972,72),(998,78),(1028,79)),9)
poly(cub((1003,146),(990,120),(974,100),(964,72))+cub((952,72),(947,96),(943,120),(940,146))); line(cub((988,146),(980,130),(972,116),(966,104)),5,0)
poly([(933,75),(933,105)]+cub((938,102),(944,94),(948,84),(952,66)))
m=np.asarray(im)>127
T=np.concatenate([m,np.roll(m,H2,0)],1); W=lambda a:np.pad(a.astype(float),24,mode='wrap'); g=gaussian_filter(W(T),1.7)[24:-24,24:-24]; T=g>.5
def clean(m,n,val): l,c=label(np.pad(m==val,40,mode='wrap')); z=np.bincount(l.ravel()); q=((l>0)&(z[l]<n))[40:-40,40:-40]; m=m.copy(); m[q]=not val; return m
T=clean(clean(T,110,False),110,True)
print(T.shape,T.mean()); Image.fromarray((T*255).astype(np.uint8)).convert('1').save(S+'damroom.png',optimize=True); print(os.path.getsize(S+'damroom.png'))
V=np.roll(T,(200,300),(0,1)); Image.fromarray((V*190+40).astype(np.uint8)).crop((900,0,2048,1254)).save(S+'z.png')
