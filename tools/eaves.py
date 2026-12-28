# zoomed scan sections at the eaves with the model's roof line and shell walls: eaves.py out.jpg "name x|y at half lo hi zlo" …
import json,subprocess,sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='./'
J=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {ROOFS,FLATS} from '"+R+"src/plan/roofs.js'; console.log(JSON.stringify({ROOFS,FLATS}))"]))
d=np.load(R+'ref/lidar/plan_pts.npz'); PX,PY,Z=d['px'],d['py'],d['z']-682.65
A=sys.argv[2:]; n=len(A); c=min(6,n); r=-(-n//c); fig,ax=plt.subplots(r,c,figsize=(c*4,r*4.1),squeeze=False)
def cut(P,ax_,at):
    o=[]; k=1 if ax_=='x' else 0
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]
        if (a[k]>at)!=(b[k]>at): t=(at-a[k])/(b[k]-a[k]); o.append([a[j]+(b[j]-a[j])*t for j in range(3)])
    return o
for i,s in enumerate(A):
    nm,k,at,h,lo,hi,z0=s.split(); at,h,lo,hi,z0=map(float,(at,h,lo,hi,z0)); a=ax[i//c][i%c]; u,v=(PX,PY) if k=='x' else (PY,PX); f=.1088 if k=='x' else .1072; w=(hi-lo)*f; q=(np.abs(v-at)<h)&(u>lo)&(u<hi)&(Z>z0)&(Z<z0+w)
    a.scatter(u[q],Z[q],s=5,c='#146',lw=0,alpha=.7); a.set_title(nm+f' {"py" if k=="x" else "px"} {at:.0f}±{h:.0f}',fontsize=9)
    for l,col in (('ROOFS','r'),('FLATS','m')):
        for o in J[l]:
            F=[]
            if l=='FLATS': F=[[[x[0],x[1],o['y']] for x in o['p']]]
            else:
                for m in range(len(o['rings'])-1):
                    p,g=o['rings'][m],o['rings'][m+1]; e=len(p); F+=[[p[j],p[(j+1)%e],g[(j+1)%e],g[j]] for j in range(e-1 if o.get('open') else e) if j not in o.get('skip',[])]
            for P in F:
                T=cut(P,k,at)
                if len(T)>=2: a.plot([t[0 if k=='x' else 1] for t in T],[t[2] for t in T],col+'-',lw=1)
    a.set_xlim(lo,hi); a.set_ylim(z0,z0+w); a.grid(alpha=.4); a.set_xticks(np.arange(np.ceil(lo/5)*5,hi+.1,5)); a.set_yticks(np.arange(z0,z0+w,.5)); a.set_aspect(1/f); a.tick_params(labelsize=6.5)
plt.tight_layout(); plt.savefig(R+sys.argv[1],dpi=88); print(sys.argv[1])
