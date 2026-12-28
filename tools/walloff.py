# how far every outside wall face of src/plan/shell.js stands from the wall points of the laser scan: walloff.py [regex]   (median offset in metres, + = the scan's wall stands further out)
import json,re,subprocess,sys
import numpy as np
R='./'
S=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import S from '"+R+"src/plan/shell.js'; const o=[]; S({shell:(id,p,q)=>o.push({id,p,...q})}); console.log(JSON.stringify(o))"]))
d=np.load(R+'ref/lidar/plan_pts.npz'); PX,PY,Z=d['px'],d['py'],d['z']-682.65
pat=re.compile(sys.argv[1]) if len(sys.argv)>1 else None; W=1.6
print('wall edge (px,py) -> (px,py)              y range      offsets: below 7 m | 7 m and up      (points)')
for s in S:
    if pat and not pat.search(s['id']): continue
    P=s['p']; n=len(P)
    for i in range(n if s.get('closed') else n-1):
        a,b=P[i],P[(i+1)%n]; e=a[3] if len(a)>3 and a[3] else []; y0=e[0] if len(e)>0 else s['y0']; y1=e[1] if len(e)>1 else s['y1']
        D=np.array([(b[0]-a[0])*.1088,(b[1]-a[1])*.1072]); L=np.hypot(*D)
        if L<2.5: continue
        D/=L; N=np.array([-D[1],D[0]]); q=(np.abs(PX-(a[0]+b[0])/2)<L/.1/2+20)&(np.abs(PY-(a[1]+b[1])/2)<L/.1/2+20); x=(PX[q]-a[0])*.1088; y=(PY[q]-a[1])*.1072; z=Z[q]; t=x*D[0]+y*D[1]; o=x*N[0]+y*N[1]
        r=[]
        for lo,hi in ((max(y0,-4)+1.2,min(7,y1-1.2)),(max(y0+1.2,7),y1-1.2)):
            m=(t>.6)&(t<L-.6)&(np.abs(o)<W)&(z>lo)&(z<hi)
            if hi-lo<.8 or m.sum()<25: r.append('      -       '); continue
            v=o[m]; h,ed=np.histogram(v,np.arange(-W,W+.05,.1)); h=np.convolve(h,[1,2,3,2,1],'same'); c=ed[h.argmax()]+.05; w=np.abs(v-c)<.45; r.append('%+.2f ±%.2f (%d)'%(np.median(v[w]),v[w].std(),w.sum()))
        # outward normal: left of a->b in (x, z) seen from above with z towards the front
        print(s['id'].ljust(9),('%.1f,%.1f'%tuple(a[:2])).ljust(13),('%.1f,%.1f'%tuple(b[:2])).ljust(13),('%.1f..%.1f'%(y0,y1)).ljust(13),' | '.join(r))
