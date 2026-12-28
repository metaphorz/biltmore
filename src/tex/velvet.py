# velvet.py : the cut velvet of the Louis XV Room (walls, curtains, bed), drawn shape by shape after the close-ups int 284 and 283. Used by make.py for the layer 'louis'.
# Measured in units of 1/540 of the pattern's width. Two axes, A at 0 and B at 270; everything is alike left and right of its axis. The pattern repeats every 540 across and every 1242 down: the tile holds two by one,
# its height is squeezed to a square, which the material undoes (vs in mats.js).
# Dark cut pile (mask m), bright red loops along every edge and as veins (mask r), cream satin ground.
import numpy as np, math
from make import N, Q, TAU, U, W, Draw, noise, blur, relief, hexc, mix, save, bez, rs
PX, PY, K = 1080., 1242., N*Q/1080.
# ---- from pixels of the enlarged photographs to pattern units: a, b, c = parts of 284, d = 283 (taken at a slant)
P_ = lambda y: 548-.14*(y-275)
vy = lambda y: 278+540/.14*math.log(P_(278)/P_(y))
def ta(X, Y): x, y = 430+X/3.971, Y/3.971; return (x-704)*540/P_(y), vy(y)
def tb(X, Y, ax='B'): x, y = 230+X/3.822, 330+Y/3.822; return (x-(430+(y-275)*.07 if ax == 'B' else 704))*540/P_(y), vy(y)
def tc(X, Y): x, y = 330+X/4, Y/4; u = (x-(430+(y-275)*.07))*540/P_(y); return u, vy(y)-u*.13
def td(X, Y, ax='A'):
    x, y = X/3, Y/3; xa = 501+(y-15)*.0255; xb = 388.3+(y-71.7)*.055; y2 = 72+(x-388)*(.074 if x > 388 else .12); y1 = 357+(x-290)*.0137
    return (x-(xa if ax == 'A' else xb))*270/(xa-xb), 807+713*(y-y2)/(y1-y2)
TF = {'a': ta, 'b': tb, 'bA': lambda X, Y: tb(X, Y, 'A'), 'c': tc, 'd': td, 'dB': lambda X, Y: td(X, Y, 'B'), 'n': lambda X, Y: (X, Y)}
def rd(k, s): # "x,y x,y* ..." : * marks a corner
    o = []
    for w in s.split(): c = w.endswith('*'); x, y = w.rstrip('*').split(','); o.append((*TF[k](float(x), float(y)), c))
    return o
def cat(P, n=7): # smooth line through P
    if len(P) < 3: return [p[:2] for p in P]
    q = [P[0]]+list(P)+[P[-1]]; o = []
    for i in range(1, len(q)-2):
        a, b, c, d = (np.array(k[:2]) for k in q[i-1:i+3])
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(q[-2][:2])]
def loop(P): # closed outline, smooth between corners
    C = [i for i, p in enumerate(P) if p[2]]
    if not C: L = P[-2:]+P+P[:3]; L = cat(L); return L[14:-14]
    P = P[C[0]:]+P[:C[0]]+[P[C[0]]]; o = []; s = 0
    for i in range(1, len(P)):
        if P[i][2] or i == len(P)-1: o += cat(P[s:i+1])[:-1]; s = i
    return o
def petal(x, y, a, l, w, k=3, dep=.07, b=.14, fl=.20): # petal with k scallops: base at x, y, direction a (degrees, 0 right, 90 down)
    a = math.radians(a); P = [(0, -b*w/2, 1), (l*.22, -w*.30, 0), (l*.52, -w*.475, 0)]; L = []
    for i in range(k+1): t = -1+2*i/k; L.append((l*(1-fl*t*t-dep*(0 < i < k)-(.02 if 0 < i < k else .06)), w*.485*t, 1 if 0 < i < k else 0))
    for i in range(k): t = -1+(2*i+1)/k; P.append(L[i]) if i else P.append((l*.80, -w*.50, 0)); P.append((l*(1-fl*t*t), w*.49*t, 0))
    P += [(l*.80, w*.50, 0), (l*.52, w*.475, 0), (l*.22, w*.30, 0), (0, b*w/2, 1)]; c, s = math.cos(a), math.sin(a); return loop([(x+u*c-v*s, y+u*s+v*c, q) for u, v, q in P])
class Vel:
    def __init__(s): s.m, s.r = Draw(), Draw()
    def at(s, ax, P, mir=True):
        for x0 in ((0, 540) if ax == 'A' else (270, 810)):
            for mi in ((1, -1) if mir else (1,)): yield [((x0+mi*u)/PX, v/PY) for u, v in P]
    def edge(s, D, p, w, v):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                P = [((a+ox)*N*Q, (b+oy)*N*Q) for a, b in p]; xs = [a for a, _ in P]; ys = [b for _, b in P]
                if max(xs) < -20 or min(xs) > N*Q+20 or max(ys) < -20 or min(ys) > N*Q+20: continue
                D.d.line(P+P[:2], fill=v, width=max(1, round(2*w*K)), joint='curve')
    def vel(s, ax, P, gap=0, rim=2.3, mir=True):
        for p in s.at(ax, P, mir):
            if gap: s.edge(s.m, p, gap+.4, 0); s.edge(s.r, p, gap+.4, 0)
            s.m.poly(p); s.r.poly(p, 0); s.edge(s.r, p, rim, 255)
    def cut(s, ax, P, rim=1.3, mir=True): # cream
        for p in s.at(ax, P, mir):
            if rim: s.edge(s.r, p, rim, 255)
        for p in s.at(ax, P, mir): s.m.poly(p, 0)
    def band(s, P, w, tp=None): # outline of a stroke
        n = len(P); L = []; R = []
        for i, (a, b) in enumerate(P):
            c, e = P[min(n-1, i+1)], P[max(0, i-1)]; dx, dy = c[0]-e[0], c[1]-e[1]; l = math.hypot(dx, dy) or 1; k = w*(tp(i/(n-1)) if tp else 1)/2; L.append((a-dy/l*k, b+dx/l*k)); R.append((a+dy/l*k, b-dx/l*k))
        return L+R[::-1]
    def stem(s, ax, P, w, tp=None, gap=0, rim=1.1, mir=True): s.vel(ax, s.band(P, w*1.12, tp), gap, min(rim, w*.17), mir)
    def wire(s, ax, P, w, tp=None, rim=.9, mir=True): s.cut(ax, s.band(P, w, tp), rim, mir)
    def red(s, ax, P, w, tp=None, mir=True):
        for p in s.at(ax, s.band(P, w, tp), mir): s.r.poly(p)
