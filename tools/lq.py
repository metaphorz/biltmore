# lq.py : roof profiles from the raw scan, in plan pixels.  args:  sx:px0:px1:py0:py1  -> profile along py (step 4) for that px strip;  sy:py0:py1:px0:px1 -> along px
import sys, numpy as np
d=np.load('ref/lidar/plan_pts.npz'); px,py,z=d['px'],d['py'],d['z']-682.65
for a in sys.argv[1:]:
    k,a0,a1,b0,b1=a.split(':'); a0,a1,b0,b1=map(float,(a0,a1,b0,b1)); st=4
    A,B=(px,py) if k=='sx' else (py,px)
    m=(A>=a0)&(A<a1)&(B>=b0)&(B<b1); q=((B[m]-b0)/st).astype(int); zz=z[m]; o=[]
    for i in range(int((b1-b0)/st)):
        w=zz[q==i]; o.append('%d:%s'%(b0+i*st+st/2, '-' if len(w)<2 else '%.1f/%.1f'%(np.percentile(w,95),np.median(w))))
    print(a,'|',' '.join(o))
