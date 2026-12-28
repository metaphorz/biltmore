# runs.py: read exact wall edges off a plan.  usage: runs.py img dy q q q ...   q = h:y:x0:x1 | v:x:y0:y1   (coordinates in main-floor pixels; dy = row offset of that level)
# prints dark runs [start-end] with sub-pixel edges at 50% grey; thin (<2.2 px) lines are marked with '
import sys
import numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float); dy=int(sys.argv[2])
def runs(p,o):
    r=[];on=None;T=128
    for i in range(1,len(p)):
        if p[i-1]>=T>p[i]: on=i-1+(p[i-1]-T)/(p[i-1]-p[i])
        if p[i-1]<T<=p[i]:
            e=i-1+(T-p[i-1])/(p[i]-p[i-1]); s=on if on is not None else 0
            r.append((o+s+.5,o+e+.5)); on=None
    if on is not None: r.append((o+on+.5,o+len(p)))
    return ' '.join(('%.1f-%.1f'%(s,e) if e-s>=2.2 else "%.1f'"%((s+e)/2)) for s,e in r)
for q in sys.argv[3:]:
    k,c,u,v=q.split(':'); c=float(c);u=int(u);v=int(v)
    i=int(c)
    p=a[i+dy-0:i+dy+1,u:v].mean(0) if k=='h' else a[u+dy:v+dy,i:i+1].mean(1)
    print(q,'|',runs(p,u))
