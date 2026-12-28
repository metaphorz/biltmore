# art_aic.py queries.txt part of : more public-domain prints from the Art Institute of Chicago. Lines "group|search|how many"
import json,sys,subprocess,urllib.parse,time,os
UA="house-model-research/1.0"; D="ref/more"; k,n=int(sys.argv[2]),int(sys.argv[3]); L={}; Q=[l.strip().split("|") for l in open(sys.argv[1]) if l.strip() and l[0]!="#"][k::n]
def run(a): return subprocess.run(["curl","-s","-m","20","-A",UA]+a,capture_output=True)
for g,q,c in Q:
    d={}
    for t in range(2):
        try: d=json.loads(run(["https://api.artic.edu/api/v1/artworks/search?"+urllib.parse.urlencode({"q":q,"query[term][is_public_domain]":"true","limit":str(int(c)*3),"fields":"id,title,artist_title,image_id,date_display,date_end,thumbnail,artwork_type_title"})]).stdout); break
        except Exception: time.sleep(1.5)
    m=0
    for x in d.get("data",[]):
        t=x.get("thumbnail") or {}; w,h=t.get("width") or 0,t.get("height") or 1
        if not x.get("image_id") or x.get("artwork_type_title")!="Print" or (x.get("date_end") or 1900)>1925 or not .42<w/h<2.4 or m>=int(c): continue
        i="a%s"%x["id"]; f=f"{D}/{g}/{i}.jpg"; os.makedirs(os.path.dirname(f),exist_ok=True); u="https://www.artic.edu/iiif/2/%s/full/843,/0/default.jpg"%x["image_id"]
        if not os.path.exists(f): run(["-o",f,u])
        if os.path.exists(f) and os.path.getsize(f)>8000: L[i]=dict(g=g,title=x["title"],by=x.get("artist_title") or "",date=x.get("date_display"),url=u,w=w,h=h); m+=1
        elif os.path.exists(f): os.remove(f)
    print(m,q)
json.dump(L,open(f"{D}/aic{k}.json","w"),indent=0)
