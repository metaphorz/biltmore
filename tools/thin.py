# thin.py DIR LO HI in|ext MIN : what tools/insidecheck.sh leaves out: surfaces seen from behind with another surface close behind them (LO..HI metres, inside), or on the outside of the house (ext, HI 99999); one line for each room and material, commonest first
import sys,json,numpy as np
D=sys.argv[1]; lo=float(sys.argv[2]); hi=float(sys.argv[3]); which=sys.argv[4]; mn=int(sys.argv[5])
s=json.load(open(D+'/scene/scene.json')); Z=[z['id'] for z in s['zones']]; M=[m['n'] for m in s['mats']]; a=np.fromfile(D+'/facing.bin',np.float32).reshape(-1,10); ex=np.array([bool(z.get('ext')) for z in s['zones']]); e=ex[a[:,6].astype(int)]
print(len(a),'records; outside',e.sum()); a=a[e if which=='ext' else ~e]; a=a[(a[:,8]>lo)&(a[:,8]<=hi)]; print(len(a),'in range')
G={}
for r in a:
    m=int(r[7]); G.setdefault((int(r[6]),'picture' if m>=len(M) else M[m]),[]).append(r)
L=[]
for k,v in G.items():
    v=np.array(v); left=np.ones(len(v),bool)
    while left.any():
        w=v[left]; c=w[0,3:6]
        for _ in range(4): n=np.linalg.norm(w[:,3:6]-c,axis=1)<1.6; c=w[n,3:6].mean(0)
        n=np.linalg.norm(v[:,3:6]-c,axis=1)<1.6; n&=left
        if not n.any(): n=left.copy()
        w=v[n]; left&=~n; i=len(w)//2; L.append((len(w),k,np.median(w[:,8]),w[i,3:6],w[i,:3],w[:,3:6].min(0),w[:,3:6].max(0)))
T={}
for l in L: T.setdefault(l[1],[0,None]); T[l[1]][0]+=l[0]; T[l[1]][1]=max(T[l[1]][1] or l,l,key=lambda q:q[0])
for k,(n,l) in sorted(T.items(),key=lambda q:-q[1][0]):
    if n<mn: break
    p=lambda v:(v[0]/.1088+517,v[2]/.1072+283,v[1]); H=p(l[3]); E=p(l[4]); print(f"{n:6d} {Z[k[0]]:10s} {k[1]:9s} gap {l[2]*100:5.1f} cm  hit {H[0]:.1f},{H[1]:.1f} y {H[2]:.2f}  eye {E[0]:.1f},{E[1]:.1f} y {E[2]-1.62:.2f}  size {l[6][0]-l[5][0]:.1f} {l[6][1]-l[5][1]:.1f} {l[6][2]-l[5][2]:.1f}")
