# pair.py level : pairs the gaps of facing walls -> openings;  prints  id  kind  a|b  axis  centre  width  wall
import json,sys,numpy as np
l=sys.argv[1]; S=json.load(open('plan/%s.snap.json'%l)); G=[]
for r,o in S.items():
    P=o['poly']; m=len(P)
    for i,e in enumerate(o['edges']):
        if e['side'] not in 'NSEW': continue
        p,q=P[i],P[(i+1)%m]; ax=0 if e['side'] in 'EW' else 1; face=p[1-ax]
        for g in e['gaps']: G.append(dict(r=r,s=e['side'],f=face,a=g[0],b=g[1],used=False))
opp={'N':'S','S':'N','E':'W','W':'E'}; out=[]
for i,g in enumerate(G):
    if g['used'] or g['s'] not in 'NE': continue
    best=None
    for h in G:
        if h['used'] or h['s']!=opp[g['s']] or h['r']==g['r']: continue
        d=h['f']-g['f']; ov=min(g['b'],h['b'])-max(g['a'],h['a'])
        if -1<d<17 and ov>4.2 and (best is None or d-ov*.05<best[0]): best=(d-ov*.05,h,d)
    if best:
        h=best[1]; g['used']=h['used']=True; a=max(g['a'],h['a']); b=min(g['b'],h['b'])
        out.append(('I',g['r'],h['r'],g['s'],(a+b)/2,b-a,g['f'],h['f']))
for g in G:
    if not g['used']: out.append(('X',g['r'],'-',g['s'],(g['a']+g['b'])/2,g['b']-g['a'],g['f'],None))
out.sort(key=lambda o:(o[0],o[1]))
for o in out:
    k,a,b,s,c,w,f,h=o
    print('%s %-11s %-11s %s c=%.1f w=%.1f(%.2fm) f=%.1f%s'%(k,a,b,s,c,w,w*(.1072 if s in 'NS' else .1088),f,'' if h is None else ' > %.1f'%h))
