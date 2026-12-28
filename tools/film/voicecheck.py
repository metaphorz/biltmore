"""voicecheck.py : numbers for what cannot be heard here: level, speaking rate, longest silence inside a line, peaks. Run it with a Python that has numpy and soundfile"""
import json, numpy as np, soundfile as sf
D = 'out/film/voice/'; L = json.load(open(D + 'lines.json')); R = []
for i, l in L.items():
    x, sr = sf.read(D + i + '.wav'); w = sr // 50; r = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)); db = 20 * np.log10(r + 1e-9); on = db > -42; k = np.nonzero(on)[0]; P = []; g = 0
    for q, v in enumerate(on[k[0]:k[-1]]):
        if v:
            if g > 15: P.append((round(g * .02, 2), round((k[0] + q - g) * .02, 1)))
            g = 0
        else: g += 1
    R.append((i, l['dur'], len(l['words']) / l['dur'], 20 * np.log10(np.sqrt((r[r > r.max() * .1] ** 2).mean())), max(P, default=(0, 0)), np.abs(x).max()))
a = np.array([r[3] for r in R]); print(f'levels {a.min():.1f} to {a.max():.1f} dB, {np.mean([r[2] for r in R]):.2f} words a second')
for r in R: print(f'{r[0]:10} {r[1]:5.1f} s  {r[2]:.2f} w/s  {r[3]:6.1f} dB  longest pause {r[4][0]:.2f} s at {r[4][1]:.1f}  peak {r[5]:.2f}')
