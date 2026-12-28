import json,sys,time,subprocess,os,urllib.parse
out=sys.argv[1]; q=sys.argv[2]
UA="house-model-research/1.0"
items={}
p=1
fails=0
while True:
    u="https://www.loc.gov/pictures/search/?q=%s&fo=json&c=100&sp=%d"%(urllib.parse.quote(q),p)
    r=subprocess.run(["curl","-s","-L","-m","40","-A",UA,u],capture_output=True)
    try: d=json.loads(r.stdout)
    except Exception:
        fails+=1
        if fails>6: print("give up at page",p); break
        time.sleep(4); continue
    fails=0
    for x in d["results"]:
        items[x["pk"]]={"pk":x["pk"],"title":x.get("title"),"img":(x.get("image") or {}).get("full"),"date":x.get("created_published_date")}
    hits=d["search"]["hits"]
    print(p,len(d["results"]),"of",hits,flush=True)
    if p*100>=hits or not d["results"]: break
    p+=1; time.sleep(1.0)
json.dump(list(items.values()),open(out,"w"),indent=0)
print("total",len(items))
