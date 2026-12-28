# art_cat.py out.json grep "Category name" ... : list files in Commons categories (no search engine involved); grep = regex on titles
import json,sys,subprocess,urllib.parse,time,re
out,pat=sys.argv[1:3]; rx=re.compile(pat,re.I); res={}
try: res=json.load(open(out))
except Exception: pass
def api(p):
    for t in range(4):
        r=subprocess.run(["curl","-s","-m","20","-A","house-model-research/1.0","https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({**p,"format":"json"})],capture_output=True)
        try:
            d=json.loads(r.stdout)
            if "error" not in d: return d
        except Exception: pass
        time.sleep(3*(t+1))
    return None
for c in sys.argv[3:]:
    L=[];cont={}
    if c.startswith("sub:"):
        d=api({"action":"query","list":"categorymembers","cmtitle":"Category:"+c[4:],"cmtype":"subcat","cmlimit":"200"}); print("## subcats of",c[4:],"|"," ; ".join(x["title"][9:] for x in (d or {}).get("query",{}).get("categorymembers",[]))[:1500],flush=True); continue
    if c.startswith("file:"): q={"titles":"|".join("File:"+x for x in c[5:].split("|"))}
    elif c.startswith("pre:"): q={"generator":"allimages","gaiprefix":c[4:],"gailimit":"40"}
    else: q={"generator":"categorymembers","gcmtitle":"Category:"+c,"gcmtype":"file","gcmlimit":"200"}
    for page in range(6):
        d=api({"action":"query","prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiextmetadatafilter":"LicenseShortName",**q,**cont})
        if d is None: print("##",c,"| refused"); break
        for x in d.get("query",{}).get("pages",{}).values():
            if "imageinfo" not in x: continue
            i=x["imageinfo"][0]
            if i["mime"].startswith("image/") and i["mime"] not in("image/svg+xml","image/gif","image/vnd.djvu") and rx.search(x["title"]): L.append(dict(title=x["title"][5:],url=i["url"].split("?")[0],w=i["width"],h=i["height"],lic=i.get("extmetadata",{}).get("LicenseShortName",{}).get("value")))
        if "continue" in d: cont=d["continue"]
        else: break
    print("##",c,"|",len(L),flush=True)
    for x in sorted(L,key=lambda a:a["title"]): print("  ",x["title"][:100],"|",x["w"],x["h"],"|",x["lic"]); res[x["title"]]=x
    time.sleep(.5)
json.dump(res,open(out,"w"),indent=0)
