"""mix.py : the sound of the film: the narrator's lines at their places in out/film/timeline.json, the score underneath, one level throughout.
  python tools/film/mix.py [--only-check]      (a Python that has numpy, scipy and soundfile)
Reads out/film/voice/*.wav (24 kHz) and out/film/music.wav, writes out/film/sound.wav (48 kHz stereo, 24 bit), and says in numbers what cannot be heard here:
how far the voice stands above the music in every line, the loudness, the peaks."""
import json, math, os, subprocess, sys, re, time
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve, lfilter
from scipy.ndimage import gaussian_filter1d, minimum_filter1d

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'; F = ROOT + os.environ.get('FILMOUT', 'out/film') + '/'
SR = 48000; TL = json.load(open(F + 'timeline.json')); LEN = TL['len']; END = LEN + 8.0; N = int(END * SR); L = TL['lines']
VOICE, UNDER, FREE, TARGET, PEAK = -19.0, -34.5, -24.0, -16.0, -1.5     # dB: voice while speaking, music under it, music alone, whole film (LUFS), highest peak
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20)
def env(x, a, r):   # level that rises in a and falls in r seconds, on a 1 ms grid
    w = SR // 1000; e = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)); o = np.empty_like(e); ka, kr = math.exp(-1 / (a * 1000)), math.exp(-1 / (r * 1000)); y = 0.
    for i, v in enumerate(e): k = ka if v > y else kr; y = k * y + (1 - k) * v; o[i] = y
    return o