def bloom(V, ax, x, y, L, gap=1.6, mir=True, fl=.20): # petals (angle, length, width, scallops, veins): one cream line round all of them, red edges between them
    for a, l, w, k, n in L:
        for p in V.at(ax, petal(x, y, a, l, w, k, .055, .14, fl), mir): V.edge(V.m, p, gap+.4, 0); V.edge(V.r, p, gap+.4, 0)
    for a, l, w, k, n in L: V.vel(ax, petal(x, y, a, l, w, k, .055, .14, fl), 0, 2.4, mir); veins(V, ax, x, y, a, l, w, n, 2.3, .40, .80, mir)
disc = lambda x, y, r, ry=None, a=0, n=26: [(x+r*math.cos(t)*math.cos(a)-(ry or r)*math.sin(t)*math.sin(a), y+r*math.cos(t)*math.sin(a)+(ry or r)*math.sin(t)*math.cos(a)) for t in np.linspace(0, TAU, n+1)[:-1]]
fade = lambda t: .25+.75*math.sin(math.pi*min(1, t*1.05+.05))**.7
thin = lambda t: 1-.75*t
def veins(V, ax, x, y, a, l, w, n=4, lw=2.0, r0=.30, r1=.72, mir=True): # red strokes fanning out in a petal
    for i in range(n):
        t = (i-(n-1)/2)/max(1, (n-1)/2) if n > 1 else 0; b = math.radians(a)+t*.62*w/l; e = r1-.10*abs(t); V.red(ax, [(x+l*q*math.cos(b+t*.16*(q-.3)), y+l*q*math.sin(b+t*.16*(q-.3))) for q in np.linspace(r0, e, 9)], lw, lambda q: 1-.8*q, mir)
def heart(x, y, a, r): # cream forget-me-not: two round lobes away from the stalk
    a = math.radians(a); P = [(-1.0, 0, 1), (-.35, -.62, 0), (.45, -.80, 0), (.95, -.45, 0), (.55, 0, 1), (.95, .45, 0), (.45, .80, 0), (-.35, .62, 0)]; c, s = math.cos(a), math.sin(a); return loop([(x+r*(u*c-v*s), y+r*(u*s+v*c), q) for u, v, q in P])
def floret(x, y, r, a0=0): return [(x+r*(.78+.24*math.cos(8*(t-a0)))*math.cos(t), y+r*(.78+.24*math.cos(8*(t-a0)))*math.sin(t)) for t in np.linspace(0, TAU, 65)[:-1]]
def inside(P, x, y): # point in outline
    c = False; j = len(P)-1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: c = not c
        j = i
    return c
def lace(V, ax, outer, inner, p0, d1=(-16.4, 13.8), d2=(0, 28), gap=1.6): # ribbon: dark band, inside it rows of small cream flowers
    V.vel(ax, outer, gap); E = V.band(inner+inner[:1], 1.3); V.red(ax, inner+inner[:1], 1.6)
    for i in range(-9, 10):
        for j in range(-12, 13):
            x, y = p0[0]+i*d1[0]+j*d2[0], p0[1]+i*d1[1]+j*d2[1]
            if inside(inner, x, y) and min(math.hypot(x-a, y-b) for a, b in inner) > 4.4: V.cut(ax, floret(x, y, 7.4), .7); V.vel(ax, disc(x, y, 2.4), 0, .6)
def cres(P0, P1, P2, w): # drooping leaf, thickest in the middle
    P = bez(P0, tuple(P0[i]+(P1[i]-P0[i])*.75 for i in (0, 1)), tuple(P2[i]+(P1[i]-P2[i])*.75 for i in (0, 1)), P2, 16); return P, w
def leaf(V, ax, P0, P1, P2, w, gap=0): P, w = cres(P0, P1, P2, w); V.vel(ax, V.band(P, w, lambda t: math.sin(math.pi*(t*.86+.05))**.8+.03), gap, 1.5)
def curl(x, y, r, a0, turn, n=30, k=.35): return [(x+r*(1-(1-k)*t)*math.cos(a0+turn*TAU*t), y+r*(1-(1-k)*t)*math.sin(a0+turn*TAU*t)) for t in np.linspace(0, 1, n)]
def rose(V, ax, x, y, R, kind=0, flip=1): # broad open rose of seven petals; kind 1 = large pale eye
    f = lambda a: a if flip > 0 else 180-a
    bloom(V, ax, x, y, [(f(a), R*l, R*w, k, n) for a, l, w, k, n in ((-146, .97, .72, 3, 4), (-47, 1.0, .74, 3, 4), (-172, 1.0, .62, 3, 4), (-8, 1.05, .70, 3, 4), (-97, 1.02, .84, 4, 6), (152, .98, .70, 3, 4), (26, 1.0, .72, 3, 4), (120, .86, .60, 2, 3), (62, .92, .62, 2, 3), (90, 1.04, .62, 3, 4))], 1.6, True, .30)
    V.vel(ax, disc(x, y, R*.40, R*.44), 0, 1.7); q = R*(.36 if kind else .26)
    V.cut(ax, loop([(x+q*(1 if i % 2 else .68)*math.cos(TAU*i/11+.3)*.86, y+q*(1 if i % 2 else .68)*math.sin(TAU*i/11+.3), i % 2 == 0) for i in range(11)]), 1)
    for u, v, r in (((-.32, -.22, .20), (.25, -.05, .16), (-.05, .32, .20), (.2, .5, .13)) if kind else ((-.15, -.2, .30), (.3, .45, .24))): V.vel(ax, disc(x+q*u*flip, y+q*v, q*r), 0, .8)
