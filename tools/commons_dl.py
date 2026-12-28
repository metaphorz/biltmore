# commons_dl.py list.json outdir width : polite download of thumbnails; resumes; writes index.tsv (number, title, licence)
import json,sys,subprocess,os,time,re,urllib.parse
lst,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3])
d=sorted(json.load(open(lst)),key=lambda a:a["title"])
idx=open(os.path.join(out,"index.tsv"),"w")
n=0
for i,x in enumerate(d):
    if x["title"].lower().endswith(".tif"): continue
    idx.write("%03d\t%s\t%s\t%dx%d\t%s\n"%(i,x["title"][5:],x["lic"],x["w"],x["h"],x["url"])); idx.flush()
    f=os.path.join(out,"%03d.jpg"%i)
    if os.path.exists(f) and os.path.getsize(f)>5000: continue
    u=x["url"].split("?")[0]
    if x["w"]>w:
        p=u.split("/commons/")[1]; name=p.split("/")[-1]
        u="https://thumb.wikimedia.org/wikipedia/commons/thumb/%s/%dpx-%s"%(p,w,name)
    for t in range(5):
        r=subprocess.run(["curl","-s","-f","-L","-m","60","-A","house-model-research/1.0 (personal non-commercial study)",u,"-o",f])
        if r.returncode==0 and os.path.getsize(f)>5000: n+=1; break
        time.sleep(6*(t+1))
    else: print("failed",i,x["title"],flush=True)
    time.sleep(0.35)
print("done",n,flush=True)
