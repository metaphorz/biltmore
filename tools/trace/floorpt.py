exec(open('out/trace/rugtop.py').read().split("if __name__")[0])
def fl(n,u,v,h=0.):
    p,f,c=CAM[n]; R=rot(p[:3]); e=-R.T@p[3:6]; d=R.T@np.array([(u-c[0])/f,(v-c[1])/f,1.]); t=(FL-h/U-e[1])/d[1]; P=e+d*t; x=P[0]*U-.411; w=-P[2]*U+1.60*U; return x,w,145.3-x/.1088,378.4-w/.1072
def show(t,n,u,v,h=0.): x,w,px,py=fl(n,u,v,h); print(f'{t:34s} right of stove {x:6.2f}  from wall {w:5.2f}   plan {px:6.1f} {py:6.1f}')
k=1/.40625
for t,x,y in (('B back leg near',298,826),('B front leg near',400,815),('B front leg far',372,766),('B back leg far',284,745),('A back left',435,868),('A back right',549,886),('A front right',570,833),('painted chair foot',736,747),('pot left',652,757),('pot right',690,762),('commode right front foot',411,695),('hearth right corner',697,768)): show(t,390,(x-250)*k,y*k)
k=1/.4844
for t,x,y in (('planter mid',1572,622),('commode corner foot',1477,575),('pot plant right (Christmas)',1897,660),('hearth corner',1790,662),('A front right 392',1655,790),('A front left 392',1535,715),('B front 392',1475,728)): show(t,392,(x-1342)*k,y*k)
print()
def im(n,x,w,h=0.): p,f,c=CAM[n]; return cam(p,f,np.array([(x+.411)/U,FL-h/U,(1.60*U-w)/U]),c)
for x,w,h in ((.93,0,0),(1.1,0,0),(1.1,0,.45),(.9,.3,0),(.9,.5,0),(1.4,.5,0),(.9,.5,.46),(.87,.1,0),(.87,.44,0),(.87,.44,1.0),(.82,.75,0)): print((x,w,h),np.round(im(390,x,w,h),0))