def small(V, ax, x, y, r, n=7, a0=0, eye=.32): # little flower
    P = [petal(x, y, a0+360*i/n, r, r*TAU/n*1.0, 1, 0, .3) for i in range(n)]
    for q in P:
        for p in V.at(ax, q): V.edge(V.m, p, 1.4, 0); V.edge(V.r, p, 1.4, 0)
    for q in P: V.vel(ax, q, 0, 1.3)
    V.cut(ax, disc(x, y, r*eye), .8); V.vel(ax, disc(x, y, r*eye*.45), 0, .5)
def bud(V, ax, x, y, r, a, n=3, eye=1): # round bud with a crown of fingers
    b = math.radians(a)
    for i in range(n): c = b+(i-(n-1)/2)*.62; V.vel(ax, V.band([(x+r*q*math.cos(c), y+r*q*math.sin(c)) for q in (.7, 1.2, 1.7, 2.25)], r*.58, lambda t: .55+.6*math.sin(math.pi*min(1, t*.8+.2))), .8, 1.1)
    V.vel(ax, disc(x, y, r), .8, 1.4)
    if eye: V.cut(ax, disc(x-r*.30, y+r*.1, r*.20, r*.42, .3), .5)
def orchid(V, ax, x, y, s): # three petals like loops with cream drops
    V.vel(ax, petal(x, y+2*s, -92, 40*s, 38*s, 6, .05), 1, 1.8); V.cut(ax, disc(x-.5*s, y-15*s, 3.0*s, 8*s), .8)
    for a in (158, 38): b = math.radians(a); V.vel(ax, disc(x+17*s*math.cos(b), y+17*s*math.sin(b), 18.5*s, 13.5*s, b), 1, 1.8); V.cut(ax, disc(x+17*s*math.cos(b), y+17*s*math.sin(b), 9*s, 4.6*s, b), .8)
