import sys,json,numpy as np
D=sys.argv[1]; mn=int(sys.argv[2]); cap=int(sys.argv[3])
s=json.load(open(D+'/scene/scene.json')); Z=[z['id'] for z in s['zones']]; M=[m['n'] for m in s['mats']]; a=np.fromfile(D+'/airf.bin',np.float32).reshape(-1,10); ex=np.array([bool(z.get('ext')) for z in s['zones']]); a=a[a[:,8]>.14]
print(a.shape)
e,c=np.unique(a[:,9],return_counts=True); print('eyes with hits',len(e),'dist',np.percentile(c,[10,50,75,90,95,99])); bad=set(e[c>cap]); a=a[~np.isin(a[:,9],list(bad))]; print('kept',a.shape)
a=a[~ex[a[:,6].astype(int)]]
G={}
for r in a: m=int(r[7]); G.setdefault((int(r[6]),'picture' if m>=len(M) else M[m]),[]).append(r)
L=[]
for k,v in G.items():
    v=np.array(v); left=np.ones(len(v),bool)
    while left.any():
        w=v[left]; c=w[0,3:6]
        for _ in range(4): n=np.linalg.norm(w[:,3:6]-c,axis=1)<2.2; c=w[n,3:6].mean(0)
        n=np.linalg.norm(v[:,3:6]-c,axis=1)<2.2; n&=left
        if not n.any(): n=left.copy()
        w=v[n]; left&=~n; ee,cnt=np.unique(w[:,9],return_counts=True); b=ee[cnt.argmax()]; q=w[w[:,9]==b]; L.append((len(w),len(ee),k,w[:,3:6].mean(0),q[0,:3],q[:,3:6].mean(0),w[:,3:6].min(0),w[:,3:6].max(0)))
L.sort(key=lambda l:-l[1]); L=[l for l in L if l[1]>=mn]; O=[]
for i,(n,ne,k,h,ey,q,lo,hi) in enumerate(L):
    p=lambda v:(v[0]/.1088+517,v[2]/.1072+283,v[1]); Hh=p(h); E=p(ey); print(f"{i:3d} {n:5d} rays {ne:4d} eyes {Z[k[0]]:10s} {k[1]:9s} hit px {Hh[0]:.1f} py {Hh[1]:.1f} y {Hh[2]:.2f}  eye px {E[0]:.1f} py {E[1]:.1f} y {E[2]:.2f}  size {hi[0]-lo[0]:.1f} {hi[1]-lo[1]:.1f} {hi[2]-lo[2]:.1f}"); d=np.array(q)-np.array(ey); O.append(dict(name=f"{i:03d}_{Z[k[0]]}_{k[1]}",eye=[float(x) for x in ey],look=[float(x) for x in q],fov=float(np.clip(2*np.degrees(np.arctan2(6,np.linalg.norm(d))),14,70)),w=480,h=340,spp=6,mode=3))
json.dump(O,open(D+'/airf.json','w')); print(len(L),'places')
