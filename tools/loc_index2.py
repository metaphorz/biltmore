import json,sys,time,subprocess,os,urllib.parse
out=sys.argv[1]; q=sys.argv[2]; pages=[int(a) for a in sys.argv[3:]]
UA="house-model-research/1.0"
for p in pages:
    f="%s/p%02d.json"%(out,p)
    if os.path.exists(f): continue
    u="https://www.loc.gov/pictures/search/?q=%s&fo=json&c=100&sp=%d"%(urllib.parse.quote(q),p)
    for t in range(12):
        r=subprocess.run(["curl","-s","-L","-m","60","-A",UA,u],capture_output=True)
        try:
            d=json.loads(r.stdout); json.dump(d,open(f,"w")); print("page",p,len(d["results"]),flush=True); break
        except Exception:
            print("retry",p,r.stdout[:60],flush=True); time.sleep(8)
    time.sleep(2)
