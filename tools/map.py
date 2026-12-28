# map.py X0 Z0 X1 Z1 zoom out.jpg : ground shading, tree height, map lines in house metres (X right = north, Z down = east)
import sys,json,math,numpy as np
from PIL import Image,ImageDraw
X0,Z0,X1,Z1=map(float,sys.argv[1:5]); k=float(sys.argv[5]); d=np.load('ref/dem/grid.npz'); G,T=d['G'],d['T']
i0,j0,i1,j1=int(X0+440),int(Z0+440),int(X1+440),int(Z1+440); g=G[j0:j1,i0:i1]; t=T[j0:j1,i0:i1]; gz,gx=np.gradient(g); sh=np.clip(.62-gx*.5-gz*.35,0,1); im=np.stack([sh,sh,sh],-1); f=np.clip((t-2)/22,0,1)[...,None]; im=im*(1-f*.75)+np.array([.1,.55,.2])*f*.75
im=Image.fromarray((im*255).astype(np.uint8)).resize((int((X1-X0)*k),int((Z1-Z0)*k)),1); D=ImageDraw.Draw(im); sx,sy,v0,u0,a,_=np.load('ref/lidar/register.npy'); r=math.radians(a); la0,lo0=35.5406,-82.5523
def P(lo,la):
    x=(lo-lo0)*math.cos(math.radians(la0))*111319.49; y=(la-la0)*110946; u=x*math.cos(r)+y*math.sin(r); v=-x*math.sin(r)+y*math.cos(r); return ((v-v0)/sx-517)*.1088,((u-u0)/sy-283)*.1072
o=json.load(open('ref/osm.json'))['elements']; col={'highway':(255,120,0),'building':(200,0,0),'landuse':(0,200,0),'natural':(0,120,255),'barrier':(160,0,200),'leisure':(200,200,0)}
for e in o:
    if 'geometry' not in e: continue
    t=e.get('tags',{}); c=next((col[q] for q in col if q in t),(120,120,120)); q=[P(p['lon'],p['lat']) for p in e['geometry']]; D.line([((x-X0)*k,(z-Z0)*k) for x,z in q],fill=c,width=2)
    if len(sys.argv)>7: x,z=q[0]; D.text(((x-X0)*k,(z-Z0)*k),str(e['id'])[-4:]+' '+(t.get('highway') or t.get('landuse') or t.get('natural') or t.get('barrier') or ''),fill=c)
s=50 if X1-X0>200 else 10
for x in range(int(X0//s+1)*s,int(X1),s): D.line([((x-X0)*k,0),((x-X0)*k,im.size[1])],fill=(90,90,90)); D.text(((x-X0)*k+2,2),str(x),fill=(255,255,0))
for z in range(int(Z0//s+1)*s,int(Z1),s): D.line([(0,(z-Z0)*k),(im.size[0],(z-Z0)*k)],fill=(90,90,90)); D.text((2,(z-Z0)*k+2),str(z),fill=(255,255,0))
im.save(sys.argv[6],quality=88); print(im.size)
