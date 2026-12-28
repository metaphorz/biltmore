# parts.py [N=4] : where the film may be cut into N parts for a phone: in the pauses between spoken lines (or inside a dissolve), so that the longest part is as short as possible. Prints "start end" for each part.
import json, sys, itertools
B = 'out/film/'
n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
T = json.load(open(B + 'timeline.json')); L = T['lines']; end = float(sys.argv[2]) if len(sys.argv) > 2 else T['len'] + 8.0
c = [round((a['e'] + b['s']) / 2, 2) for a, b in zip(L, L[1:]) if b['s'] - a['e'] >= 2.6]
best = min(itertools.combinations(c, n - 1), key=lambda k: max(b - a for a, b in zip((0,) + k, k + (end,))))
k = (0,) + best + (end,)
for a, b in zip(k, k[1:]): print('%.2f %.2f' % (a, b))
