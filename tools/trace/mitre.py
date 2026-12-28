exec(open('out/trace/floorpt.py').read().split("k=1/.40625")[0])
def wl(n,u,v,w=0.):
    p,f,c=CAM[n]; R=rot(p[:3]); e=-R.T@p[3:6]; d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); t=((1.60*U-w)/U-e[2])/d[2]; P=e+d*t; return P[0]*U-.411,(FL-P[1])*U
p,f,c=CAM[390]; R=rot(p[:3]); e=-R.T@p[3:6]
def ray(u,v): return R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.])
x0,y0=wl(390,332.9,623.8); print('corner at the paper edge: right %.3f height %.3f'%(x0,y0))
# points on the mitre: right = x0 + t, distance from the stove wall = t
def mi(u,v):
    d=ray(u,v)  # world x (U units), y down, z towards the wall ; wall plane z = 1.60
    # x*U-.411 = x0 + (1.60-z)*U
    a=e[0]*U-.411-x0-(1.60-e[2])*U; b=d[0]*U+d[2]*U; s=-a/b; P=e+s*d; t=(1.60-P[2])*U; return t,(FL-P[1])*U
for n,u,v in (('paper top',478,1290),('line1',470,1228),('line2',468,1178),('line3 bed top',468,1085),('block foot',462,1060),('block top',442,915),('cap top',432,828),('soffit begin',446,815),('soffit end',437,690),('bead',437,672),('step',440,560),('step2',430,545),('cove begin',430,380),('dark',425,292),('dark ceiling',420,160)):
    t,h=mi(250+u/5.765,400+v/5.765); print(f'{n:14s} out {t:6.3f}  height {h:6.3f}')
print('-- block pitch on the stove wall')
k=1.5547
L=[(530,630),(662,582),(855,512),(1077,430),(1330,337),(1540,262),(1777,180),(1948,122)]; idx=[0,3,7,11,15,18,21,23]
xs=[wl(390,x/k,150+y/k,.15)[0] for x,y in L]; print([round(x,3) for x in xs]); print('pitch', np.polyfit(idx,xs,1))
