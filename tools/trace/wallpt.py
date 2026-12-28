exec(open('out/trace/floorpt.py').read().split("k=1/.40625")[0])
def wl(n,u,v,w=0.):
    p,f,c=CAM[n]; R=rot(p[:3]); e=-R.T@p[3:6]; d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); t=((1.60*U-w)/U-e[2])/d[2]; P=e+d*t; return P[0]*U-.411,(FL-P[1])*U
def sw(t,n,u,v,w=0.): x,y=wl(n,u,v,w); print(f'{t:26s} right {x:6.2f}  height {y:5.2f}  plan px {145.3-x/.1088:6.1f}')
k=1/.40625
for t,x,y in (('oval left',441,438),('oval right',481,437),('oval top',461,411),('oval bottom',461,465),('square left',444,495),('square right',483,494),('square top',463,470),('square bottom',465,521),('cord hook',455,232),('shelf/stove right end',745,560),('wall corner',387,350),('skirting top',430,640)): sw(t,390,(x-250)*k,y*k)
k=1/.4844
for t,x,y in (('oval',1537,298),('square',1539,360),('kauf6 left',1908,277),('kauf6 top',1935,245),('kauf6 bottom',1935,312),('kauf7 left',1905,362),('kauf7 top',1934,325),('kauf7 bottom',1934,400),('cornice bottom',1700,58)): sw(t,392,(x-1342)*k,y*k)
# corners of the rug with the corrected floor
FLo=4.45+1.16/U
def old(x,d,n=390): p,f,c=CAM[n]; return cam(p,f,np.array([x/U,FLo,-d/U]),c)
for t,X,Y in (('far left',465,133),('far right',1098,140),('near right',1108,648),('near left',465,480),('near mid',800,668)): u,v=old(-2.2+X/288.75,.2+Y/288.6); show('rug '+t,390,u,v)
print('---- frames in 392')
for t,x0,x1,y0,y1 in (('oval',357.5,444,564,671),('square k5',366,446,687.5,801.5),('k6',1169,1280,505,648),('k7',1165,1280,673,823)):
    ym,xm=(y0+y1)/2,(x0+x1)/2; a=wl(392,x0,ym); b=wl(392,x1,ym); c=wl(392,xm,y0); d=wl(392,xm,y1); print(t,'x %.3f..%.3f w %.3f   y %.3f..%.3f h %.3f'%(a[0],b[0],b[0]-a[0],d[1],c[1],c[1]-d[1]))
