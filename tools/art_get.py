# art_get.py : fetch the listed public-domain pictures (one at a time) into ref/art/raw and write trimmed WebP copies to src/art; skips what exists; writes docs/art_sources.tsv
import json,subprocess,os,time,glob,io,urllib.parse
from PIL import Image
Image.MAX_IMAGE_PIXELS=400_000_000
C={}
for f in glob.glob("ref/art/cat*.json"):
    for k,v in json.load(open(f)).items(): C[k]=v
for L in json.load(open("ref/art/found.json")).values():
    for v in L: C.setdefault(v["title"],v)
M=json.load(open("ref/art/museum.json")); N=json.load(open("ref/art/museum2.json")); TT=json.load(open("ref/art/museum3.json")) if os.path.exists("ref/art/museum3.json") else {}; os.makedirs("ref/art/raw",exist_ok=True); src=[]
for l in open("tools/art_list.txt"):
    l=l.strip()
    if not l or l[0]=="#": continue
    name,s,crop,mx=l.split("|"); mx=int(mx); k,v=s.split(":",1)
    if k=="c":
        x=C.get(v)
        if not x: print("no such title",name,v,flush=True); continue
        u=x["url"]; w=x["w"]; info=("Wikimedia Commons",v,x["lic"])
        if max(w,x["h"])>mx*1.6:
            W=[t for t in (500,960,1280,1920) if t*max(1,x["h"]/w)>=mx][:1] or [1920]; p=u.split("/commons/")[1]
            if W[0]<w: u="https://thumb.wikimedia.org/wikipedia/commons/thumb/%s/%dpx-%s"%(p,W[0],p.split("/")[-1])
    else:
        a,i=v.split(":"); x={"m":M,"n":N,"t":TT}[k][a][int(i)]; u=x["url"]; info=({"CMA":"Cleveland Museum of Art","AIC":"Art Institute of Chicago"}[x["src"]],"%s, %s, %s"%(x["title"],x["by"],x["date"]),"CC0")
    src.append("\t".join([name,*map(str,info),u])); raw="ref/art/raw/"+name; o="src/art/%s.webp"%name
    if not os.path.exists(raw) or os.path.getsize(raw)<3000:
        for t in range(4):
            r=subprocess.run(["curl","-s","-f","-L","-m","40","-A","house-model-research/1.0 (personal non-commercial study)",u,"-o",raw])
            if r.returncode==0 and os.path.getsize(raw)>3000: break
            time.sleep(4*(t+1))
        else: print("failed",name,u,flush=True); continue
        time.sleep(.6)
    if os.path.exists(o): continue
    try: im=Image.open(raw).convert("RGB")
    except Exception as e: print("bad picture",name,e,flush=True); continue
    if crop: a,b,c,d=[float(q)/100 for q in crop.split(",")]; im=im.crop((int(a*im.width),int(b*im.height),int(c*im.width),int(d*im.height)))
    z=mx/max(im.size)
    if z<1: im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS)
    im.save(o,quality=80,method=5)
open("docs/art_sources.tsv","w").write("\n".join(src)+"\n"); print("END",len(src),flush=True)
