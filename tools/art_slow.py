# art_slow.py out.json queries.txt : one search at a time, well spaced, waits longer when the site says it is busy; resumes
import json,sys,subprocess,urllib.parse,time
out,ql=sys.argv[1:3]; res={}
try: res=json.load(open(out))
except Exception: pass
gap=4
for a in open(ql):
    a=a.strip()
    if not a or a[0]=="#": continue
    k,q=a.split("=",1)
    if res.get(k): continue
    if q.startswith("Category:"): p={"action":"query","generator":"categorymembers","gcmtitle":q,"gcmtype":"file","gcmlimit":"50"}
    else: p={"action":"query","generator":"search","gsrsearch":q,"gsrnamespace":"6","gsrlimit":"10"}
    p.update({"prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiextmetadatafilter":"LicenseShortName","format":"json","maxlag":"5"})
    for t in range(6):
        r=subprocess.run(["curl","-s","-m","25","-A","house-model-research/1.0","https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)],capture_output=True)
        try: d=json.loads(r.stdout)
        except Exception: d={"error":1}
        if "error" not in d: break
        time.sleep(15*(t+1))
    if "error" in d: print("##",k,"| refused",flush=True); continue
    L=[]
    for x in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda a:a.get("index",99)):
        if "imageinfo" not in x: continue
        i=x["imageinfo"][0]
        if not i["mime"].startswith("image/") or i["mime"] in("image/svg+xml","image/gif","image/vnd.djvu"): continue
        L.append(dict(title=x["title"][5:],url=i["url"].split("?")[0],w=i["width"],h=i["height"],lic=i.get("extmetadata",{}).get("LicenseShortName",{}).get("value")))
    res[k]=L; json.dump(res,open(out,"w"),indent=0); print("##",k,"|",q)
    for n,x in enumerate(L[:(50 if q.startswith("Cat") else 7)]): print("  ",n,x["title"][:96],"|",x["w"],x["h"],"|",x["lic"])
    sys.stdout.flush(); time.sleep(gap)
print("END",flush=True)
