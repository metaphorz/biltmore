import json,glob,re,os
seen={}
for f in sorted(glob.glob('./ref/loc/pages/p*.json'))+['./ref/loc/plan1.json']:
    for x in json.load(open(f))['results']:
        im=(x.get('image') or {}).get('full') or ''
        m=re.search(r'/pnp/(.+)r\.jpg',im)
        seen[x['pk']]=(m.group(1) if m else '-', x.get('title') or '')
skip=re.compile(r'Looking Glass|Church|church|School|school|Cottage|cottage|Dairy|dairy|Village|village|Gate lodge|Lodge|Parsonage|Poultry|Swine|Farm|farm|Rectory|Office building|Railroad|depot|Passenger|Barn|barn|greenhouse|Hospital|laundry building',re.I)
rows=[]
for pk,(i,t) in seen.items():
    t2=t.replace('Biltmore, estate for George Washington Vanderbilt II, Asheville, North Carolina','BH')
    if skip.search(t2): continue
    rows.append((t2,i))
rows.sort()
for t,i in rows: print(i,'|',t[:150])
print(len(seen),len(rows))
