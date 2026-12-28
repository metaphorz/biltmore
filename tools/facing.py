# facing.py OUTDIR [min] [--holes] : reversed or missing surfaces a visitor would look through. Run by tools/facing.sh
import sys,json,numpy as np
from PIL import Image,ImageDraw
D=sys.argv[1]; mn=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 40; holes='--holes' in sys.argv
s=json.load(open(D+'/scene/scene.json')); Z=[z['id'] for z in s['zones']]; M=[m['n'] for m in s['mats']]; a=np.fromfile(D+'/facing.bin',np.float32).reshape(-1,10); a=a[a[:,8]>.14]; ex=np.array([bool(z.get('ext')) for z in s['zones']]); a=a[~ex[a[:,6].astype(int)]] # gap to the next surface behind; the outer shell is drawn separately
if holes: a=a[a[:,8]>90]
G={}
for r in a:
    m=int(r[7]); k=(int(r[6]),'picture' if m>=len(M) else M[m]); G.setdefault(k,[]).append(r)
L=[]
for k,v in G.items():
    v=np.array(v); left=np.ones(len(v),bool)
    while left.any(): # clusters of 1.6 m
        w=v[left]; c=w[0,3:6]
        for _ in range(4): n=np.linalg.norm(w[:,3:6]-c,axis=1)<1.6; c=w[n,3:6].mean(0)
        n=np.linalg.norm(v[:,3:6]-c,axis=1)<1.6; n&=left
        if not n.any(): n=left.copy()
        w=v[n]; left&=~n; e,cnt=np.unique(w[:,9],return_counts=True); b=e[cnt.argmax()]; q=w[w[:,9]==b]; L.append((len(w),cnt.max(),k,q[:,3:6].mean(0),q[0,:3],w[:,3:6].min(0),w[:,3:6].max(0)))
L=[l for l in L if l[0]>=mn or l[1]>=12]; L.sort(key=lambda l:-l[0]); O=[]
for i,(n,b,k,h,e,lo,hi) in enumerate(L):
    p=lambda v:(v[0]/.1088+517,v[2]/.1072+283,v[1]); H=p(h); E=p(e); print(f"{i:3d} {n:5d} max {b:3d} {Z[k[0]]:10s} {k[1]:9s} hit px {H[0]:.1f} py {H[1]:.1f} y {H[2]:.2f}  eye px {E[0]:.1f} py {E[1]:.1f} y {E[2]-1.62:.2f}  size {hi[0]-lo[0]:.1f} {hi[1]-lo[1]:.1f} {hi[2]-lo[2]:.1f}")
    O.append(dict(name=f"{i:03d}_{Z[k[0]]}_{k[1]}",eye=[float(x) for x in e],look=[float(x) for x in h],fov=64,w=420,h=300,spp=6,mode=2))
json.dump(O,open(D+'/facing.json','w')); print(len(L),'places,',len(a),'sight lines')
