# art_more.py queries.txt : more CC0 prints from the Cleveland Museum of Art. Lines "group|search or artists=…|how many". Pictures go to ref/more/<group>/, list to ref/more/list.json
import json,sys,subprocess,urllib.parse,time,os,re
from concurrent.futures import ThreadPoolExecutor
UA="house-model-research/1.0"; D="ref/more"; L={}
try: L=json.load(open(D+"/list.json"))
except Exception: pass
def get(u):
    for t in range(3):
        r=subprocess.run(["curl","-s","-m","25","-A",UA,u],capture_output=True)
        try: return json.loads(r.stdout)
        except Exception: time.sleep(1.5*(t+1))
    return {}
def q1(a):
    g,q,n=a; p={"cc0":"1","has_image":"1","limit":str(int(n)*3),"type":"Print","fields":"id,title,creators,images,creation_date,creation_date_latest"}
    k,_,v=q.partition("="); p.update({k:v} if v else {"q":q}); d=get("https://openaccess-api.clevelandart.org/api/artworks/?"+urllib.parse.urlencode(p)); R=[]
    for x in d.get("data",[]):
        im=(x.get("images") or {}).get("web") or {}; big=(x.get("images") or {}).get("print") or {}
        if not im or (x.get("creation_date_latest") or 1900)>1925: continue
        w,h=int(im["width"]),int(im["height"])
        if not .42<w/h<2.4: continue
        R.append((g,str(x["id"]),dict(title=x["title"],by=((x.get("creators") or [{}])[0].get("description") or "")[:60],date=x.get("creation_date"),url=im["url"],w=w,h=h)))
    return q,R[:int(n)]
def dl(a):
    g,i,m=a; f=f"{D}/{g}/{i}.jpg"; os.makedirs(os.path.dirname(f),exist_ok=True)
    if not os.path.exists(f): subprocess.run(["curl","-s","-m","40","-A",UA,"-o",f,m["url"]])
    return os.path.exists(f) and os.path.getsize(f)>8000
Q=[l.strip().split("|") for l in open(sys.argv[1]) if l.strip() and l[0]!="#"]; J=[]
with ThreadPoolExecutor(3) as ex:
    for q,R in ex.map(q1,Q):
        print(len(R),q)
        for g,i,m in R:
            if i not in L: L[i]=dict(g=g,**m); J.append((g,i,m))
with ThreadPoolExecutor(5) as ex: ok=list(ex.map(dl,J))
json.dump(L,open(D+"/list.json","w"),indent=0); print(sum(ok),"of",len(J),"pictures")
