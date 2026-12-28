# tinlabels.py : sixteen printed labels for tins and boxes of the canning pantry, four by four on one surface (nothing copied, no maker's names): plain words and small drawings of what is inside. Row 0 is the top row of the picture (v = 0)
# 0 cherries  1 molasses  2 wax beans  3 spinach | 4 biscuit (box)  5 corn flakes (box)  6 rolled oats  7 tomatoes | 8 apricots  9 string beans  10 peaches  11 blackberries | 12 baked beans  13 pears  14 asparagus  15 beets
from make import *
from PIL import ImageFont
hx=lambda h: np.array([((h>>q)&255)/255 for q in (16,8,0)])**2.2
C=512                                                                     # one label, drawn at this size
FD='/System/Library/Fonts/Supplemental/'
def font(k,s):
    for f in {'slab':['Rockwell.ttc'],'fat':['SuperClarendon.ttc','Rockwell.ttc'],'ser':['Georgia Bold.ttf'],'scr':['Brush Script.ttf','SnellRoundhand.ttc'],'did':['Didot.ttc','Georgia Bold.ttf']}[k]:
        try: return ImageFont.truetype(FD+f,s,index=2 if f in('Rockwell.ttc',) else 0)
        except Exception: pass
    return ImageFont.load_default()
class Lab:
    def __init__(s,bg): s.im=Image.new('RGB',(C,C),bg); s.d=ImageDraw.Draw(s.im)
    def text(s,t,y,h,fill,k='slab',w=440,x=C//2,out=None):                 # height h, squeezed to the width w
        f=font(k,int(h*1.5)); b=f.getbbox(t); q=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(q).text((4-b[0],4-b[1]),t,font=f,fill=255); W=min(w,int(q.width*h/q.height)); q=q.resize((max(1,W),int(h)),Image.LANCZOS)
        if out is not None:
            for dx,dy in ((-3,0),(3,0),(0,3),(0,-3),(3,3)): s.im.paste(out,(int(x-W/2)+dx,int(y-h/2)+dy),q)
        s.im.paste(fill,(int(x-W/2),int(y-h/2)),q)
    def band(s,y0,y1,c): s.d.rectangle([0,y0,C,y1],fill=c)
    def el(s,x,y,a,b,c,o=None,w=0): s.d.ellipse([x-a,y-b,x+a,y+b],fill=c,outline=o,width=w)
    def rot(s,x,y,a,b,ang,c,hl=None):                                       # leaning oval with a lighter streak
        t=np.linspace(0,TAU,40); ca,sa=math.cos(ang),math.sin(ang); f=lambda k,ox,oy: [(x+ox+k*a*math.cos(q)*ca-k*b*math.sin(q)*sa,y+oy+k*a*math.cos(q)*sa+k*b*math.sin(q)*ca) for q in t]
        s.d.polygon(f(1,0,0),fill=c)
        if hl: s.d.polygon(f(.55,-b*.18,-b*.22),fill=hl)
    def leaf(s,x,y,l,ang,c,w=.30):
        P=[];Q=[]
        for i in range(17): t=i/16; b=w*l*math.sin(math.pi*t**.8); px,py=x+l*t*math.cos(ang),y+l*t*math.sin(ang); P.append((px-b*math.sin(ang),py+b*math.cos(ang))); Q.append((px+b*math.sin(ang),py-b*math.cos(ang)))
        s.d.polygon(P+Q[::-1],fill=c)
    def pod(s,x,y,l,ang,c,hl,bend=.18,w=17):                                # bean pod: a thick bent line with a light edge
        P=[(x+l*(t-.5)*math.cos(ang)-bend*l*(1-(2*t-1)**2)*math.sin(ang),y+l*(t-.5)*math.sin(ang)+bend*l*(1-(2*t-1)**2)*math.cos(ang)) for t in np.linspace(0,1,24)]
        for i,(px,py) in enumerate(P): r=w*math.sin(math.pi*min(1,.12+i/27))**.5; s.el(px,py,r,r,c)
        for i,(px,py) in enumerate(P[3:-3]): r=w*.30; s.el(px-w*.25,py-w*.35,r,r,hl)
def lines(l,c,ys,w=4):
    for y in ys: l.d.rectangle([0,y,C,y+w],fill=c)
def paper(l,sd): # old paper: a little uneven
    a=np.asarray(l.im,dtype=np.float32)/255; r=np.random.default_rng(sd); n=nd.gaussian_filter(r.random((C,C)),26); n=(n-n.mean())/n.std(); f=nd.gaussian_filter(r.random((C,C)),1.2); f=(f-f.mean())/f.std(); return np.clip(a*(1+.022*n+.020*f)[...,None],0,1)**2.2
def cells():
    o=[]; R=(142,28,30); K=(34,28,24)
    l=Lab((232,214,172)); lines(l,R,(18,30,470,482),5); l.el(256,270,150,150,(238,196,178)); l.el(256,270,150,150,None,(168,62,56),7); l.rot(205,300,58,56,.2,(168,30,44),(214,92,92)); l.rot(300,315,60,57,-.1,(150,22,38),(206,80,84)); l.d.line([(215,250),(262,165),(296,262)],fill=(84,96,42),width=9); l.leaf(262,168,96,.15,(92,116,54)); l.text('CHERRIES',92,70,R,'fat',430); o.append(l)
    l=Lab((214,184,134)); lines(l,K,(22,474),8); l.el(256,292,128,150,(52,42,34)); l.el(256,292,112,134,(196,160,104)); l.d.polygon([(214,250),(298,250),(318,384),(194,384)],fill=(74,50,34)); l.el(256,384,62,18,(74,50,34)); l.el(256,250,42,12,(108,76,50)); l.d.arc([288,262,358,344],-90,90,fill=(74,50,34),width=13); l.text('MOLASSES',84,72,K,'did',450); o.append(l)
    l=Lab((230,212,164)); l.band(0,92,(30,28,26)); l.text('WAX BEANS',47,52,(232,206,140),'slab',430); lines(l,(150,110,40),(98,486),7)
    for i,(x,y,a) in enumerate([(170,290,-.55),(256,330,-.42),(330,270,-.62),(250,235,-.35),(196,392,-.25),(352,372,-.5)]): l.pod(x,y,190,a,(206,166,58),(240,212,122),.16 if i%2 else -.14)
    l.leaf(96,190,110,.9,(104,118,54)); l.leaf(420,170,100,2.3,(120,132,62)); o.append(l)
    l=Lab((36,52,34)); lines(l,(190,186,130),(20,478),7); l.text('SPINACH',76,58,(226,220,176),'slab',400)
    for i in range(9): a=-math.pi/2+(i-4)*.36; l.leaf(256+18*(i-4),440,300-22*abs(i-4),a,(104,132,70) if i%2 else (142,164,92),.24); l.d.line([(256+18*(i-4),440),(256+18*(i-4)+(250-20*abs(i-4))*math.cos(a),440+(250-20*abs(i-4))*math.sin(a))],fill=(196,204,142),width=5)
    o.append(l)
    l=Lab((222,196,112)); l.band(0,150,(140,34,34)); l.text('SODA',46,48,(238,220,164),'slab',210); l.text('BISCUIT',106,58,(244,228,176),'fat',380); lines(l,(238,220,164),(158,),6); l.d.rectangle([70,382,440,392],fill=(110,66,34))
    for x in (150,340): l.el(x,360,46,46,None,(110,40,30),9); [l.d.line([(x,360),(x+42*math.cos(q*TAU/8),360+42*math.sin(q*TAU/8))],fill=(110,40,30),width=5) for q in range(8)]
    l.d.polygon([(108,312),(396,312),(380,256),(120,256)],fill=(150,52,38)); l.d.polygon([(120,256),(372,256),(330,206),(176,206)],fill=(232,216,170)); l.text('FRESH',448,40,(110,40,30),'slab',180); o.append(l)
    l=Lab((232,222,184)); l.d.rectangle([20,20,492,492],outline=(150,40,34),width=7); l.d.rectangle([34,34,478,478],outline=(110,104,60),width=4); l.text('Crisp',94,76,(158,34,34),'scr',260); l.text('CORN',196,84,(60,54,34),'fat',330); l.text('FLAKES',298,84,(60,54,34),'fat',390)
    l.leaf(256,440,190,-.30,(108,122,58),.17); l.leaf(256,440,190,math.pi+.30,(122,136,66),.17); l.rot(256,414,96,27,0,(214,166,54),(240,206,110))
    for r in range(5):
        for q in range(13): x=(q-6)/6.6; y=(r-2)/2.7; (x*x+y*y<.92) and l.el(256+92*x,414+25*y,5,4,(236,196,92) if (q+r)%2 else (196,146,40))
    l.leaf(172,424,110,.10,(92,108,50),.20); l.leaf(340,424,110,math.pi-.10,(104,120,56),.20); o.append(l)
    l=Lab((228,208,162)); l.band(456,512,(136,52,40)); lines(l,(136,52,40),(24,440),6); l.el(256,170,112,126,(120,84,52)); l.el(256,170,100,114,(206,170,112))
    for i in range(7): a=-math.pi/2+(i-3)*.22; x0,y0=256,268; l.d.line([(x0,y0),(x0+150*math.cos(a),y0+150*math.sin(a))],fill=(140,94,40),width=5); [l.rot(x0+(96+q*14)*math.cos(a)+6*(-1)**q,y0+(96+q*14)*math.sin(a),11,6,a,(170,116,46)) for q in range(5)]
    l.text('ROLLED',342,50,(94,48,34),'slab',300); l.text('OATS',402,56,(94,48,34),'fat',240); o.append(l)
    l=Lab((134,20,26)); lines(l,(214,170,84),(16,30,470,484),6); l.el(256,290,150,142,(226,204,158)); l.el(256,290,150,142,None,(206,160,76),8); l.rot(256,302,102,86,0,(176,30,28),(214,78,58)); [l.leaf(256,226,54,-math.pi/2+(q-2)*1.1,(78,98,44),.2) for q in range(5)]; l.text('TOMATOES',92,66,(240,214,152),'fat',440); o.append(l)
    l=Lab((206,142,84)); lines(l,K,(18,480),7); l.el(256,296,134,150,(40,32,28)); l.el(256,296,118,134,(226,206,164)); l.rot(232,310,62,60,0,(218,130,44),(240,176,92)); l.rot(296,336,54,52,0,(206,112,38),(236,164,80)); l.leaf(250,258,90,-.6,(92,104,50)); l.text('APRICOTS',88,68,K,'slab',440); o.append(l)
    l=Lab((230,222,196)); lines(l,(82,92,52),(14,484),8)
    for i,(x,y) in enumerate([(150,330),(236,300),(326,268),(392,350),(120,220),(250,400)]): l.pod(x,y,290,-.86,(96,112,64),(160,170,110),.10 if i%2 else -.08,20)
    l.d.rectangle([60,60,452,148],fill=(230,222,196)); l.text('STRING BEANS',104,56,(50,60,34),'slab',380); o.append(l)
    l=Lab((230,218,190)); lines(l,(150,60,36),(16,484),7); l.rot(256,300,126,122,0,(212,104,58),(236,160,96)); l.d.arc([190,184,330,420],100,250,fill=(174,70,44),width=8); l.leaf(262,190,130,-.35,(92,112,58)); l.leaf(250,192,104,math.pi+.5,(112,130,70)); l.text('PEACHES',96,66,(66,76,40),'fat',410); o.append(l)
    l=Lab((230,218,192)); lines(l,(110,30,44),(16,484),7); l.text('BLACKBERRIES',92,58,(134,30,42),'slab',450)
    for cx,cy,n in ((190,300,1),(310,320,2),(252,392,3)):
        for q in range(26): a=q*2.399; rr=13*math.sqrt(q); l.el(cx+rr*math.cos(a),cy+rr*1.1*math.sin(a),15,15,(58,26,52)); l.el(cx+rr*math.cos(a)-4,cy+rr*1.1*math.sin(a)-5,5,5,(148,104,140))
    l.leaf(200,232,110,-.9,(92,112,58)); l.leaf(330,250,120,-.35,(112,130,66)); l.leaf(180,250,100,2.7,(100,118,60)); o.append(l)
    l=Lab((228,218,192)); l.band(0,110,(30,26,26)); l.text('BAKED',36,34,(228,210,166),'slab',170); l.text('BEANS',80,40,(228,210,166),'fat',230); l.band(410,512,(30,26,26)); l.el(256,284,176,76,(150,34,34)); l.el(256,272,150,54,(206,176,130))
    for q in range(40): a=q*2.399; rr=.94*math.sqrt(q/40); l.rot(256+136*rr*math.cos(a),270+42*rr*math.sin(a),15,10,a,(134,70,38),(184,116,72))
    o.append(l)
    l=Lab((226,210,160)); lines(l,(108,104,60),(18,480),7); [ (l.el(x,y+42,s*62,s*62,c),l.rot(x,y-22,s*36,s*62,.1,c),l.el(x-20*s,y+24,s*20,s*30,h2),l.d.line([(x,y-76*s),(x+10,y-112*s)],fill=(84,60,34),width=8)) for x,y,s,c,h2 in ((190,300,1.05,(150,152,84),(196,194,128)),(318,316,1.0,(164,158,86),(206,198,132)))]; l.leaf(206,196,100,.2,(92,108,56)); l.text('PEARS',92,72,(66,62,36),'fat',330); o.append(l)
    l=Lab((132,82,58)); lines(l,(226,204,150),(16,484),7)
    for i in range(7): x=118+46*i; l.d.polygon([(x-14,430),(x+14,430),(x+12,220),(x-12,220)],fill=(222,214,176)); l.rot(x,212,30,13,-math.pi/2,(150,160,104),(190,196,140)); [l.leaf(x+(-1)**q*3,392-46*q,30,-math.pi/2+(-1)**q*.5,(168,176,120),.25) for q in range(4)]
    l.d.rectangle([92,330,420,356],fill=(156,40,38)); l.text('ASPARAGUS',98,56,(238,220,170),'slab',430); o.append(l)
    l=Lab((226,200,134)); l.band(392,512,(150,40,42)); l.text('BEETS',452,70,(240,220,170),'fat',300); l.rot(256,262,92,86,0,(116,22,48),(168,66,92)); l.d.polygon([(226,334),(286,334),(258,384)],fill=(116,22,48)); [(l.d.line([(256,180),(256+130*math.sin(q),180-130*math.cos(q))],fill=(150,40,60),width=8),l.leaf(256+60*math.sin(q),180-60*math.cos(q),118,-math.pi/2+q,(86,110,54),.28)) for q in (-.75,-.25,.25,.75)]; o.append(l)
    return o
def t_tins():
    a=np.zeros((4*C,4*C,3),dtype=np.float32)
    for i,l in enumerate(cells()): a[(i//4)*C:(i//4+1)*C,(i%4)*C:(i%4+1)*C]=paper(l,700+i)
    k=4*C//N; c=a.reshape(N,k,N,k,3).mean((1,3)); m=c.reshape(-1,3).mean(0); s=lambda v:'%02x'%int(round(255*float(v)**(1/2.2))); print('tins avg 0x'+''.join(s(v) for v in m)); save('tins',c,noise(955,1.2),.25,.55,mean=None,q=92)
