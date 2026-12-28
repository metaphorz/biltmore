# bakenan.py OUTDIR : rooms whose baked light holds broken numbers
import sys,glob,os,numpy as np
bad=[]
for f in sorted(glob.glob(sys.argv[1]+'/bake/*.bin')):
    if f.endswith('ao.bin'): continue
    b=np.fromfile(f,np.uint8); h=b[:32].view(np.int32); W,H,nv,cx,cy,cz=h[1:7]; a=b[64:].view(np.uint16); e=(a&0x7c00)==0x7c00; n=int(e.sum())
    if n: L=W*H*6; V=nv*6; bad.append(os.path.basename(f)[:-4]); print(bad[-1],'lightmap',int(e[:L].sum()),'vertices',int(e[L:L+V].sum()),'probes',int(e[L+V:].sum()))
print(len(bad),'rooms:',','.join(bad))
