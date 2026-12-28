# watch.py [DIR=out/film/final] [all] : looks at every finished part once (all: again): wrong colours (magenta), white or black frames, flashes and jumps, missing frames. prints what is wrong, keeps notes in DIR/watch.json, puts one picture for every two seconds on sheets DIR/watch_NN.jpg
import glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); D = next((a for a in sys.argv[1:] if a != 'all'), 'out/film/final'); NOTE = D + '/watch.json'; done = {} if 'all' in sys.argv or not os.path.exists(NOTE) else json.load(open(NOTE)); W, H = 384, 216
cams = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob('out/film/cam/*.json') if not f.endswith('clear.json')}; bad = 0; new = []
for f in sorted(glob.glob(D + '/*_*.mov')):
    n = os.path.basename(f)[:-4]
    if n.endswith('.mov.part'): continue # still being written
    if n in done and done[n]['size'] == os.path.getsize(f): continue
    m = re.match(r'(.+)_(\d+)$', n); shot, a = m[1], int(m[2]); want = min(120, cams[shot]['frames'] - a) if shot in cams else 0
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-hwaccel', 'videotoolbox', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True); v = np.frombuffer(raw.stdout, np.uint8); k = len(v) // (W * H * 3); v = v[:k * W * H * 3].reshape(k, H, W, 3); say = []
    if raw.stderr: say.append('ffmpeg: ' + raw.stderr.decode()[:120])
    if want and k != want: say.append(f'{k} frames, not {want}')
    x = v.astype(np.int16); mg = (np.minimum(x[..., 0], x[..., 2]) - x[..., 1] > 70) & (abs(x[..., 0] - x[..., 2]) < 60); s = mg.mean((1, 2))
    if s.max() > .002: say.append(f'magenta {s.max() * 100:.1f} % at frame {a + int(s.argmax())}')
    l = x.mean((1, 2, 3))
    if l.min() < 6 or l.max() > 215: say.append(f'brightness {l.min():.0f} to {l.max():.0f}')
    d = abs(np.diff(x[:, ::2, ::2], axis=0)).mean((1, 2, 3)) if k > 1 else np.zeros(1); md = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); j = np.where((d > 3.2 * md + 1.2))[0]
    if len(j): say.append('jump at frame ' + ', '.join(f'{a + int(i) + 1} ({d[i]:.1f} against {md[i]:.1f})' for i in j[:4]))
    done[n] = dict(size=os.path.getsize(f), frames=k, light=[round(float(l.min()), 1), round(float(l.max()), 1)], say=say); bad += bool(say); new += [(f'{shot} {a + i}', v[i].copy()) for i in range(0, k, 60)]
    if say: print(n, '; '.join(say))
json.dump(done, open(NOTE, 'w')); print(f'{len(done)} parts seen, {sum(p["frames"] for p in done.values())} frames, {bad} of the new ones with a remark')
i0 = len(glob.glob(D + '/watch_*.jpg'))
for p in range(0, len(new), 40):
    G = new[p:p + 40]; S = Image.new('RGB', (5 * (W + 4), -(-len(G) // 5) * (H + 4)), 'grey')
    for i, (t, a) in enumerate(G): im = Image.fromarray(a); ImageDraw.Draw(im).text((5, 4), t, fill=(255, 255, 0)); S.paste(im, (i % 5 * (W + 4), i // 5 * (H + 4)))
    S.save(f'{D}/watch_{i0 + p // 40:02d}.jpg', quality=88); print(f'{D}/watch_{i0 + p // 40:02d}.jpg')
