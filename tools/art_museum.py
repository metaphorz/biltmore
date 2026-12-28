# art_museum.py out.json queries.txt : search the Cleveland and Chicago museums' open-access collections (CC0 only); one line per hit
import json,sys,subprocess,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
out,ql=sys.argv[1:3]; res={}
try: res=json.load(open(out))
except Exception: pass
UA="house-model-research/1.0"
def get(u):
    for t in range(3):
        r=subprocess.run(["curl","-s","-m","20","-A",UA,u],capture_output=True)
        try: return json.loads(r.stdout)
        except Exception: time.sleep(1.5*(t+1))
    return None
def cma(q):
    d=get("https://openaccess-api.clevelandart.org/api/artworks/?"+urllib.parse.urlencode({"q":q,"cc0":"1","has_image":"1","limit":"6","fields":"title,creators,images,creation_date"}))
    if d is None: return None
    L=[]
    for x in d.get("data",[]):
        im=(x.get("images") or {}).get("web") or {}
        if im: L.append(dict(src="CMA",title=x["title"],by=((x.get("creators") or [{}])[0].get("description") or "")[:40],date=x.get("creation_date"),url=im["url"],w=int(im["width"]),h=int(im["height"]),big=((x["images"].get("print") or {}).get("url"))))
    return L
def aic(q):
    d=get("https://api.artic.edu/api/v1/artworks/search?"+urllib.parse.urlencode({"q":q,"query[term][is_public_domain]":"true","limit":"6","fields":"title,artist_title,image_id,date_display,thumbnail"}))
    if d is None: return None
    L=[]
    for x in d.get("data",[]):
        if x.get("image_id"): t=x.get("thumbnail") or {}; L.append(dict(src="AIC",title=x["title"],by=(x.get("artist_title") or "")[:40],date=x.get("date_display"),url="https://www.artic.edu/iiif/2/%s/full/843,/0/default.jpg"%x["image_id"],w=t.get("width") or 0,h=t.get("height") or 0))
    return L
def one(a):
    k,q=a.split("=",1)
    if res.get(k): return k,q,res[k]
    A,B=cma(q),aic(q)
    return k,q,None if A is None and B is None else (A or [])+(B or [])
Q=[a.strip() for a in open(ql) if a.strip() and a[0]!="#"]
with ThreadPoolExecutor(2) as ex:
    for k,q,L in ex.map(one,Q):
        print("##",k,"|",q,"" if L is not None else "| no answer")
        if L is not None: res[k]=L
        for n,x in enumerate(L or []): print("  ",n,x["src"],x["title"][:58],"|",x["by"],"|",x["date"],"|",x["w"],x["h"])
json.dump(res,open(out,"w"),indent=0)
