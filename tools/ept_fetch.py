# Fetch the laser-scan points inside a lat/lon box from the public USGS tiles.
import json,sys,os,math,subprocess,io,concurrent.futures as cf
import numpy as np, laspy
BASE="https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NC_Phase5_Buncombe_2017/"
out=sys.argv[1]; lat0,lon0,half=float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); maxd=int(sys.argv[5])
def merc(lat,lon):
    return lon*20037508.342789244/180, math.log(math.tan((90+lat)*math.pi/360))/(math.pi/180)*20037508.342789244/180
cx,cy=merc(lat0,lon0); k=1/math.cos(math.radians(lat0)); h=half*k
bx=(cx-h,cy-h,cx+h,cy+h)
def get(u):
    for i in range(4):
        r=subprocess.run(["curl","-s","-f","-m","60",u],capture_output=True)
        if r.returncode==0: return r.stdout
    raise RuntimeError(u)
ept=json.loads(get(BASE+"ept.json")); b=ept["bounds"]; size=b[3]-b[0]
def nb(d,x,y,z):
    s=size/2**d; return b[0]+x*s,b[1]+y*s,b[0]+(x+1)*s,b[1]+(y+1)*s
def hit(d,x,y,z):
    q=nb(d,x,y,z); return q[0]<bx[2] and q[2]>bx[0] and q[1]<bx[3] and q[3]>bx[1]
hier={}
def load(key):
    j=json.loads(get(BASE+"ept-hierarchy/%s.json"%key)); subs=[]
    for kk,v in j.items():
        if v==-1: subs.append(kk)
        else: hier[kk]=v
    for s in subs:
        d,x,y,z=map(int,s.split("-"))
        if d<=maxd and hit(d,x,y,z): load(s)
load("0-0-0-0")
keys=[kk for kk in hier if hier[kk]>0 and hit(*map(int,kk.split("-"))) and int(kk.split("-")[0])<=maxd]
print("tiles",len(keys),"points",sum(hier[kk] for kk in keys),flush=True)
def one(kk):
    las=laspy.read(io.BytesIO(get(BASE+"ept-data/%s.laz"%kk)))
    x=np.asarray(las.x);y=np.asarray(las.y);z=np.asarray(las.z)
    m=(x>=bx[0])&(x<=bx[2])&(y>=bx[1])&(y<=bx[3])
    return np.stack([(x[m]-cx)/k,(y[m]-cy)/k,z[m]],1).astype(np.float32),np.asarray(las.classification)[m].astype(np.uint8),np.asarray(las.intensity)[m].astype(np.uint16),np.asarray(las.return_number)[m].astype(np.uint8)
P=[];C=[];I=[];R=[]
with cf.ThreadPoolExecutor(12) as ex:
    for p,c,i,r in ex.map(one,keys): P.append(p);C.append(c);I.append(i);R.append(r)
P=np.concatenate(P);C=np.concatenate(C);I=np.concatenate(I);R=np.concatenate(R)
np.savez_compressed(out,p=P,c=C,i=I,r=R)
print("kept",P.shape,"z",P[:,2].min(),P[:,2].max(),"classes",np.unique(C,return_counts=True))
