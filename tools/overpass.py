import subprocess,sys,json
q=open(sys.argv[1]).read(); out=sys.argv[2]
for host in ("https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter","https://overpass.private.coffee/api/interpreter"):
    r=subprocess.run(["curl","-s","-m","50","-A","house-model-research/1.0",host,"--data-urlencode","data="+q],capture_output=True)
    try:
        d=json.loads(r.stdout); json.dump(d,open(out,"w")); print(host,len(d["elements"])); break
    except Exception as e: print(host,"failed",r.stdout[:120])