def draw():
    V = Vel(); R = lambda k, s: loop(rd(k, s)); L = lambda k, s, n=7: cat(rd(k, s), n)
    # ---------------- ribbons, behind everything
    # from the fan of row I down to its rose
    lace(V, 'A', R('a', '1092,1230* 1062,1330 1012,1440 945,1555 860,1670* 700,1560 690,1430* 745,1340 775,1255 830,1232 875,1185 912,1125 960,1098 1010,1108 1035,1080 1020,1000* 1092,1000*'), R('a', '1018,1128 1040,1210 1034,1310 995,1415 930,1530 865,1628* 775,1590 760,1445* 800,1340 822,1255 880,1200 925,1130 972,1110'), ta(988, 1147))
    # from that rose down to the shoulder of the flower of row II
    lace(V, 'B', R('b', '1135,470* 1135,640 1150,790 1185,880 1240,920 1160,950 1200,1010* 1420,940* 1400,820 1365,740 1345,600 1345,470*'), R('b', '1170,500* 1172,640 1185,770 1225,870 1262,905 1230,960* 1330,960 1395,900* 1370,800 1335,730 1318,600 1318,500*'), tb(1213, 718), (17.6, 14.4), (0, 29.5))
    # from the leaves of row II down to its rose, and on to the flower of row I
    lace(V, 'B', R('dB', '1180,190* 1165,290 1135,370 1085,445* 985,400* 1035,335 1065,285 1090,225 1130,190*'), R('dB', '1158,200* 1150,285 1118,365 1082,420* 1010,385 1060,325 1085,270 1108,230 1140,200*'), td(1123, 245, 'B'), (-15.5, 13.6), (0, 27.6))
    lace(V, 'B', R('dB', '950,480* 948,560 958,620 985,680 975,720* 1040,700* 1075,640 1050,560 1048,480*'), R('dB', '964,490* 962,560 972,625 1000,680 1015,695* 1050,640 1032,570 1030,490*'), td(1000, 560, 'B'), (15.5, 13.6), (0, 27.6))
    # short bands that come out behind the flowers' shoulders
    lace(V, 'A', [td(X, Y) for X, Y in ((1640, 770), (1625, 715), (1690, 672), (1760, 640), (1795, 690), (1720, 730))], [td(X, Y) for X, Y in ((1648, 752), (1640, 722), (1695, 686), (1756, 655), (1778, 688), (1712, 722))], td(1665, 728), (17, -10), (4, 17))
    lace(V, 'B', [tb(X, Y) for X, Y in ((465, 1085), (440, 985), (330, 915), (250, 868), (192, 970), (300, 965), (380, 1035))], [tb(X, Y) for X, Y in ((445, 1050), (425, 990), (320, 930), (258, 890), (215, 955), (300, 945), (385, 1015))], tb(280, 922), (17, 9), (4, 17))
    # ---------------- axis A, row I: fan of leaves
    V.vel('A', R('a', '690,690* 712,620 735,450 712,408 672,410* 665,340 620,318 582,325* 580,240 550,190 500,195* 508,100 480,-20 420,-125* 372,-20 362,100 350,172* 300,185 288,250 290,325* 256,330 252,400 272,487* 246,510 243,600 290,660 350,685 420,692 560,695'), 1.5)
    for s, w in (('700,690 640,668 575,600 500,530 468,450 460,405', 3.4), ('560,590 545,545 546,500', 2.7), ('665,672 640,640 630,580', 2.7), ('500,530 470,522 440,520', 2.7), ('610,640 560,608 500,612', 2.7)): V.wire('A', L('a', s), w)
    for x, y, a, r in ((456, 378, -96, 10.5), (546, 480, -92, 9.5), (630, 548, -88, 9.5), (420, 522, 168, 10), (482, 632, 160, 9.5)): V.cut('A', heart(*ta(x, y), a, r))
    V.cut('A', disc(*ta(450, 316), 3.2))
    V.vel('A', R('a', '975,965* 860,870 760,790 640,715 520,688 420,690 300,715 252,760 246,835* 206,850 203,930 240,990* 234,1080 250,1135 300,1172* 296,1128 340,1100 388,1062 402,1035* 404,1090 432,1110 500,1092 560,1040 640,960 740,905 820,895 900,920'), 0)
    for s, w in (('815,856 730,820 640,814 540,820 470,836 425,858', 3.4), ('520,816 500,795 488,765', 2.7), ('665,812 630,785 600,755', 2.7), ('605,822 570,850 552,880', 2.7), ('690,815 655,845 640,870', 2.7)): V.wire('A', L('a', s), w)
    for x, y, a, r in ((410, 872, 150, 9.5), (478, 780, -120, 9.5), (590, 748, -130, 7.5), (542, 896, 100, 9), (632, 882, 95, 8.5)): V.cut('A', heart(*ta(x, y), a, r))
    V.cut('A', disc(*ta(377, 912), 2.6))
    V.vel('A', R('a', '1030,985* 900,908 820,893 720,905 630,960 560,1030 520,1070 508,1130 520,1200 555,1230 592,1212* 600,1290 640,1350 692,1362* 692,1312 740,1280 776,1240* 830,1232 875,1185 912,1120 960,1092 1012,1106* 1045,1140 1062,1060'), 1.4)
    for s, w in (('1062,1180 1036,1070 965,1002 880,982 800,985 740,1000 700,1006', 3.6), ('860,990 822,1025 812,1060', 2.7), ('775,998 720,1040 702,1090', 2.7), ('850,985 820,965 800,938', 2.9)): V.wire('A', L('a', s), w)
    for x, y, a, r in ((697, 985, -120, 9.5), (810, 1082, 95, 10), (696, 1118, 100, 9.5)): V.cut('A', heart(*ta(x, y), a, r))
    V.cut('A', disc(*ta(688, 1166), 2.7))
    V.vel('A', R('a', '965,895* 870,810 760,740 722,660 716,560 735,490 792,482* 800,445 838,438 872,460 884,495* 905,512 916,556* 936,508 976,510 1000,560 998,610 984,642* 1020,642 1042,690 1040,760 1020,820'), 0)
    V.wire('A', L('a', '835,622 848,700 890,790 948,895'), 3.4, fade); V.wire('A', L('a', '905,635 910,700 932,770 978,842'), 3.4, fade)
    # stalks between flower and fan
    for s, w in (('985,350 1035,500 1072,650 1085,790', 7.5), ('1095,350 1095,560 1092,790', 6.4)): V.stem('A', L('a', s), w, None, 1.4)
    leaf(V, 'A', ta(1020, 470), ta(975, 405), ta(930, 470), 6.5, 1); leaf(V, 'A', ta(1050, 470), ta(1040, 405), ta(1062, 395), 4, .6)
    V.stem('A', L('a', '1092,960 1090,1120 1088,1300'), 9.5, None, 0); V.wire('A', L('a', '1032,985 1058,1080 1066,1200 1050,1330'), 1.7, fade)
    V.vel('A', disc(*ta(992, 898), 10.5, 14), 1.2); V.vel('A', disc(*ta(1092, 822), 13, 12), 1); V.vel('A', disc(*ta(1092, 935), 11, 17), 1); V.cut('A', disc(*ta(1092, 772), 5.5, 1.6), 0); V.cut('A', disc(*ta(1092, 884), 4.5, 3.6), .6)
    # ---------------- roses of row I and what grows from them
    V.stem('B', L('b', '1430,500 1490,660 1510,790 1478,880 1400,950 1290,1000'), 9, None, 1.3); V.stem('B', L('b', '1385,480 1445,660 1462,790 1440,880 1380,935'), 9, None, 1.3)
    V.vel('B', R('b', '1470,870* 1500,720 1530,600 1600,512 1655,480 1692,492* 1715,440 1735,408* 1778,445 1786,520 1770,602* 1792,592 1765,680 1722,752 1640,785 1560,815'), 1.4); V.wire('B', L('b', '1488,858 1560,772 1640,690 1690,610 1702,565'), 3, thin)
    for s in ('1530,560 1570,640', '1610,540 1628,620', '1745,560 1715,640', '1740,660 1690,690'): V.red('B', L('b', s), 2, thin)
    V.vel('B', [(-u, v) for u, v in R('b', '235,800* 160,765 80,765 0,775 -70,810 -95,870* -60,900 -45,960 -20,1010* 20,1060 55,1100 95,1136* 102,1060 132,960 142,880 190,845 240,850')], 1.4)
    for s in ('200,820 110,820 30,860 -20,930', '180,830 110,870 70,950', '190,835 140,865 118,930'): V.red('B', [(-u, v) for u, v in L('b', s)], 2.2, thin)
    V.wire('B', [(-u, v) for u, v in L('b', '195,870 300,882 400,932 452,972')], 2.4, thin)
    V.vel('B', [(-u, v) for u, v in disc(*tb(45, 742), 15.5, 17.5)], 1.4); V.cut('B', [(-u, v) for u, v in disc(*tb(16, 742), 2.6, 8)], .8)
    for s in ('95,712 140,722 190,752', '98,740 140,745 190,768'): V.stem('B', [(-u, v) for u, v in L('b', s)], 3, None, .6, .7)
    rose(V, 'B', *tb(1295, 372), 88, 0, 1)
    # little tree between the ribbons
    V.stem('A', L('bA', '1825,300 1826,400 1832,470 1812,560 1782,640'), 5, None, .8); V.vel('A', R('bA', '1770,650* 1772,600 1800,565 1812,610 1795,660 1815,690* 1812,735 1775,752 1700,760* 1760,735 1785,700'), .8, 1.6)
    V.stem('A', L('bA', '1790,740 1770,790 1786,820'), 3, None, .6); V.vel('A', disc(*tb(1786, 822, 'A'), 7.2), .8, 1.4); V.vel('A', disc(0, tb(1830, 880, 'A')[1], 8.5), .8, 1.5); V.vel('A', disc(0, tb(1830, 918, 'A')[1], 6), .8, 1.3)
    small(V, 'A', *tb(1716, 342, 'A'), 12.5, 5, 20); V.vel('A', petal(*tb(1800, 330, 'A'), -138, 34, 17, 3, .12, .3), .9, 1.6); leaf(V, 'A', tb(1822, 420, 'A'), tb(1785, 395, 'A'), tb(1782, 360, 'A'), 7, .8)
    V.stem('A', L('bA', '1820,400 1770,380 1735,352'), 3, None, .6); V.vel('A', petal(0, tb(1826, 290, 'A')[1], -90, 34, 34, 5, .07, .3), 1, 1.8, False); V.cut('A', disc(0, tb(1826, 232, 'A')[1], 3, 5), .8, False)
    # ---------------- axis B above the flower of row II: fruit with nets, frilled sprigs, bouquet, orchids, buds
    for x, y, a, rx, ry in ((110, 78, .05, 21, 24), (218, 236, -.35, 21, 25)):
        u, v = tc(x, y); V.vel('B', disc(u, v, rx, ry, a), 1.2, 2.2); c, s = math.cos(a), math.sin(a)
        for i in range(-4, 5): # net
            for sg in (1, -1): q = [(i*3.4+sg*t, 10+t*.9) for t in (-5.5, 5.5)]; q = [(px, py) for px, py in q if abs(px) < 14.5]; len(q) > 1 and V.wire('B', [(u+px*c-py*s, v+px*s+py*c) for px, py in q], 1.0, None, .3)
        for dv, r in ((ry+7, 5.6), (ry+19, 5), (ry+29, 3)): V.vel('B', disc(u-1-(dv-ry)*.13, v+dv, r), .6, 1.1)
    u, v = tc(110, 78); V.stem('B', [(u, v-20), (u+6, v-44), (u+16, v-66)], 4.5, None, .8)
    def frill(x0, y0, x1, y1, w, n): # sprig: dark berries along a stalk, bright red combs on both sides
        b = math.atan2(y1-y0, x1-x0)
        for i in range(n*2):
            t = i/(n*2-1); x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; r = w*(1.25-.85*t); sd = 1 if i % 2 else -1
            for k in range(5): c = b+sd*(1.75-.36*k); V.stem('B', [(x+r*q*math.cos(c+.22*sd*q), y+r*q*math.sin(c+.22*sd*q)) for q in (0, .4, .8, 1.05)], w*.17, lambda q: 1.15-.6*q, 0, 9)
        for i in range(n): t = i/n; x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; k = 1 if i % 2 else -1; r = w*(.46-.24*t); V.vel('B', disc(x-k*r*.62*math.sin(b), y+k*r*.62*math.cos(b), r*1.05, r*.86, b), 0, 1.0)
    frill(*tc(205, 390), *tc(58, 640), 22, 6); frill(*tc(322, 100), *tc(338, 300), 14, 4); frill(*tc(335, 360), *tc(372, 540), 15, 4)
    for s, w in (('300,690 330,860 385,1040', 4.6), ('265,820 330,930 385,1050', 3.4), ('225,720 260,820 300,900', 2.4), ('250,880 320,915 370,1000', 3.4)): V.stem('B', L('c', s), w, None, .8)
    V.vel('B', R('c', '292,615 335,650 340,710 318,790 308,850 292,790 262,710 258,645'), 1.1, 1.7); V.cut('B', disc(*tc(294, 648), 3.3, 5.2), .7); V.vel('B', R('c', '258,745 300,780 304,840 330,900 270,870 226,830 222,775'), 1.1, 1.7); V.cut('B', disc(*tc(255, 786), 3.0, 4.6), .7)
    small(V, 'B', *tc(190, 690), 13, 5, 30, .25)
    for x, y, r, a0, t, w in ((278, 590, 9.5, 2.0, -1.5, 2.5), (232, 912, 8.5, -.6, -1.4, 2.7), (142, 700, 6.5, 0, 1.2, 1.7)): V.stem('B', curl(*tc(x, y), r, a0, t), w, None, 0, .7)
    V.vel('B', R('c', '395,1060* 340,1035 300,1040* 262,1010 230,1025 232,990* 262,935 320,925* 350,960 385,1000 398,1040'), 1.2, 1.9); V.vel('B', R('c', '398,1060* 370,1150 330,1140 305,1100 268,1095 262,1060* 300,1040 350,1045'), 1.0, 1.8); V.cut('B', R('c', '388,1035* 340,985 300,985 288,1000* 330,1010 340,1030'), 1.1); V.stem('B', [(0, tc(400, 1050)[1]), (0, tc(400, 1230)[1])], 8, thin, .9)
    o = tc(255, 1268); orchid(V, 'B', *o, 1.05); V.stem('B', L('c', '330,1262 352,1215 372,1160'), 5.5, None, .8); V.stem('B', L('c', '150,1225 110,1180 60,1178 30,1190'), 3.6, None, .8); V.vel('B', R('c', '85,1190* 70,1130 82,1118 95,1150* 110,1130 118,1145 105,1190*'), .6, 1.2)
    V.vel('B', disc(*tc(8, 1200), 9.5), .9, 1.5); V.cut('B', disc(*tc(4, 1203), 2.8, 4), .5); V.vel('B', disc(*tc(48, 1268), 11, 12), .9, 1.5); V.cut('B', disc(*tc(44, 1272), 4.4, 5), .6); V.stem('B', curl(*tc(-30, 1268), 7, 0, 1.3), 2.6, None, 0, .8); V.stem('B', L('c', '40,1310 0,1318 -40,1300 -75,1310 -88,1345'), 3, None, 0, .8)
    V.stem('B', L('c', '215,1330 200,1380 185,1420'), 6, None, .8); V.stem('B', L('c', '262,1320 240,1370 200,1410'), 5.5, None, .8); leaf(V, 'B', tc(225, 1395), tc(385, 1385), tc(378, 1580), 17, 1.1); leaf(V, 'B', tc(215, 1420), tc(330, 1430), tc(300, 1572), 14, 1.1)
    for ax, D in (('B', 0), ('A', 592)):
        G = lambda P: [(p[0], p[1]+D, *p[2:]) for p in P]; g = lambda x, y: (tc(x, y)[0], tc(x, y)[1]+D); yv = lambda y: tc(450, y)[1]+D
        for s in ('470,2050 440,1910 405,1790', '460,2030 420,1940 390,1900'): V.stem(ax, [(-abs(u)*.96, v) for u, v in G(L('c', s))], 3.4, None, .7)
        V.stem(ax, [(0, yv(2060)), (0, yv(1700))], 5, None, .8, 1.1, False)
        bud(V, ax, *g(392, 1758), 10, -100); bud(V, ax, *g(378, 1892), 11, -150); V.vel(ax, petal(0, yv(1760), -90, 34, 20, 3, .12, .4), .9, 1.5, False); V.vel(ax, disc(0, yv(1595), 3.6, 6.5), .5, 1, False); leaf(V, ax, (0, yv(1760)), (-9, yv(1840)), (0, yv(1960)), 7, .5)
        leaf(V, ax, g(455, 2010), g(300, 1910), g(265, 2095), 14.5, 1.1); leaf(V, ax, g(445, 2030), g(365, 1965), g(345, 2090), 11.5, 1.1)
    # ---------------- flower of row II: full bloom with looped stamens
    bx, by = 0, tb(860, 1235)[1]
    bloom(V, 'B', bx, by, [(-104, 150, 62, 3, 3), (-76, 150, 62, 3, 3), (-128, 144, 74, 3, 4), (-52, 144, 74, 3, 4), (-153, 142, 92, 4, 6), (-27, 142, 92, 4, 6), (174, 122, 78, 3, 5), (6, 122, 78, 3, 5)], 1.6, False)
    V.vel('B', disc(0, by-62, 38, 52), 0, 1.6, False)
    for x, y, a, r in ((790, 870, .42, 17), (760, 965, .10, 18), (815, 980, .06, 15), (916, 932, -.55, 16), (905, 1036, -.05, 14), (966, 1022, -.12, 18)):
        u, v = tb(x, y); V.cut('B', disc(u+2, v, 5.6, r, a), 1.0, False); V.vel('B', disc(u+2, v+1.5, 2.6, r-3.2, a), 0, .8, False)
    for a, l, w, k in ((-128, 76, 40, 1), (-52, 76, 40, 1), (-103, 66, 36, 1), (-77, 60, 36, 1)): V.vel('B', petal(bx, by+4, a, l, w, k, 0), 0, 2.4, False); veins(V, 'B', bx, by+4, a, l, w, 3, 2.2, .3, .7, False)
    bloom(V, 'B', bx, by+4, [(150, 88, 56, 3, 5), (30, 88, 56, 3, 5), (126, 80, 54, 3, 5), (54, 80, 54, 3, 5), (90, 74, 66, 4, 4)], 0, False)
    # ---------------- leaves of row II with strings of pearls
    V.vel('B', R('b', '905,1600* 850,1480 760,1390 690,1350 640,1300 600,1240 540,1215 470,1232 440,1262* 390,1255 340,1270 330,1302* 290,1300 270,1320 280,1350* 220,1350 170,1390 165,1440 190,1490 216,1512* 208,1472 240,1455 300,1465 350,1480 382,1500* 360,1532 372,1562 420,1580 480,1580 530,1560 575,1520 622,1498* 600,1535 700,1530 800,1545'), 1.4)
    for s in ('700,1375 600,1330 500,1320 400,1330', '640,1400 520,1390 400,1410 300,1410', '690,1440 580,1430 450,1480', '740,1480 640,1470 560,1500'): V.red('B', L('b', s), 2.4, thin)
    V.vel('B', R('b', '868,1560* 760,1530 660,1525 590,1535 548,1570 540,1605 562,1632* 565,1672 600,1702 624,1708* 645,1735 685,1745 712,1722* 742,1742 790,1722 802,1690* 832,1662 846,1600'), 1.4)
    for i in range(5): t = i/4; V.red('B', L('b', f'{800-20*t:.0f},{1575+20*t:.0f} {700+10*t:.0f},{1570+45*t:.0f} {610+90*t:.0f},{1600+80*t:.0f}'), 2.2, thin)
    for x, y, r in ((793, 1478, 6.6), (752, 1441, 6.9), (703, 1407, 6.4), (654, 1382, 5.7), (606, 1367, 4.9), (566, 1361, 3.9), (534, 1360, 2.9)): u, v = tb(x, y); V.cut('B', disc(u, v, r*1.15, r, .6), .8); V.vel('B', disc(u, v, r*.70, r*.58, .6), 0, .8)
    V.cut('B', disc(*tb(504, 1362), 1.5), .4); V.cut('B', disc(*tb(822, 1508), 6, 3, .8), .8)
    for s, w in (('745,1350 830,1455 885,1580 900,1720 905,1860', 8.5), ('830,1390 885,1500 905,1640 908,1780', 6)): V.stem('B', L('b', s), w, None, .5)
    V.wire('B', L('b', '745,1372 826,1465 872,1570 886,1660'), 1.6, fade); V.wire('B', L('b', '828,1412 878,1505 898,1625'), 1.4, fade); V.stem('B', [(0, tb(0, 1440)[1]), (0, tb(0, 1960)[1])], 9, None, 0, 1.1, False)
    # berries on stalks beside the flower of row II
    for s, w in (('520,1160 420,1130 330,1095 270,1080 210,1040', 4.6), ('330,1095 270,1090 210,1135 185,1190', 3.6), ('330,1095 310,1140 330,1180', 3.4), ('340,1095 315,1040 318,1000', 3.4), ('310,1050 250,985', 5)): V.stem('B', L('b', s), w, None, .8)
    for x, y, r in ((180, 1050, 12.5), (183, 1195, 13.5), (345, 1198, 12.5), (320, 990, 13), (175, 908, 9.5)): V.vel('B', disc(*tb(x, y), r, r*1.08), 1, 1.8)
    for x, y in ((180, 1222), (326, 1220)): V.cut('B', disc(*tb(x, y), 5.6, 4), .7); V.vel('B', disc(*tb(x, y+6), 4.4, 3.4), 0, .7)
    leaf(V, 'B', tb(590, 1200), tb(480, 1160), tb(425, 1232), 9, .9)
    # ---------------- axis A between the rows: flowers on stalks, iris, hanging leaves, second rose
    yi = td(1508, 205)[1]; T = lambda X, Y: td(X, Y)
    V.stem('A', L('d', '1505,190 1492,150 1478,118'), 3.2, None, .7); V.stem('A', [(0, T(1505, 200)[1]), (0, T(1505, 60)[1])], 4, None, .7, 1, False); small(V, 'A', *T(1462, 90), 13, 5, 10); V.vel('A', disc(*T(1475, 122), 9, 11), .9, 1.5); small(V, 'A', 0, T(1503, 46)[1], 14, 5, -90); leaf(V, 'A', T(1500, 180), T(1470, 130), T(1452, 168), 8, .8)
    V.vel('A', R('d', '1506,215* 1490,182 1468,165 1448,172 1440,190* 1432,205 1440,222 1452,226* 1460,245 1480,248 1492,238* 1500,228'), 1.2, 2); V.cut('A', R('d', '1503,212* 1488,190 1470,180 1482,196 1494,212'), .9)
    V.vel('A', R('d', '1508,205* 1482,232 1476,262 1492,290 1508,306 1524,290 1540,262 1534,232'), 1.2, 2.1, False); V.cut('A', disc(0, T(1508, 214)[1], 2.6, 9), .8, False)
    for s in ('1500,232 1490,256 1500,284', '1494,228 1484,250 1488,272'): V.red('A', L('d', s), 2.2, thin)
    V.stem('A', L('d', '1390,350 1412,322 1440,290 1488,262'), 4.6, None, .9); V.stem('A', L('d', '1412,322 1400,290 1385,262'), 3.6, None, .8); V.vel('A', R('d', '1420,312* 1402,296 1396,276 1412,290 1424,300'), .7, 1.3)
    small(V, 'A', *T(1377, 238), 32, 7, 12, .22); V.stem('A', L('d', '1348,250 1326,262 1316,282 1328,296 1334,280 1322,272'), 3, None, .5)
    V.vel('A', R('d', '1440,300* 1458,292 1482,296 1494,318 1492,350 1480,362* 1492,388 1482,428* 1468,404 1456,372 1452,340 1444,322'), 1.2, 2); V.cut('A', disc(*T(1482, 326), 4.2, 5.6), .9); V.vel('A', disc(*T(1484, 327), 2.4), 0, .7); V.red('A', L('d', '1458,330 1466,370 1478,400'), 2.2, thin); V.stem('A', L('d', '1405,335 1430,322 1452,318'), 4.5, None, .8)
    # what grows from the second rose: large serrated leaf towards axis B, blades of grass
    V.stem('B', L('dB', '1055,480 1072,540 1070,600 1040,650 985,712'), 8, None, 1.2); V.stem('B', L('dB', '1035,480 1050,540 1052,600 1030,640'), 7, None, 1.2)
    V.vel('B', R('dB', '1048,648* 1068,600 1090,560 1098,520* 1088,500 1100,480 1094,455* 1104,440 1106,418 1120,396* 1142,410 1150,436 1146,462* 1160,456 1162,482 1150,502* 1172,506 1172,528 1152,540* 1158,560 1142,580 1122,584* 1100,610'), 1.3); V.red('B', L('dB', '1060,632 1094,584 1118,520 1124,450'), 2.6, thin)
    for s in ('1100,570 1130,552', '1112,535 1146,515', '1118,500 1138,476', '1110,535 1104,500', '1118,480 1112,452'): V.red('B', L('dB', s), 2, thin)
    V.stem('B', L('dB', '1078,590 1068,560 1072,525'), 3.4, thin, .8)
    for p0, p1, p2, w in (((1050, 650), (1140, 560), (1162, 645), 11), ((1050, 652), (1120, 585), (1132, 655), 9), ((1055, 640), (1140, 545), (1150, 600), 7)): leaf(V, 'B', td(*p0, 'B'), td(*p1, 'B'), td(*p2, 'B'), w, 1)
    rose(V, 'B', *td(975, 410, 'B'), 84, 1, 1)
    # crown on axis B between the bands, with a garland to both sides
    w0 = td(1190, 700, 'B')[1]; e = lambda X, Y: td(X, Y, 'B')
    V.vel('B', disc(*e(1156, 696), 17, 24, -.25), 1, 2); V.cut('B', disc(*e(1155, 697), 9.5, 16, -.25), 1.2)
    for s, w in (('1172,722 1190,712', 4), ('1135,735 1100,752 1062,745', 4), ('1140,732 1165,742 1190,738', 4), ('1136,680 1122,664 1112,670 1118,682', 3), ('1150,668 1138,652 1128,656', 3), ('1168,672 1180,656 1190,664', 3)): V.stem('B', L('dB', s), w, None, .7)
    V.vel('B', disc(0, e(1190, 738)[1], 10, 8.5), .9, 1.6, False); V.cut('B', disc(0, e(1190, 738)[1], 4, 3.4), .8, False)
    for x in (1082, 1104, 1124): leaf(V, 'B', e(x, 748), e(x-12, 730), e(x-20, 728), 4.5, .6); leaf(V, 'B', e(x, 748), e(x-12, 766), e(x-18, 770), 4.5, .6)
    # flower of row I: open bowl with a pale dome of stamens
    fx, fy = 0, 44
    bloom(V, 'A', fx, fy, [(-90, 172, 84, 4, 4), (-122, 168, 84, 4, 4), (-58, 168, 84, 4, 4), (-150, 146, 92, 4, 5), (-30, 146, 92, 4, 5), (173, 122, 84, 3, 5), (7, 122, 84, 3, 5), (144, 116, 80, 4, 6), (36, 116, 80, 4, 6), (113, 80, 54, 3, 4), (67, 80, 54, 3, 4), (90, 66, 42, 3, 0)], 1.6, False)
    V.vel('A', disc(fx, fy-30, 55, 50), 0, 2.6, False); V.red('A', disc(fx, fy-30, 46, 43), 2, None, False); V.vel('A', R('n', '-36,-22* -40,8 -26,34 0,44 26,34 40,8 36,-22* 20,-10 0,-6 -20,-10'), 0, 2.4, False)
    V.cut('A', R('n', '-36,-20 -40,-34 -30,-46* -22,-58 -8,-56* 0,-66 9,-56* 22,-58 31,-46* 40,-34 36,-20* 24,-14 16,-22* 8,-10 0,-14* -8,-10 -16,-22* -24,-14'), 1.4, False)
    for u, v in ((-25, -34), (-13, -45), (1, -49), (15, -45), (27, -34)): V.vel('A', disc(u, v, 4.4), 0, 1, False); V.stem('A', [(u, v), (u*.72, v*.55+2), (u*.45, -8)], 1.7, None, 0, .5, False)
    return np.clip(V.m.get(), 0, 1), np.clip(V.r.get(), 0, 1)
