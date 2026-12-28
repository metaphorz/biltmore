# fits every roof face of src/plan/roofs.js to the laser scan: rooffit.py [regex]   prints the model's heights at foot and top of the face and what the scan says there
import json,re,subprocess,sys
import numpy as np
R='./'
J=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {ROOFS,RIDGES,CHIM} from '"+R+"src/plan/roofs.js'; console.log(JSON.stringify({ROOFS,RIDGES,CHIM}))"]))
d=np.load(R+'ref/lidar/plan_pts.npz'); PX,PY,Z=d['px'],d['py'],d['z']-682.65
def inside(P,x,y):
    r=np.zeros(len(x),bool); n=len(P)
    for i in range(n):
        (x0,y0),(x1,y1)=P[i],P[(i+1)%n]
        c=((y0>y)!=(y1>y)); 
        with np.errstate(divide='ignore',invalid='ignore'): r^=c&(x<(x1-x0)*(y-y0)/(y1-y0+1e-12)+x0)
    return r
free=np.ones(len(PX),bool)
for c in J['CHIM']: free&=~((np.abs(PX-c[0])<c[2]/.1088/2+4)&(np.abs(PY-c[1])<c[3]/.1072/2+4))
rng=np.random.default_rng(1); pat=re.compile(sys.argv[1]) if len(sys.argv)>1 else None
print('roof  face  foot(px,py)            model foot/top     scan foot/top    diff foot/top   points in plane')
for f in J['ROOFS']:
    if pat and not pat.search(f['id']): continue
    for k in range(len(f['rings'])-1):
        A,B=f['rings'][k],f['rings'][k+1]; n=len(A)
        for i in range(n-1 if f.get('open') else n):
            if i in f.get('skip',[]): continue
            a,b,c,e=A[i],A[(i+1)%n],B[(i+1)%n],B[i]; P=[a[:2],b[:2],c[:2],e[:2]]
            xs=[p[0] for p in P]; ys=[p[1] for p in P]; q=free&(PX>min(xs))&(PX<max(xs))&(PY>min(ys))&(PY<max(ys))
            if q.sum()<30: print(f['id'],i,'few points',q.sum()); continue
            x,y,z=PX[q],PY[q],Z[q]; m=inside(P,x,y); x,y,z=x[m],y[m],z[m]
            D=np.array([(b[0]-a[0])*.1088,(b[1]-a[1])*.1072]); L=np.hypot(*D)
            if L<.8: continue
            N=np.array([D[1],-D[0]])/L; s=((x-a[0])*.1088)*N[0]+((y-a[1])*.1072)*N[1]; st=((e[0]-a[0])*.1088)*N[0]+((e[1]-a[1])*.1072)*N[1]
            if st<0: s,st=-s,-st
            if st<.5 or len(s)<30: continue
            ok=z>min(a[2],b[2])-3; s,z=s[ok],z[ok]; best=(0,None)
            for _ in range(1500):
                u,v=rng.integers(0,len(s),2)
                if abs(s[u]-s[v])<.25*st: continue
                k1=(z[u]-z[v])/(s[u]-s[v]); k0=z[u]-k1*s[u]; c1=(np.abs(z-k0-k1*s)<.13).sum()
                if c1>best[0]: best=(c1,(k0,k1))
            if best[1] is None: print(f['id'],i,'no fit'); continue
            k0,k1=best[1]; g=np.abs(z-k0-k1*s)<.15; k1,k0=np.polyfit(s[g],z[g],1); lo,hi=s[g].min(),s[g].max(); mt=(e[2]+c[2])/2; mf=(a[2]+b[2])/2
            print('%-6s %d.%d  (%.0f,%.0f)-(%.0f,%.0f)  %6.2f %6.2f   %6.2f %6.2f   %+5.2f %+5.2f   %d/%d  s %.1f-%.1f of %.1f'%(f['id'],k,i,a[0],a[1],b[0],b[1],mf,mt,k0,k0+k1*st,k0-mf,k0+k1*st-mt,g.sum(),len(s),lo,hi,st))
print('ridges'); 
for r in J['RIDGES']:
    a,b,y=r['a'],r['b'],r['y']
    L=np.hypot(b[0]-a[0],b[1]-a[1]); T=((b[0]-a[0])/L,(b[1]-a[1])/L); t=(PX-a[0])*T[0]+(PY-a[1])*T[1]; o=-(PX-a[0])*T[1]+(PY-a[1])*T[0]; q=free&(t>4)&(t<L-4)&(np.abs(o)<7)&(Z>y-1.5)&(Z<y+3); 
    if q.sum()<20: print(a,b,y,'few'); continue
    h,e=np.histogram(Z[q],bins=np.arange(y-1.5,y+3.01,.25)); w=q&(Z>y+.45); print(a,b,y,'crest centre off by %.1f px'%np.median(o[w]) if w.sum() else '',' '.join('%.1f:%d'%(e[i],h[i]) for i in range(len(h)) if h[i]>.03*q.sum()))
