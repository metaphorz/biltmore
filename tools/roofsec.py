# sections through the roofs: scan points in a strip square to an eave, the model's roof line over them.  roofsec.py out.jpg "name x|y at half lo hi" …   ('x' = section along px at py = at)
import json,subprocess,sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='./'
J=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {ROOFS,FLATS} from '"+R+"src/plan/roofs.js'; console.log(JSON.stringify({ROOFS,FLATS}))"]))
d=np.load(R+'ref/lidar/plan_pts.npz'); PX,PY,Z=d['px'],d['py'],d['z']-682.65
A=sys.argv[2:]; n=len(A); c=min(4,n); r=-(-n//c); fig,ax=plt.subplots(r,c,figsize=(c*6.2,r*5),squeeze=False)
def cut(P,ax_,at):  # segments of a 3-D polygon cut by the plane
    o=[]; k=1 if ax_=='x' else 0
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]
        if (a[k]>at)!=(b[k]>at): t=(at-a[k])/(b[k]-a[k]); o.append([a[j]+(b[j]-a[j])*t for j in range(3)])
    return o
for i,s in enumerate(A):
    nm,k,at,h,lo,hi=s.split(); at,h,lo,hi=map(float,(at,h,lo,hi)); a=ax[i//c][i%c]; u,v=(PX,PY) if k=='x' else (PY,PX); q=(np.abs(v-at)<h)&(u>lo)&(u<hi); f=.1088 if k=='x' else .1072
    a.scatter(u[q],Z[q],s=2.2,c='#235',lw=0); a.set_title(nm+f'  {"py" if k=="x" else "px"} {at:.0f}±{h:.0f}',fontsize=10)
    for w in J['ROOFS']:
        for m in range(len(w['rings'])-1):
            p,g=w['rings'][m],w['rings'][m+1]; e=len(p)
            for j in range(e-1 if w.get('open') else e):
                if j in w.get('skip',[]): continue
                T=cut([p[j],p[(j+1)%e],g[(j+1)%e],g[j]],k,at)
                if len(T)==2: a.plot([t[0 if k=='x' else 1] for t in T],[t[2] for t in T],'r-',lw=1)
    for w in J['FLATS']:
        T=cut([[x[0],x[1],w['y']] for x in w['p']],k,at)
        if len(T)>=2: a.plot([t[0 if k=='x' else 1] for t in T],[t[2] for t in T],'m-',lw=.8)
    a.set_xlim(lo,hi); zz=Z[q]; y0=np.percentile(zz,1) if len(zz) else 0; w=(hi-lo)*f; a.set_ylim(max(y0,4),None); a.grid(alpha=.35); a.set_xticks(np.arange(np.ceil(lo/10)*10,hi,10)); a.set_yticks(np.arange(4,37,2)); t=np.nanmax(zz)+.5 if len(zz) else 30; a.set_ylim(max(4,t-w*.82),t); a.set_aspect(1/f); a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig(R+sys.argv[1],dpi=92); print(sys.argv[1])