def grid(g, n): return np.interp(np.arange(n), np.arange(len(g)) * (SR // 1000) + SR // 2000, g)
def speech_level(x):   # level of the spoken parts only
    w = SR // 50; r = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)); r = r[r > r.max() * .09]; return db(np.sqrt((r ** 2).mean()))
def bell(f, g, q):   # one band up or down
    A = 10 ** (g / 40); w = 2 * math.pi * f / SR; al = math.sin(w) / (2 * q); b = np.array([1 + al * A, -2 * math.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * math.cos(w), 1 - al / A]); return b / a[0], a / a[0]

def shelf(f, g, S=.8):   # everything above f up or down
    A = 10 ** (g / 40); w = 2 * math.pi * f / SR; c = math.cos(w); al = math.sin(w) / 2 * math.sqrt((A + 1 / A) * (1 / S - 1) + 2); q = 2 * math.sqrt(A) * al
    b = np.array([A * ((A + 1) + (A - 1) * c + q), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - q)]); a = np.array([(A + 1) - (A - 1) * c + q, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - q]); return b / a[0], a / a[0]

def voice(id):
    x, sr = sf.read(F + f'voice/{id}.wav'); x = x if x.ndim == 1 else x.mean(1); x = resample_poly(x, SR // sr, 1); n0 = len(x); x = np.concatenate([x, np.zeros(SR)])
    x = sosfilt(butter(2, 72, 'high', fs=SR, output='sos'), x)                        # no rumble
    for f, g, q in ((210, 1.0, .8), (330, -1.4, 1.1), (3100, 1.6, .8)): b, a = bell(f, g, q); x = lfilter(b, a, x)   # a little body, less box, a little more clarity
    hi = sosfiltfilt(butter(2, [5200, 9800], 'band', fs=SR, output='sos'), x); e = env(hi, .002, .05); ref = lin(speech_level(x) - 15); cut = np.minimum(1, (ref / np.maximum(e, 1e-9)) ** .6); x = x - hi * (1 - grid(gaussian_filter1d(cut, 3), len(x)))   # softer s
    x *= lin(VOICE - speech_level(x)); e = db(env(x, .006, .14)); over = np.maximum(0, e - (VOICE - 1)); x *= lin(grid(gaussian_filter1d(-over * .5, 4), len(x)))                                   # evens out loud words
    x *= lin(VOICE - speech_level(x)); return x, n0

def room():   # the small, quiet room the narrator sits in
    n = int(.42 * SR); t = np.arange(n) / SR; r = np.random.default_rng(3); o = []
    for c in range(2): y = sosfilt(butter(1, [260, 5200], 'band', fs=SR, output='sos'), r.standard_normal(n)) * np.exp(-t * 6.9 / .34) * np.clip((t - .006) / .008, 0, 1); o.append(y / np.sqrt((y * y).sum()))
    return np.stack(o, 1)

def loudness(f):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; t = t[t.rindex('Summary'):]
    g = lambda k: float(re.search(k + r':\s*(-?[\d.]+)', t).group(1)); return g('I'), g('LRA'), g('Peak')

def main():
    T0 = time.time(); V = np.zeros(N); sp = []
    for l in L:
        x, n0 = voice(l['id']); a = int(l['s'] * SR); k = min(len(x), N - a); V[a:a + k] += x[:k]; sp.append((l['s'], l['s'] + n0 / SR))
    M, sr = sf.read(F + 'music.wav'); assert sr == SR; M = np.concatenate([M, np.zeros((max(0, N - len(M)), 2))])[:N]; b, a = shelf(2300, 3.5); M = lfilter(b, a, M, axis=0)   # a little more bow and air: the instruments are recorded dark
    # the music's own long swell stays, but gently: half of the difference to its middle level is taken out
    w = SR // 10; r = np.sqrt((M[:N // w * w].reshape(-1, w, 2) ** 2).mean((1, 2))); lv = db(gaussian_filter1d(r, 25)); mid = np.median(lv[lv > lv.max() - 30]); even = np.clip(-(lv - mid) * .5, -6, 6)
    # two levels: under the voice and free; short pauses are not worth coming up for
    t = np.arange(len(r)) * .1; up = np.ones(len(r))
    for i, (a, e) in enumerate(sp):
        nx = sp[i + 1][0] if i + 1 < len(sp) else 1e9; gap = nx - e; hold = nx if gap < 1.7 else e
        up = np.minimum(up, np.clip(np.where(t < a, (a - .12 - t) / .75, np.where(t > hold, (t - hold - .1) / 1.5, 0)), 0, 1) if gap >= 1.7 else np.clip(np.where(t < a, (a - .12 - t) / .75, np.where(t > nx, 1, 0)), 0, 1))
        if 1.7 <= gap < 4.5: k = (t > e) & (t < nx); up[k] = np.minimum(up[k], .35 + .65 * (gap - 1.7) / 2.8)
    up = gaussian_filter1d(up, 1.6); up = up * up * (3 - 2 * up); g = UNDER + (FREE - UNDER) * up - mid + even; G = np.interp(np.arange(N), np.arange(len(g)) * w + w // 2, g)
    b, a = bell(2100, -4.5, .55); D = lfilter(b, a, M, axis=0); U = np.interp(np.arange(N), np.arange(len(up)) * w + w // 2, up)[:, None]; M = (D * (1 - U) + M * U) * lin(G)[:, None]                  # makes room where speech lives
    h = room(); wet = np.stack([fftconvolve(V, h[:, c])[:N] for c in (0, 1)], 1); y = np.stack([V, V], 1) + wet * lin(-23) + M
    # how clear the voice stands, in the band that carries words
    bp = butter(2, [400, 4000], 'band', fs=SR, output='sos'); v1, m1 = sosfilt(bp, V), sosfilt(bp, M.mean(1)); low = []
    for l, (s, e) in zip(L, sp):
        q = slice(int(s * SR), int(e * SR)); d = speech_level(v1[q]) - db(np.sqrt((m1[q] ** 2).mean())); low.append((round(float(d), 1), l['id']))
    low.sort(); print('voice above the music, 400 to 4000 Hz: least', low[:6], ' most', low[-3:])
    # one loudness for the film, then a look-ahead limiter on four times the samples
    sf.write(F + '_t.wav', y.astype(np.float32), SR, subtype='FLOAT'); I0, _, _ = loudness(F + '_t.wav'); gain = TARGET - I0
    for turn in range(2):
        z = y * lin(gain); pk = np.zeros(N)
        for c in (0, 1):
            for a in range(0, N, SR * 20): s = z[max(0, a - 64):a + SR * 20 + 64, c]; u = np.abs(resample_poly(s, 4, 1)).reshape(-1, 4).max(1); u = u[a - max(0, a - 64):][:min(SR * 20, N - a)]; pk[a:a + len(u)] = np.maximum(pk[a:a + len(u)], u)
        k = np.minimum(1, lin(PEAK - .15) / np.maximum(pk, 1e-9)); k = minimum_filter1d(k, 481); k = gaussian_filter1d(k, 110); z *= k[:, None]; sf.write(F + '_t.wav', z.astype(np.float32), SR, subtype='FLOAT'); I1, lra, tp = loudness(F + '_t.wav')
        if abs(I1 - TARGET) < .15: break
        gain += TARGET - I1
    f = np.clip((END - np.arange(N) / SR) / .6, 0, 1); z *= f[:, None]; sf.write(F + 'sound.wav', z, SR, subtype='PCM_24'); os.remove(F + '_t.wav')
    print(f'{END:.1f} s; loudness {I1:.1f} LUFS, range {lra:.1f} LU, true peak {tp:.1f} dB, limiter at most {db(k.min()):.1f} dB, working {100 * np.mean(k < .97):.2f} % of the time; {time.time() - T0:.0f} s of work')
    q = np.sqrt((z[:N // SR * SR].reshape(-1, SR, 2) ** 2).mean((1, 2))); print('quietest second inside the film', round(float(db(q[3:int(LEN)].min())), 1), 'dB at', 3 + int(q[3:int(LEN)].argmin()), 's; loudest', round(float(db(q.max())), 1), 'dB at', int(q.argmax()), 's')

main()
