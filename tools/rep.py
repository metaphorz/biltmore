# rep.py EDITS.py : checked search-and-replace. EDITS.py defines E = [(file, old, new), …]; every old text must occur exactly once, nothing is written otherwise
import sys, runpy
E = runpy.run_path(sys.argv[1])['E']; T = {}; bad = 0
for i, (p, a, b) in enumerate(E):
    s = T.get(p) or open(p).read(); n = s.count(a)
    if n != 1: print('NOT APPLIED', i, p, n, repr(a[:110])); bad += 1; continue
    T[p] = s.replace(a, b)
if bad: sys.exit(1)
for p, s in T.items():
    with open(p, 'w') as f: f.write(s)
print(len(E), 'edits in', len(T), 'files')
