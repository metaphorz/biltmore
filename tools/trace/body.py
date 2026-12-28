exec(open('out/trace/floorpt.py').read().split("k=1/.40625")[0])
p,f,c=CAM[390]; R=rot(p[:3]); e=-R.T@p[3:6]
def fl2(u,v,h=0.,sh=1.11):
    d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); F=4.45+(sh-h)/U; t=(F-e[1])/d[1]; P=e+t*d; return P[0]*U-.411,(1.60-P[2])*U
k=1.591
for sh in (1.11,1.16):
    print('shelf at',sh)
    for n,x,y in (('front/round corner base',1078,540),('round corner end base',1190,535),('body at wall base',1285,470),('opening right base',945,505),('hearth right front corner',1052,618),('hearth right edge at body',1200,532),('hearth front edge left',640,540)):
        a=fl2(400+x/k,1500+y/k,0,sh); print(f'  {n:28s} right {a[0]:6.3f}  from wall {a[1]:6.3f}')
# shelf: front top edge and foot of the tiles, both at shelf height (v=4.45)
def at_h(u,v,Y): d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); t=(Y-e[1])/d[1]; P=e+t*d; return P[0]*U-.411,(1.60-P[2])*U
for n,x,y in (('tile foot',1060,240),('shelf front edge',1060,262),('tile foot',1800,268),('shelf front edge',1800,290),('tile foot',330,215),('shelf front edge',330,243)): a=at_h(570+x/6,1320+y/6,4.45); print(f'{n:20s} right {a[0]:6.3f}  from wall {a[1]:6.3f}')
print('--- firedogs')
k=4.708
for n,x,y in (('left dog left foot',125,1395),('left dog right foot',320,1375),('right dog left foot',640,1430),('right dog front foot',750,1485),('right dog right foot',840,1475)): a=fl2(740+x/k,1610+(y-610)/k,0,1.11); print(f'  {n:24s} right {a[0]:6.3f}  from wall {a[1]:6.3f}')
def wall_z(u,v,w): d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); t=((1.60*U-w)/U-e[2])/d[2]; P=e+t*d; return P[0]*U-.411,(4.45+1.11/U-P[1])*U
for n,x,y,w in (('right dog top',860,1045,.40),('right dog scroll right',905,1140,.40),('left dog top',200,950,.40),('log left end',245,1060,.33),('log right end',1005,1200,.33),('log top',800,1030,.33),('log bottom',900,1290,.33)): a=wall_z(740+x/k,1610+(y-610)/k,w); print(f'  {n:24s} right {a[0]:6.3f}  height {a[1]:6.3f}')
for n,u,v in (('opening left',692,1700),('opening right',988,1700),('opening top l',700,1500),('opening top r',985,1512)): a=wall_z(u,v,.50); print(f'  {n:24s} right {a[0]:6.3f}  height {a[1]:6.3f}')
