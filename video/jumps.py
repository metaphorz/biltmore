"""jumps.py : looks through the filmed parts for frames that differ from both neighbours or jump in brightness: a room that came late, a flash, a bad seam.  python video/jumps.py [SHOT]"""
import glob, os, subprocess, sys
import numpy as np
D = os.environ.get('FILMOUT', 'out/night') + '/parts/'; W, H = 96, 54; T = {}
for f in sorted(glob.glob(D + (sys.argv[1] if len(sys.argv) > 1 else '') + '*_?????.mov')): T.setdefault(os.path.basename(f)[:-10], []).append(f)
for s, L in T.items():
    A = np.concatenate([np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-hwaccel', 'videotoolbox', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W) for f in L]).astype(float)
    d = np.abs(np.diff(A, axis=0)).mean((1, 2)); m = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(len(d))]); hit = [(i + 1, round(d[i], 2), round(m[i], 2)) for i in range(len(d)) if d[i] > 2.2 * m[i] + .5]
    print(s, len(A), 'frames; jumps (frame, change, usual):', hit[:30])
