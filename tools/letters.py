# outlines of the carved words (STIX General, a free font that comes with matplotlib): height of a capital = 1, origin at the left end of the base line
import json, sys
import numpy as np
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
F = FontProperties(family='STIXGeneral', weight='regular'); OUT = {}
def area(p): x, y = p[:, 0], p[:, 1]; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def inside(q, p):
    c = False; n = len(p)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
cap = TextPath((0, 0), 'H', size=100, prop=F).get_extents().height
def flat(tp, n=5):
    R, cur = [], []
    v, c = tp.vertices, tp.codes; i = 0
    while i < len(c):
        if c[i] == 1:
            if len(cur) > 2: R.append(cur)
            cur = [v[i]]; i += 1
        elif c[i] == 2: cur.append(v[i]); i += 1
        elif c[i] == 3:
            a, b, e = np.array(cur[-1]), v[i], v[i + 1]
            for t in np.linspace(0, 1, n + 1)[1:]: cur.append((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * e)
            i += 2
        elif c[i] == 4:
            a, b, e, f = np.array(cur[-1]), v[i], v[i + 1], v[i + 2]
            for t in np.linspace(0, 1, n + 1)[1:]: cur.append((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * e + t ** 3 * f)
            i += 3
        else: i += 1
    if len(cur) > 2: R.append(cur)
    S = []
    for r in R:
        p = np.array(r) / cap; k = [0]
        for j in range(1, len(p)):
            if np.hypot(*(p[j] - p[k[-1]])) > .006: k.append(j)
        p = p[k]
        if np.hypot(*(p[0] - p[-1])) < .006: p = p[:-1]
        if abs(area(p)) > 1e-4: S.append(p)
    return S
def line(s, gap):
    x, G = 0., []
    for ch in s:
        if ch == ' ': x += .42; continue
        if ch == '·': t = np.linspace(0, 2 * np.pi, 13)[:-1]; G.append([[[round(x + .06 + .06 * np.cos(a), 4), round(.5 + .06 * np.sin(a), 4)] for a in t]]); x += .12 + gap; continue
        tp = TextPath((0, 0), ch, size=100, prop=F); P = flat(tp); e = tp.get_extents(); x0 = e.x0 / cap; P = [p - [x0, 0] + [x, 0] for p in P]
        outer = [p for p in P if not any(q is not p and inside(p[0], q) for q in P)]
        for o in outer: G.append([np.round(o, 4).tolist()] + [np.round(h, 4).tolist() for h in P if h is not o and not any(h is u for u in outer) and inside(h[0], o)])
        x += e.width / cap + gap
    return dict(w=round(x - gap, 4), g=G)
for key, s, gap in [('pacem1', 'DA · PACEM · DOMINE', .16), ('pacem2', 'IN · DIEBVS · NOSTRIS', .16), ('wagner', 'WAGNER', .16), ('gounod', 'GOUNOD', .16)]: OUT[key] = line(s, gap); print(key, OUT[key]['w'], len(OUT[key]['g']))
json.dump(OUT, open('./src/art/letters.json', 'w'), separators=(',', ':'))
