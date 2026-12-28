import sys; sys.argv=['x']
S='out/trace/'
exec(open(S+'stove_paint2.py').read().split("\nif __name__")[0])
C1=np.load(S+'stove_C1.npy'); C2=np.load(S+'stove_C2.npy'); C=np.zeros_like(C1)
exec([l for l in open(S+'stove_fin.py').read().split('\n') if l.startswith('BOX=')][0])
TH={(2,2):(.17,.32),(3,2):(.17,.32),(4,2):(.17,.30)}
for i,Q in enumerate(BOX):
    for j,(x0,x1,a,b) in enumerate(Q):
        D=C1[a:b,x0:x1].copy(); h,w=D.shape[:2]
        if j==3 and i<5: p=np.stack([gaussian_filter(percentile_filter(D[...,c],38,size=23),4) for c in range(3)],-1); g=np.clip((np.arange(h)-h*.35)/(h*.25),0,1)[:,None,None]; p=np.clip(p*g,0,.42); D=(D-p)/(1-p)
        if (i,j)==(4,2): D[:872-a,:1288-x0]=0
        if (i,j)==(2,2): D[:,:8]=0
        D=clean(D,*TH.get((i,j),(.11,.22) if i<5 else (.09,.18))); k=D.max(-1)>.12; lb,n=label(k,np.ones((3,3))); cnt=np.bincount(lb.ravel()); kp=(cnt>5); kp[0]=False; D=D*np.clip(gaussian_filter(kp[lb].astype(float),.7)*1.7,0,1)[...,None] # single specks go
        fe=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]); fe=np.clip((fe+1)/6,0,1); C[a:b,x0:x1]=np.maximum(C[a:b,x0:x1],D*fe[...,None])
def scaled(D,w,h): return np.stack([np.asarray(Image.fromarray(D[...,c].astype(np.float32)).resize((max(1,w),max(1,h)),Image.LANCZOS)) for c in range(3)],-1).clip(0,.99)
def at(D,cx,cy,dst=None): # middle of the piece
    A=C if dst is None else dst; h,w=D.shape[:2]; i,j=int(round(cx-w/2)),int(round(cy-h/2)); i0,j0=max(0,i),max(0,j); i1,j1=min(A.shape[1],i+w),min(A.shape[0],j+h)
    if i1>i0 and j1>j0: A[j0:j1,i0:i1]=np.maximum(A[j0:j1,i0:i1],D[j0-j:j1-j,i0-i:i1-i])
SPR={k:C[a:b,x0:x1].copy() for k,(x0,a,x1,b) in dict(rose=(1800,496,1886,592),tulip=(1804,778,1912,874),dahl=(1540,784,1590,836),yell=(1528,176,1568,216),dais=(1236,364,1306,438),blue=(1566,950,1606,984),leaf=(1410,556,1476,626),leaf2=(1724,576,1782,636),pink=(1572,204,1604,250),rosec=(1562,390,1612,442),bells=(1430,460,1480,540)).items()}
foot=C[1270:1318,1548:1626].copy(); foot*=np.clip((np.arange(48)[:,None]-14*np.abs(np.linspace(-1,1,78))[None]**2*2)/9,0,1)[...,None]*np.clip((1.02-np.abs(np.linspace(-1,1,78)))/.25,0,1)[None,:,None] # stems and leaves for the bouquets whose lower part a garland hides in the photographs
for cx in (166,444,766): at(foot if cx!=444 else foot[:,::-1],cx,1290)
for k_,v_ in SPR.items(): # round pieces, not squares
    h_,w_=v_.shape[:2]; q_=np.hypot(np.linspace(-1,1,w_)[None],np.linspace(-1,1,h_)[:,None]); v_*=np.clip((1.08-q_)/.16,0,1)[...,None]
def sprig(kind,n): # a bloom of n pixels between two leaves
    W=np.zeros((n+8,n*4,3)); b=SPR[kind]; r=b.shape[1]/b.shape[0]; l1,l2=SPR['leaf'],SPR['leaf2']; c=n*2; m=(n+8)/2; at(scaled(l2,int(n*.95),int(n*.72)),c-n*.95,m+1,W); at(scaled(l1,int(n*.95),int(n*.72)),c+n*.95,m,W); at(scaled(b,int(n*r),n),c,m,W); return W
def bud(kind,n): b=SPR[kind]; r=b.shape[1]/b.shape[0]; W=np.zeros((n+4,n*3,3)); at(scaled(SPR['leaf'],int(n*.8),int(n*.7)),n*2.1,(n+4)/2,W); at(scaled(b,int(n*r),n),n*1.3,(n+4)/2,W); return W
LINES=[-.041,.034,.5745,.653,1.945,2.019,3.315,3.388]; rng=np.random.default_rng(11); K1=['rose','tulip','dahl','rosec','yell','pink','dais']; K2=['blue','pink','yell','bells','dahl','rosec']; px=lambda x:(x+1.0)*U; py=lambda v:(v-y0)*U
SEG=[(i-1+(.03 if i else 0),i-1+(.95 if i<4 else 1.0)) for i in range(5)]+[(4.0,4+ARC),(4+ARC,L-1.0)]
for k in range(4):
    y=(LINES[2*k]+LINES[2*k+1])/2
    for i,(x0,x1) in enumerate(SEG):
        c=(x0+x1)/2; s1=sprig(K1[(i*3+k*2)%7],15); at(s1 if rng.random()<.5 else s1[:,::-1],px(c+rng.uniform(-.03,.03)),py(y))
        for e,sg in ((x0+.075,1),(x1-.075,-1)): b=bud(K2[rng.integers(6)],10); at(b[:,::sg],px(e),py(y)+rng.uniform(-.6,.6))
