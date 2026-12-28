# land.py : terrain grids, far mountains, tree list and garden outlines -> src/plan/land.json (house metres, heights in cm)
import numpy as np, json, math, glob, base64
from scipy import ndimage as nd
from PIL import Image, ImageDraw
d=np.load('ref/dem/grid.npz'); G,T,B=d['G'].astype(float),d['T'],d['B']; sx,sy,v0,u0,a,_=np.load('ref/lidar/register.npy'); r=math.radians(a); la0,lo0=35.5406,-82.5523
PX=lambda p:(p-517)*.1088; PZ=lambda p:(p-283)*.1072
# made ground: everything inside these outlines is built as flat polygons, so the terrain under it is pulled down to its surroundings
made=[[(-46,19),(-46,262),(46,262),(46,36),(57,36),(57,25),(66,22),(66,-10.5),(53,-10.5),(53,-20.5),(-6,-20),(-6,-11),(-34,-11),(-34,-12.5),(-49,-12.5),(-51.5,-9),(-51.5,-5),(-63.5,-2),(-63.5,19)],[(-157.4,-9),(-157.4,18.6),(-57,18.6),(-57,-26.6),(-149,-26.6),(-149,-20)],[(-73.4,18.6),(-73.4,236),(-46,236),(-46,18.6)],[(56,14),(75,14),(75,46),(56,46)]]
im=Image.new('L',(880,880)); D=ImageDraw.Draw(im)
for p in made: D.polygon([(x+440,z+440) for x,z in p],fill=1)
M=np.asarray(im)>0; wide=nd.binary_dilation(M,iterations=2); idx=nd.distance_transform_edt(wide,return_distances=False,return_indices=True); F=G[tuple(idx)]; F=np.where(wide,nd.gaussian_filter(F,2),F)
flat=[(made[0],-1.15),(made[1],-2.5),(made[2],-3.45),(made[3],-1.3)]
# terrain under made ground must stay below it
for p,y in flat:
    q=Image.new('L',(880,880)); ImageDraw.Draw(q).polygon([(x+440,z+440) for x,z in p],fill=1); q=np.asarray(q)>0; F=np.where(q,np.minimum(F,y-.6),F)
def at(A,x,z): return nd.map_coordinates(A,[[np.clip(z+439.5,0,879)],[np.clip(x+439.5,0,879)]],order=1)[0,0]
def grid(x0,z0,s,nx,nz):
    xs=x0+s*np.arange(nx+1); zs=z0+s*np.arange(nz+1); A=nd.gaussian_filter(F,s/3.2) if s>3 else F
    return nd.map_coordinates(A,np.meshgrid(np.clip(zs+439.5,0,879),np.clip(xs+439.5,0,879),indexing='ij'),order=1)
near=dict(x0=-180,z0=-90,s=2.5,nx=126,nz=66); mid=dict(x0=-432,z0=-432,s=8,nx=108,nz=108); hn=grid(**near); hm=grid(**mid)
enc=lambda A:[int(v) for v in np.round(A*100).reshape(-1)]
# far: polar rings out of the elevation tiles
def tilez(z):
    P={}
    for f in glob.glob('ref/dem/tiles/%d_*.png'%z): _,i,j=f.split('/')[-1][:-4].split('_'); P[(int(i),int(j))]=np.asarray(Image.open(f).convert('RGB')).astype(float)
    i0=min(i for i,_ in P); j0=min(j for _,j in P); i1=max(i for i,_ in P); j1=max(j for _,j in P); A=np.zeros(((j1-j0+1)*256,(i1-i0+1)*256))
    for (i,j),q in P.items(): A[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
    return A,i0,j0
TZ={z:tilez(z) for z in (10,12,14)}
def elev(X,Z,R):
    px=X/.1088+517; pz=Z/.1072+283; v=px*sx+v0; u=pz*sy+u0; x=u*math.cos(r)-v*math.sin(r); y=u*math.sin(r)+v*math.cos(r); lon=lo0+x/(math.cos(math.radians(la0))*111319.49); lat=la0+y/110946
    z=14 if R<1900 else 12 if R<8300 else 10; A,i0,j0=TZ[z]; n=2**z; tx=((lon+180)/360*n-i0)*256; ty=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-j0)*256; A=nd.gaussian_filter(A,1.2) if z==10 else A
    return nd.map_coordinates(A,[ty-.5,tx-.5],order=1,mode='nearest')-682.65
rings=[395*(1.0)*1.115**k for k in range(46)]; rings=[q for q in rings if q<52000]; N=300; th=np.arange(N)/N*2*math.pi; far=[]
for R in rings: far.append(elev(R*np.cos(th),R*np.sin(th),R)-(R*R/(2*6371000*1.15)))
far=np.array(far); print('far',far.shape,far.min(),far.max())
# trees: local tops of the canopy
S=nd.gaussian_filter(T,1.0); pk=(S==nd.maximum_filter(S,size=7))&(S>4.0); js,is_=np.nonzero(pk); L=[]
order=np.argsort(-S[js,is_]); occ=np.zeros_like(S,bool); rng=np.random.default_rng(3)
for q in order:
    j,i=js[q],is_[q]; h=float(T[max(0,j-1):j+2,max(0,i-1):i+2].max()); x,z=i-439.5,j-439.5; rad=max(1.6,min(8.5,h*(.23 if h>14 else .32)))
    y,xg=np.ogrid[-9:10,-9:10]
    if occ[j,i] or (abs(x)<52 and -27<z<24) : continue
    k=int(max(2,rad*.72)); occ[max(0,j-k):j+k+1,max(0,i-k):i+k+1]=True; L.append([round(x,1),round(z,1),round(float(F[j,i]),2),round(h,1),round(rad,1)])
print('trees',len(L), 'within 150 m',sum(1 for t in L if math.hypot(t[0],t[1]-60)<150))
# garden outlines from the map
def P(lo,la):
    x=(lo-lo0)*math.cos(math.radians(la0))*111319.49; y=(la-la0)*110946; u=x*math.cos(r)+y*math.sin(r); v=-x*math.sin(r)+y*math.cos(r); return [round(((v-v0)/sx-517)*.1088,2),round(((u-u0)/sy-283)*.1072,2)]
O={}
for e in json.load(open('ref/osm.json'))['elements']:
    t=e.get('tags',{}); 
    if 'geometry' in e and any(k in t for k in('natural','landuse','leisure','building','highway','barrier')): O[str(e['id'])]=dict(t=t.get('natural') or t.get('landuse') or t.get('building') or t.get('highway') or t.get('barrier') or t.get('leisure'),p=[P(q['lon'],q['lat']) for q in e['geometry']])
keep={k:v for k,v in O.items() if all(abs(x)<330 and abs(z)<330 for x,z in v['p'])}
json.dump(dict(near={**near,'h':enc(hn)},mid={**mid,'h':enc(hm)},far=dict(n=N,R=[round(q,1) for q in rings],h=[int(round(v)) for v in far.reshape(-1)]),trees=L,osm=keep),open('src/plan/land.json','w'),separators=(',',':'))