def fuller(m, r, d, K=3): # the leaves grow outwards by d units: the pile covers three quarters of the satin, as in 284. Slits stay open, dots and sprigs cut into the leaves stay as they are, the red edge moves out with the outline
    from scipy import ndimage as nd
    from PIL import Image
    up = lambda a: np.asarray(Image.fromarray(np.pad(a, 8, mode='wrap').astype(np.float32)).resize(((N+16)*K,)*2, Image.BICUBIC)); q = 40*K; sp = (PY/N/K, PX/N/K); pad = lambda a: np.pad(a[8*K:-8*K, 8*K:-8*K], q, mode='wrap')
    B = pad(up(m)) > .5; lab, n = nd.label(~B); ar = nd.sum(~B, lab, np.arange(n+1))*sp[0]*sp[1]; G = (ar[lab] > 900) & ~B; E = nd.distance_transform_edt(~B, sampling=sp); w = lambda u: (2*int(u/sp[0])+1, 2*int(u/sp[1])+1)
    lim = np.minimum(d, .52*nd.gaussian_filter(nd.maximum_filter(E*G, w(d*1.7)), 2*K)); f = np.clip((lim-E)/sp[1]+.5, 0, 1)*G; M = np.maximum(pad(up(m)).clip(0, 1), f); I = nd.distance_transform_edt(~(G & (f < .5)), sampling=sp); O = nd.distance_transform_edt(~G, sampling=sp)
    R = pad(up(r)).clip(0, 1)*np.clip((O-2.2)/1.4, 0, 1); R = np.maximum(R, .95*np.clip((2.3-I)/.9, 0, 1)*(M > .5)*(I > 0)); cut = lambda a: np.asarray(Image.fromarray(a[q:-q, q:-q].astype(np.float32)).resize((N, N), Image.BOX))
    M, R = cut(M), cut(R); print('louis: pile %.2f, before %.2f' % (M.mean(), m.mean())); return M, R
def t_louisb(): t_louis('louisb', 6.4) # the bedspread: seen flat, the pile leans over the satin and hides most of it (int 282)
def t_louis(name='louis', d=2.2):
    m, r = draw(); m, r = fuller(m, r*m, d); r = r*m; pile = 1+.10*noise(307, .6, lo=60); g = hexc(0xe6d8b0)*(1+.05*np.sin(W*200*TAU)+.035*noise(306, 1.6))[..., None]
    c = mix(g, hexc(0x35050a)*pile[..., None], blur(m, .35)); c = mix(c, hexc(0x7e0d19)*(1+.10*noise(308, .5, lo=80))[..., None], np.clip(r, 0, 1)*.92)
    save(name, c, relief(m, 3.2)*(1-.45*r)+m*noise(304, .4, lo=60)*.06, 2.0, .46+.36*m-.06*r, mean=None)
