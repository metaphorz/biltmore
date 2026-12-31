"""pops.py : looks for places where a small part of the picture changes at once while the rest goes on evenly: a room or a plant that appears late.  python video/pops.py [SHOT]  -> out/night/pops.json"""
import glob, json, os, subprocess, sys
import numpy as np
D = os.environ.get('FILMOUT', 'out/night'); W, H, T = 480, 270, 15; P = {}; out = []
for f in sorted(glob.glob(D + '/parts/' + (sys.argv[1] if len(sys.argv) > 1 else '') + '*_?????.mov')): P.setdefault(os.path.basename(f)[:-10], []).append(f)
for s, L in P.items():
    A = np.concatenate([np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-hwaccel', 'videotoolbox', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W) for f in L])
    d = np.stack([np.abs(A[i + 1].astype(np.int16) - A[i]).reshape(H // T, T, W // T, T).mean((1, 3)) for i in range(len(A) - 1)]) # change of every tile from frame to frame
    # what is usual for a tile: the largest change it or its neighbours have in the frames just before and after
    q = np.pad(d, ((0, 0), (1, 1), (1, 1)), mode='edge'); n = np.max([q[:, 1 + a:H // T + 1 + a, 1 + b:W // T + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0); z = np.pad(n, ((4, 4), (0, 0), (0, 0)), mode='edge')
    u = np.max([z[k:len(d) + k] for k in (0, 1, 2, 3, 5, 6, 7, 8)], 0); h = np.argwhere(d > 1.6 * u + 3)
    F = {}
    for i, y, x in h: F.setdefault(int(i) + 1, []).append((round(float(d[i, y, x]), 1), round((x + .5) * T / W, 3), round((y + .5) * T / H, 3)))
    print(s, len(A), 'frames,', len(F), 'with a pop', flush=True)
    for i, t in F.items(): t.sort(reverse=True); out.append({'shot': s, 'frame': i, 't': round(i / 30, 2), 'n': len(t), 'at': t[:4]}); print('  ', i, f'{i / 30:.2f}s', len(t), 'tiles', t[:2])
json.dump(out, open(D + '/pops.json', 'w'))