for i in range(4): # upright strips
    x=i-.01; y=.10; n=0
    while y<3.86:
        if min(abs(y-(LINES[2*k]+LINES[2*k+1])/2) for k in range(4))>.075: s1=(sprig(K1[rng.integers(7)],13) if n%2==0 else bud(K2[rng.integers(6)],11)); s1=np.rot90(s1,1 if rng.random()<.5 else 3); at(s1,px(x),py(y)); n+=1
        y+=.205+rng.uniform(-.02,.02)
    for k in range(1,4): at(scaled(SPR[K2[rng.integers(6)]],11,11),px(x),py((LINES[2*k]+LINES[2*k+1])/2))
SW={n:clean(C2[36:118,x0:x1].copy(),.16,.30) for n,(x0,x1) in dict(A=(1206,1342),B=(1342,1476),D=(1802,1938),E=(1508,1650)).items()}
def swag(n,cx,cy,w,h,flip): D=scaled(SW[n],int(w),int(h)); at(D[:,::-1] if flip else D,cx,cy)
for k_,v_ in SW.items():
    h_,w_=v_.shape[:2]; x_=np.linspace(-1,1,w_); y_=np.arange(h_)/h_; top=.58*(1-x_**2)-.02 # nothing hangs above the swag
    v_*=np.clip((y_[:,None]-top[None]+ (.10 if k_!='E' else .04))/.06,0,1)[...,None]*np.clip((1.0-np.abs(x_))/.05,0,1)[None,:,None]
O=['A','B','D','A','B','D','B','A','D','B']
for i in range(10): swag(O[i],px(-1+.25+.5*i),39+39,148,82,i%3==1); swag(O[(i+4)%10],px(-1+.25+.5*i),py(4.222),140,52,i%2==0)
for i in range(2): c=4+ARC+(L-5-ARC)*(.25+.5*i); swag('DA'[i],px(c),78,138,82,i==1); swag('BD'[i],px(c),py(4.222),132,52,i==0)
swag('E',px(4+ARC/2),78,146,82,False); swag('E',px(4+ARC/2),py(4.222),138,52,True)
for i in range(14): at(bud(K2[(i*5+2)%6],11)[:,::1 if i%2 else -1],px(-1+.24+.4825*i),py(4.055))
yy=(np.arange(ny)+.5)/U+y0; xx=(np.arange(nx)+.5)/U-1.0; ink=1-np.array([.050,.018,.022])
def wob(n,a,sg): return a*gaussian_filter(rng.standard_normal(n+200),sg)[100:100+n]*np.sqrt(2*np.sqrt(np.pi)*sg)
def hline(y,x0,x1,wd=.0072):
    i0,i1=ix(x0),min(ix(x1),nx); n=i1-i0; c=y+wob(n,.0008,18); w=wd*(1+.15*wob(n,1,9)); al=np.clip(.93+.05*wob(n,1,7),.7,1); j0,j1=iy(y-.03),iy(y+.03); d=np.abs(yy[j0:j1,None]-c[None]); m=np.clip((w[None]/2-d)*U+.5,0,1)*al[None]; C[j0:j1,i0:i1]=np.maximum(C[j0:j1,i0:i1],m[...,None]*ink)
def vline(x,a,b,wd=.0072):
    i0,i1=iy(a),min(iy(b),ny); n=i1-i0; c=x+wob(n,.0008,18); w=wd*(1+.15*wob(n,1,9)); al=np.clip(.93+.05*wob(n,1,7),.7,1); j0,j1=ix(x-.03),ix(x+.03); d=np.abs(xx[None,j0:j1]-c[:,None]); m=np.clip((w[:,None]/2-d)*U+.5,0,1)*al[:,None]; C[i0:i1,j0:j1]=np.maximum(C[i0:i1,j0:j1],m[...,None]*ink)
for y in LINES:
    for a,b in SEG: hline(y,a,b)
for y in (-.405,-.092,3.945,3.995,4.112,4.318,4.408): hline(y,-1,L-1.0)
for i in range(4): vline(i-.05,-.092,3.945); vline(i+.03,-.092,3.945)
np.save(S+'stove_final.npy',C.astype(np.float32)); im=Image.fromarray((np.clip(enc(1-C),0,1)*255).astype(np.uint8)); im.save(S+'stove_final.png'); im.save(S+'z.jpg',quality=92)
im.crop((900,20,1949,660)).resize((1980,1208),Image.LANCZOS).save(S+'z2.jpg',quality=92)
