# camjoin.py [write] [path=SHOT:FRAME[:BLEND]] : takes the camera of the frames that are still to be filmed over from out/film/cam_new (made by exchange.sh with the light of the new house) into cam and cam_used.
# Normally only the exposure columns (7 and up) change. path= also takes a new route from FRAME on; over BLEND frames (120) the old one goes over into it, so that nobody sees the joint. Frames already filmed stay as they are
import os, sys, glob, re
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); A, U, N = 'out/film/cam/', 'out/film/cam_used/', 'out/film/cam_new/'; W = 'write' in sys.argv; route = {a[5:].split(':')[0]: [int(x) for x in a.split(':')[1:]] for a in sys.argv[1:] if a.startswith('path=')}; done = {}
for f in glob.glob('out/film/final/*.mov'):
    m = re.match(r'(\w+)_(\d+)\.mov', os.path.basename(f)); done.setdefault(m[1], []).append(int(m[2]))
for f in sorted(os.listdir(A)):
    if not f.endswith('.f32'): continue
    t = f[:-4]; a, u, n = [np.fromfile(p + f, np.float32).reshape(-1, 20) for p in (A, U, N)]
    if a.shape != n.shape: print(t, 'SHAPE', a.shape, n.shape); continue
    st = min(max(done[t]) + 120 if t in done else 0, len(a)); new = a.copy(); new[st:, 7:] = n[st:, 7:]
    if t in route:
        F, B = (route[t] + [120])[:2]; assert F >= st, f'{t}: frames up to {st} are filmed'; k = np.clip((np.arange(len(a)) - F) / B, 0, 1); k = (k * k * (3 - 2 * k))[:, None]; g = np.abs(n[F:F + B, :7] - a[F:F + B, :7]); assert g[:, :3].max() < .08 and g[:, 3:6].max() < .03, (t, 'the routes are too far apart at the joint', g.max(0)); new[:, :7] = a[:, :7] + (n[:, :7] - a[:, :7]) * k; new[:, 3:6] /= np.linalg.norm(new[:, 3:6], axis=1, keepdims=True); jerk = lambda z: np.abs(np.diff(z[F - 30:F + B + 30, :6], 2, axis=0)).max(0).round(5); print(f'{t}: new route from {F}, apart by {g[:, :3].max():.3f} m at the joint; unevenness old', jerk(a), 'joined', jerk(new))
    else: p = np.abs(a[st:, :7] - n[st:, :7]).max() if st < len(a) else 0; assert p < 1e-4, (t, 'the route differs', p)
    d = np.abs(np.log(new[st:, 7] / a[st:, 7])) if st < len(a) else np.zeros(1); w = np.where(d > .003)[0]; s = np.abs(np.diff(np.log(new[:, 7]))); print('%-9s frames %5d, from %5d: exposure by up to %.1f%% %s; largest step a frame %.4f at %d' % (t, len(a), st, 100 * (np.exp(d.max()) - 1), '' if not len(w) else 'at %d-%d' % (st + w[0], st + w[-1]), s.max(), s.argmax()))
    if W and np.abs(new - a).max() > 0:
        for q, z in ((A, a), (U, u)): z = z.copy(); z[st:] = new[st:]; z.tofile(q + f)
        print('   written')
