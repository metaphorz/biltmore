# art_find.py out.json "key=query" ... : search Commons for pictures of works (3 at a time); prints the best few with size and licence, and says when a request was refused
import json,sys,subprocess,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; res={}
try: res=json.load(open(out))
except Exception: pass
def one(a):
    k,q=a.split("=",1)
    p={"action":"query","generator":"search","gsrsearch":q,"gsrnamespace":"6","gsrlimit":"10","prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiextmetadatafilter":"LicenseShortName|Artist","format":"json"}
    err="?"
    for t in range(4):
        r=subprocess.run(["curl","-s","-m","20","-w","\n%{http_code}","-A","house-model-research/1.0","https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)],capture_output=True)
        b,_,c=r.stdout.rpartition(b"\n")
        try: d=json.loads(b); err=None; break
        except Exception: err=c.decode()+" "+b[:80].decode("utf8","replace"); time.sleep(2*(t+1))
    if err: return k,q,None,err
    if "error" in d: return k,q,None,str(d["error"])[:120]
    L=[]
    for x in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda a:a.get("index",99)):
        if "imageinfo" not in x: continue
        i=x["imageinfo"][0]
        if not i["mime"].startswith("image/") or i["mime"] in("image/svg+xml","image/gif","image/vnd.djvu"): continue
        L.append(dict(title=x["title"][5:],url=i["url"].split("?")[0],w=i["width"],h=i["height"],lic=i.get("extmetadata",{}).get("LicenseShortName",{}).get("value")))
    return k,q,L,None
with ThreadPoolExecutor(3) as ex:
    for k,q,L,e in ex.map(one,sys.argv[2:]):
        print("##",k,"|",q,"| REFUSED "+e if e else "")
        if L is not None: res[k]=L
        for n,x in enumerate((L or [])[:6]): print("  ",n,x["title"][:96],"|",x["w"],x["h"],"|",x["lic"])
json.dump(res,open(out,"w"),indent=0)
