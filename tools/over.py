# model openings and roof edges drawn over a photograph: over.py CAM out.jpg u0 v0 u1 v1 zoom [side by side with STILL.jpg]   (cameras from pcam.py; c061 = the large front picture)
import json,sys,os
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import pcam
R=pcam.R; name,out=sys.argv[1:3]; u0,v0,u1,v1=map(float,sys.argv[3:7]); z=float(sys.argv[7]); C=pcam.Cam(name)
im=Image.open(R+C.photo).convert('RGB'); s=im.width/C.w; im=im.crop((int(u0*s),int(v0*s),int(u1*s),int(v1*s))).resize((int((u1-u0)*z),int((v1-v0)*z)),Image.LANCZOS); raw=im.copy(); d=ImageDraw.Draw(im)
pt=lambda uv:((uv[0]-u0)*z,(uv[1]-v0)*z)
r,q,f=pcam.axes(C.p)
for o in json.load(open(R+'out/ops.json')):
    P=np.array(o['P']); c=P.mean(0); vw=C.p[:3]-c
    if vw[0]*o['n'][0]+vw[2]*o['n'][1]<=0 or (P-C.p[:3]).dot(f).min()<1: continue
    L=[pt(a) for a in C.pm(P)]
    if max(a[0] for a in L)<0 or min(a[0] for a in L)>im.width or max(a[1] for a in L)<0 or min(a[1] for a in L)>im.height: continue
    col=(255,60,40) if o['dormer'] else (255,235,0); d.line(L+[L[0]],fill=col,width=1)
    if '-l' not in sys.argv: d.text((min(a[0] for a in L),max(a[1] for a in L)),o['id'],fill=(0,255,255))
import subprocess
J=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {ROOFS} from '"+R+"src/plan/roofs.js'; console.log(JSON.stringify(ROOFS))"]))
for w in J:
    G=[[(pcam.X(p[0]),p[2],pcam.Z(p[1])) for p in ring] for ring in w['rings']]; n=len(G[0])
    for k,ring in enumerate(G):
        for i in range(n-1 if w.get('open') else n):
            if k in (0,len(G)-1): d.line([pt(a) for a in C.pm([ring[i],ring[(i+1)%n]])],fill=(0,255,60),width=1)
    for i in range(n):
        for k in range(len(G)-1): d.line([pt(a) for a in C.pm([G[k][i],G[k+1][i]])],fill=(0,200,60),width=1)
im.save(R+out,quality=92); print(im.size)
