# snap.py level.json : snaps axis-aligned room edges to the drawn walls and lists the gaps (doors, windows, arches) in every wall.
# level.json = {"img":"pl1.png","dy":0,"rooms":{"id":[x0,y0,x1,y1] | [[x,y],...]}}     writes level.snap.json + overlay
import sys,json
import numpy as np
from PIL import Image, ImageDraw
L=json.load(open(sys.argv[1])); dy=L['dy']; T=128
a=np.asarray(Image.open('ref/plans/'+L['img']).convert('L')).astype(float)
H,W=a.shape
def px(x,y):   # bilinear sample at main-floor pixel coordinates (pixel centres at .5)
    x=x-.5; y=y-.5+dy; i=int(np.floor(x)); j=int(np.floor(y)); fx=x-i; fy=y-j
    i=min(max(i,0),W-2); j=min(max(j,0),H-2)
    return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
def edge_snap(p,q,n,R=5.5):
    # p->q along the wall, n = outward normal; returns the offset of the wall face along n
    ln=np.hypot(q[0]-p[0],q[1]-p[1]); k=max(6,int(ln/2)); off=[]
    for t in np.linspace(.06,.94,k):
        x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t
        s=np.arange(-R,R+2.6,.25); v=np.array([px(x+n[0]*u,y+n[1]*u) for u in s])
        best=None
        for i in range(1,len(s)):
            if v[i-1]>=T>v[i]:
                e=s[i-1]+(v[i-1]-T)/(v[i-1]-v[i])*.25
                j=i
                while j<len(s) and v[j]<T: j+=1
                th=s[min(j,len(s)-1)]-e
                if (th>1.7 or j==len(s)) and e<=R and (best is None or abs(e)<abs(best)): best=e
        if best is not None: off.append(best)
    if len(off)<max(3,k*.18): return None
    off=np.array(off); m=np.median(off)
    return float(np.median(off[np.abs(off-m)<1.2])) if (np.abs(off-m)<1.2).sum()>=3 else float(m)
def gaps(p,q,n):
    ln=np.hypot(q[0]-p[0],q[1]-p[1]); best=None; s=np.arange(0,ln,.25); cov=-1
    for d in (.7,1.0,1.4,1.9,2.6,3.4,4.4):
        v=np.array([px(p[0]+(q[0]-p[0])*u/ln+n[0]*d,p[1]+(q[1]-p[1])*u/ln+n[1]*d) for u in s])
        c=(v<T).mean()
        if c>cov*1.04+.005: cov=c; best=v
    v=best; r=[];on=None
    for i in range(len(s)):
        if v[i]>=T and on is None: on=s[i]
        if (v[i]<T or i==len(s)-1) and on is not None: r.append([on,s[i]]); on=None
    m=[]
    for g in r:
        if m and g[0]-m[-1][1]<2.6: m[-1][1]=g[1]
        else: m.append(g[:])
    m=[g for g in m if g[1]-g[0]>4.5]
    ax=0 if abs(q[0]-p[0])>abs(q[1]-p[1]) else 1
    sg=1 if q[ax]>p[ax] else -1
    return [sorted([round(p[ax]+sg*g[0],1),round(p[ax]+sg*g[1],1)]) for g in m]
res={}
for k,r in L['rooms'].items():
    P=[[r[0],r[1]],[r[2],r[1]],[r[2],r[3]],[r[0],r[3]]] if not isinstance(r[0],list) else [list(map(float,p)) for p in r]
    m=len(P); ar=sum(P[i][0]*P[(i+1)%m][1]-P[(i+1)%m][0]*P[i][1] for i in range(m))
    if ar<0: P=P[::-1]
    P=[list(map(float,p)) for p in P]; E=[]
    for i in range(m):
        p,q=P[i],P[(i+1)%m]; dx,dyy=q[0]-p[0],q[1]-p[1]; l=np.hypot(dx,dyy); n=(dyy/l,-dx/l)
        axis=abs(dx)<.01 or abs(dyy)<.01
        o=edge_snap(p,q,n) if axis else None
        E.append((axis,n,o))
    Q=[p[:] for p in P]
    for i,(ax,n,o) in enumerate(E):
        if ax and o is not None:
            for j in (i,(i+1)%m):
                if abs(n[0])>.5: Q[j][0]=P[j][0]+n[0]*o
                else: Q[j][1]=P[j][1]+n[1]*o
    info=[]
    for i in range(m):
        p,q=Q[i],Q[(i+1)%m]; n=E[i][1]
        info.append({'side':('N' if n[0]>.7 else 'S' if n[0]<-.7 else 'E' if n[1]>.7 else 'W' if n[1]<-.7 else 'd'),'snap':None if E[i][2] is None else round(E[i][2],2),'gaps':gaps(p,q,n)})
    res[k]={'poly':[[round(c,1) for c in p] for p in Q],'edges':info}
json.dump(res,open(sys.argv[1].replace('.json','.snap.json'),'w'))
Z=float(sys.argv[2]) if len(sys.argv)>2 else 2
xs=[p[0] for r in res.values() for p in r['poly']]; ys=[p[1] for r in res.values() for p in r['poly']]
x0,x1,y0,y1=int(min(xs))-15,int(max(xs))+15,int(min(ys))-15,int(max(ys))+15
im=Image.open('ref/plans/'+L['img']).convert('RGB').crop((x0,y0+dy,x1,y1+dy)); im=im.resize((int(im.width*Z),int(im.height*Z)),Image.LANCZOS); d=ImageDraw.Draw(im)
for k,r in res.items():
    P=[((p[0]-x0)*Z,(p[1]-y0)*Z) for p in r['poly']]
    for i in range(len(P)): d.line([P[i],P[(i+1)%len(P)]],fill=(255,0,0) if r['edges'][i]['snap'] is not None else (255,140,0),width=2)
    d.text((P[0][0]+4,P[0][1]+4),k,fill=(0,0,255))
    m=len(r['poly'])
    for i,e in enumerate(r['edges']):
        p=r['poly'][i];
        for g in e['gaps']:
            if e['side'] in 'NS': d.line([((p[0]-x0)*Z,(g[0]-y0)*Z),((p[0]-x0)*Z,(g[1]-y0)*Z)],fill=(0,170,0),width=4)
            elif e['side'] in 'EW': d.line([((g[0]-x0)*Z,(p[1]-y0)*Z),((g[1]-x0)*Z,(p[1]-y0)*Z)],fill=(0,170,0),width=4)
im.save(sys.argv[1].replace('plan/','ref/sheets/').replace('.json','_ov.jpg'),quality=90); print(im.size)
for k,r in res.items():
    b=r['poly']; print(k,'x %.1f-%.1f y %.1f-%.1f'%(min(p[0] for p in b),max(p[0] for p in b),min(p[1] for p in b),max(p[1] for p in b)),' '.join(e['side']+('' if e['snap'] is not None else '?')+':'+','.join('%g-%g'%tuple(g) for g in e['gaps']) for e in r['edges']))
