# commons.py <category> <out.json> : list files in a Commons category with url, size, licence, author
import json,sys,subprocess,urllib.parse
cat,out=sys.argv[1],sys.argv[2]
res=[];cont={}
while True:
    p={"action":"query","generator":"categorymembers","gcmtitle":cat,"gcmtype":"file","gcmlimit":"50","prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":"1600","format":"json"}
    p.update(cont)
    r=subprocess.run(["curl","-s","-m","40","-A","house-model-research/1.0","https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)],capture_output=True)
    d=json.loads(r.stdout)
    for x in d.get("query",{}).get("pages",{}).values():
        i=x["imageinfo"][0]; m=i.get("extmetadata",{})
        res.append(dict(title=x["title"],url=i["url"],thumb=i.get("thumburl"),w=i["width"],h=i["height"],lic=m.get("LicenseShortName",{}).get("value"),artist=m.get("Artist",{}).get("value","")[:80],desc=(m.get("ImageDescription",{}).get("value") or "")[:200]))
    if "continue" in d: cont=d["continue"]
    else: break
json.dump(res,open(out,"w"),indent=0)
print("##",cat,len(res))
for x in sorted(res,key=lambda a:a["title"]): print(x["title"][5:95],'|',x["w"],x["h"],'|',x["lic"])
