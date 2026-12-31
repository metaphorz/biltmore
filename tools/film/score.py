"""score.py : the music of the film, written for it and timed to out/film/timeline.json. Acoustic instruments, major keys, one theme for the house and
smaller ones for its parts. Run with the Python that has tinysoundfont:
  python tools/film/score.py [first second] [last second]
Writes out/film/music.wav (48 kHz stereo, float). Instruments: MuseScore_General.sf2 (MIT licence); hall made here."""
import json, sys, math, random, itertools, os, time
import numpy as np, soundfile as sf, tinysoundfont
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
SF2 = os.environ.get('SF2') or ROOT + 'ref/MuseScore_General.sf2'
FO = os.environ.get('FILMOUT', 'out/film'); SR = 48000; TL = json.load(open(ROOT + FO + '/timeline.json')); LEN = TL['len']; END = LEN + 8.0
LN = {l['id']: l for l in TL['lines']}; SH = {s['id']: s for s in TL['shots']}
s = lambda k: LN[k]['s']; e = lambda k: LN[k]['e']
random.seed(11); rng = np.random.default_rng(11)

# ---------------------------------------------------------------- instruments: preset, level (dB, loud passages), hall, place, low-pass, kind
I = {'piano': (0, -21.5, .26, -.05, 6000, 'p'), 'felt': (0, -21.5, .36, 0, 2500, 'p'), 'harp': (46, -25, .36, .28, 7500, 'p'), 'guitar': (24, -26, .24, -.26, 6500, 'p'),
     'pizz': (45, -26, .36, .10, 7500, 'p'), 'strings': (48, -25, .46, -.10, 5600, 's'), 'low': (48, -26, .44, .16, 3600, 's'), 'violins': (48, -23.5, .44, -.22, 6800, 's'),
     'violin': (40, -26, .44, -.20, 6000, 'w'), 'viola': (41, -28, .42, .12, 5200, 'w'), 'cello': (42, -22.5, .40, .20, 4600, 'w'), 'flute': (73, -25.5, .42, -.12, 7200, 'w'),
     'clar': (71, -24.5, .36, .14, 6200, 'w'), 'oboe': (68, -27, .40, -.05, 6200, 'w'), 'bassoon': (70, -26, .36, .22, 4600, 'w'), 'horn': (60, -24, .52, .10, 3600, 'w'),
     'bass': (43, -26, .30, .06, 1800, 's'), 'pbass': (32, -26, .22, .04, 2200, 'p'), 'glock': (9, -34, .46, .24, 9000, 'p'), 'timp': (47, -29, .50, 0, 2500, 'p'), 'marimba': (12, -30, .34, .30, 7000, 'p')}
EV = {k: [] for k in I}; CC = {k: [] for k in I}   # notes (t, on, pitch, velocity) ; breath: (t0, t1, value0, value1)

NAME = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def pitch(n): return NAME[n[0]] + (n.count('#') - n[1:].count('b')) + 12 * (int(n[-1]) + 1)
def pc(n): return (NAME[n[0]] + n[1:].count('#') - n[1:].count('b')) % 12
Q = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'sus': (0, 5, 7), '7sus': (0, 5, 7, 10), '6': (0, 4, 7, 9), 'add9': (0, 4, 7, 2), 'm9': (0, 3, 10, 2), 'dim': (0, 3, 6), '9': (0, 4, 10, 2), '9s': (0, 2, 7, 10)}
def chord(c, tr=0):
    c, _, b = c.partition('/'); r = c[:2] if len(c) > 1 and c[1] in '#b' else c[:1]; root = pc(r); P = [(root + q + tr) % 12 for q in Q[c[len(r):]]]
    return ((pc(b) if b else root) + tr) % 12, P
def mel(txt, tr=0):   # 'A4:2 D5:1 | r:1' -> [(pitch or None, beats)]
    out = []
    for w in txt.replace('|', ' ').split(): n, _, d = w.partition(':'); out.append((None if n == 'r' else pitch(n) + tr, float(d or 1)))
    return out
def prog(txt, meter):  # 'D | F#m/C# | Em7 A7' -> [(chord, beats)]
    out = []
    for bar in txt.split('|'):
        w = bar.split()
        if len(w) == 2 and meter == 3: out += [(w[0], 2), (w[1], 1)]
        else: out += [(c, meter / len(w)) for c in w]
    return out

SECS = []
class Sec:
    """a passage of music laid between two moments of the film: calm rubato, slower at the ends of phrases"""
    def __init__(o, t0, t1, bars, meter, phrase=4, rub=.05, rit=.16, tr=0, dyn=1.0):
        o.t0, o.t1, o.n, o.m, o.tr, o.dyn = t0, t1, bars * meter, meter, tr, dyn; k = 8; w = []
        for i in range(o.n * k):
            b = i / k; ph = (b / meter % phrase) / phrase; left = (o.n - b) / meter
            w.append((1 + rub * math.cos(2 * math.pi * ph) ** 3) * (1 + rit * max(0, 1 - left / 1.6) ** 1.5))
        T = np.concatenate([[0], np.cumsum(w)]); o.T = T / T[-1] * (t1 - t0) + t0; o.G = np.arange(o.n * k + 1) / k; o.bpm = 60 / ((t1 - t0) / o.n); SECS.append((t0, t1, bars, meter, o.bpm))
    def t(o, b): return float(np.interp(b, o.G, o.T)) if b <= o.n else o.t1 + (b - o.n) * 60 / o.bpm
    def d(o, b): f = o.dyn; return f(b / o.m) if callable(f) else f

def note(i, t0, t1, p, v):
    j = random.uniform(-.011, .011); v = min(1, max(.04, v * random.uniform(.95, 1.05))); EV[i].append((max(0, t0 + j), 1, p, v)); EV[i].append((max(.02, t1 + j), 0, p, 0))
def play(S, i, b, d, p, v, leg=.96):
    if p is None or v <= 0: return
    note(i, S.t(b), S.t(b + d * leg), p, v * S.d(b))
def line(S, i, notes, bar=0, v=.6, o=0, leg=None, swell=.30):
    """a melody: long notes breathe, phrases lean towards their middle"""
    kind = I[i][5]; leg = leg or (1.03 if kind != 'p' else 1.25); b = bar * S.m; tot = sum(d for _, d in notes)
    for p, d in notes:
        if p is not None:
            TUNE.append((S.t(b), S.t(b + d), p + 12 * o)); x = (b - bar * S.m) / tot; ac = 1.07 if abs(b % S.m) < 1e-6 else 1.0; vv = v * ac * (.93 + .12 * math.sin(math.pi * x)); play(S, i, b, d, p + 12 * o, vv, leg)
            if kind != 'p':
                a, c = S.t(b), S.t(b + d); L = c - a; top = 1.0; lo = 1 - swell * min(1, L / 1.6); m = a + L * (.42 if L > .9 else .25)
                CC[i] += [(a, m, (lo + top) / 2 if L < .9 else lo + .06, top), (m, c, top, lo)]
        b += d
LAST = {}; TUNE = []   # TUNE: (from, to, pitch) of every note of a melody
def voicing(prev, pcs, lo, hi, n, away=()):
    c = [p for p in range(lo, hi + 1) if p % 12 in pcs]; best = None
    for q in itertools.combinations(c, n):
        if len({x % 12 for x in q}) < min(n, len(pcs)): continue
        gap = [q[k + 1] - q[k] for k in range(n - 1)]
        if any(g > 12 for g in gap): continue
        cost = sum(abs(a - b) for a, b in zip(q, prev)) if prev else abs(sum(q) / n - (lo + hi) / 2) * 2
        cost += sum(3 for g in gap if g < 3) + sum(4 for k, g in enumerate(gap) if g < 5 and q[k] < 50)
        for p in q: cost += sum(9 * w for m, w in away if abs(p - m) in (1, 13))
        if best is None or cost < best[0]: best = (cost, q)
    return list(best[1]) if best else sorted((c or [60])[:n])
def pad(S, i, pr, bar=0, lo=52, hi=72, n=3, v=.5, br=.16, key=None):
    """held chords: every voice goes to the nearest place, common notes stay down"""
    b = bar * S.m; key = key or i; V = []
    for c, d in pr: _, P = chord(c, S.tr); a0, a1 = S.t(b), S.t(b + d); away = [(p, min(e_, a1) - max(s_, a0)) for s_, e_, p in TUNE if e_ > a0 + .05 and s_ < a1 - .05]; q = voicing(LAST.get(key), P, lo, hi, n, away); LAST[key] = q; V.append((b, d, q)); b += d
    held = {}
    for k, (b, d, q) in enumerate(V):
        nxt = V[k + 1][2] if k + 1 < len(V) else []
        for p in q:
            st = held.pop(p, b)
            if p in nxt and b + d - st < 2.2 * S.m: held[p] = st
            else: play(S, i, st, b + d - st, p, v, 1.02)
        a, c, m = S.t(b), S.t(b + d), S.t(b + d * .45); CC[i] += [(a, m, 1 - br, 1.0), (m, c, 1.0, 1 - br)]
def bass(S, i, pr, bar=0, v=.55, pat=((0, 1.0, 0),), lo=36, br=.14):
    """pat: (beat within the chord, length as part of what is left, 0 root / 7 fifth / 12 octave)"""
    b = bar * S.m
    for c, d in pr:
        r, P = chord(c, S.tr); base = lo + (r - lo) % 12
        for off, part, up in pat:
            if off >= d: continue
            u = up if up != 7 or (r + 7) % 12 in P else 12; play(S, i, b + off, max(.25, (d - off) * part), base + u, v * (1 if off == 0 else .82), .98)
        if I[i][5] != 'p': a, e_, m = S.t(b), S.t(b + d), S.t(b + d * .4); CC[i] += [(a, m, 1 - br, 1.0), (m, e_, 1.0, 1 - br)]
        b += d
def ladder(c, tr, lo, hi):
    r, P = chord(c, tr); base = lo + (r - lo) % 12; return [base] + [p for p in range(base + 5, hi + 1) if p % 12 in P]
def arp(S, i, pr, pat, step, bar=0, v=.4, lo=38, hi=79, ring=2.2):
    """broken chords: pat = places on the ladder of chord notes, one every `step` beats; None = rest"""
    b = bar * S.m
    for ci, (c, d) in enumerate(pr):
        L = ladder(c, S.tr, lo, hi); n = int(round(d / step)); nx = chord(pr[ci + 1][0], S.tr)[1] if ci + 1 < len(pr) else []
        for k in range(n):
            q = pat[(int(round((b % S.m) / step)) + k) % len(pat)] if d < S.m else pat[k % len(pat)]
            if q is None: continue
            p = L[min(q, len(L) - 1)]; play(S, i, b + k * step, step * ring if p % 12 in nx else min(step * ring, d - k * step + .06), p, v * (1.12 if k == 0 else .9 + .06 * math.sin(k)), 1)
        b += d
def chug(S, i, pr, hits, bar=0, v=.4, lo=52, hi=70, n=3, ln=.35):
    """short chords on chosen beats (plucked strings, guitar)"""
    b = bar * S.m
    for c, d in pr:
        _, P = chord(c, S.tr); q = voicing(LAST.get(i + '~'), P, lo, hi, n); LAST[i + '~'] = q
        for h, g in hits:
            if h < d:
                for k, p in enumerate(q): t0 = S.t(b + h) + k * .012; note(i, t0, t0 + ln * 60 / S.bpm, p, v * g * S.d(b))
        b += d
def roll(S, b, d, p, v0, v1):
    n = int(d * 60 / S.bpm / .085); [note('timp', S.t(b + d * k / n), S.t(b + d * k / n) + .25, p, (v0 + (v1 - v0) * k / n) * (1 if k % 2 else .86)) for k in range(n)]
ramp = lambda *P: (lambda x: float(np.interp(x, [a for a, _ in P], [b for _, b in P])))

# ---------------------------------------------------------------- themes
A1 = 'A4:2 D5:1 | C#5:2 A4:1 | B4:2 F#4:1 | A4:3 | G4 A4 B4 | A4:2 F#4:1 | G4 F#4 E4 | E4:3'; cA1 = 'D | F#m/C# | Bm | F#m/A | G | D/F# | Em7 | A7sus A7'
A2 = 'A4:2 D5:1 | C#5:2 E5:1 | D5:2 B4:1 | A4:3 | B4 C#5 D5 | A4:2 F#4:1 | F#4:2 E4:1 | D4:3'; cA2 = 'D | F#m/C# | Bm | D/A | G | D/F# | E9s A7 | D'
AB = 'B4:1 D5:2 | C#5:1 E5:2 | D5 C#5 A4 | B4:3 | G4 B4 D5 | C#5:2 B4:1 | A4:2 F#4:1 | G4:2 E4:1'; cAB = 'G | A/G | D/F# | Bm | Em7 | A7 | D | A7sus A7'
B1 = 'D4 G4:1.5 A4:.5 B4 | C5:1.5 B4:.5 A4 G4 | A4:2 D4 A4 | B4:1.5 A4:.5 G4:2 | E4 G4 C5:1.5 B4:.5 | B4 A4:.5 G4:.5 D4:2 | C5 B4 A4 G4 | A4:3 r:1'; cB1 = 'G | C/G G | D/F# | Em | C | G/B | Am7 | Dsus D'
B2 = 'D4 G4:1.5 A4:.5 B4 | C5:1.5 D5:.5 E5:2 | D5:1.5 C5:.5 B4 A4 | B4:2 E4 G4 | C5 E5 D5 C5 | B4:1.5 A4:.5 G4 B4 | A4:2 D4 A4 | G4:4'; cB2 = 'G | C | D/F# | Em | C | G/D | D7sus D7 | G'
C1 = 'C4:1.5 A3:.5 C4 D4 | F4:2 E4 D4 | D4:1.5 C4:.5 Bb3 D4 | C4:3 G3 | C4 E4:1.5 D4:.5 C4 | D4 A3:2 D4 | Bb3 D4 F4 E4:.5 D4:.5 | E4:1.5 D4:.5 C4:2'; cC1 = 'F | Dm | Bb | C | Am | Dm | Gm7 | C7sus C7'
C2 = 'C4:1.5 A3:.5 C4 F4 | A4:2 G4 F4 | F4:1.5 E4:.5 D4 F4 | E4 G4:2 E4 | E4:1.5 D4:.5 C4 E4 | D4 F4 A3:2 | Bb3 D4 C4 G3 | A3:4'; cC2 = 'F | F/A | Bb | C/Bb | Am7 | Dm | Gm7 C7 | F'
D1 = 'E4:.5 A4:.5 C#5:.5 A4:.5 E5 C#5 | F#5:.5 E5:.5 D5:.5 C#5:.5 B4 D5 | G#4:.5 B4:.5 D5:.5 B4:.5 E5 D5 | C#5:.5 D5:.5 C#5:.5 B4:.5 A4 r | F#4:.5 A4:.5 C#5:.5 A4:.5 F#5 E5 | D5:.5 C#5:.5 B4:.5 A4:.5 F#4 A4 | B4:.5 C#5:.5 D5:.5 B4:.5 G#4 E4 | A4:2 r:2'
cD1 = 'A | D | E7 | A | F#m | D | Bm7 E7 | A'
M1 = 'D5 B4:.5 C5:.5 D5 | E5 C5 E5 | D5 B4 G4 | A4:2 r | B4 G4:.5 A4:.5 B4 | C5 A4 C5 | A4 F#4 D4 | G4:2 r'; cM1 = 'G | C | G/B | D | Em | Am | D7 | G'
M2 = 'A4 F#4:.5 G4:.5 A4 | B4 G4 B4 | C#5 A4:.5 B4:.5 C#5 | D5:2 C5 | B4 D5 G5 | E5 G5 E5 | D5:.5 C5:.5 B4 A4 | G4:2 r'; cM2 = 'D | G | A7 | D D7 | G/B | C | G/D D7 | G'
E1 = 'Bb4:3 Eb5 | D5:2 F5 Bb4 | Eb5:3 G5 | C5:2 Eb5:2 | Bb4:2 G4 Bb4 | C5:1.5 Bb4:.5 Ab4 C5 | Ab4:2 C5 Eb5 | F5:3 r'; cE1 = 'Eb | Bb/D | Cm | Ab | Eb/G | Ab | Fm7 | Bbsus Bb'
E2 = 'G5:3 F5 | F5:1.5 D5:.5 Bb4:2 | Eb5:2 G5 Eb5 | C5:3 D5 | Eb5:2 G4 Bb4 | C5 Bb4 Ab4:2 | F4 Ab4 Bb4 D5 | Eb5:4'; cE2 = 'Eb | Bb/D | Cm | Ab | Eb/Bb | Ab Fm7 | Bb7 | Eb'
F1 = 'E5:.333 D5:.333 C5:.334 G4:.667 A4:.333 | A4:.333 C5:.333 A4:.334 G4:.667 E4:.333 | D5:.333 E5:.333 D5:.334 B4:.667 G4:.333 | C5:.333 D5:.333 E5:.334 G5 | E5:.333 D5:.333 C5:.334 A4:.667 C5:.333 | A4:.333 B4:.333 C5:.334 D5:.667 C5:.333 | B4:.333 A4:.333 G4:.334 D5:.667 B4:.333 | C5 r'
cF1 = 'C | F C | G | C | Am | F | G7 | C'

WZ = [0, 2, 3, 4, 3, 2]                      # a bar of three in quavers
RIV = [0, 1, 2, 3, 4, 3, 2, 1]               # a bar of four in quavers
cam = json.load(open(ROOT + FO + '/cam/top.json')); LEAVE = SH['top']['s'] + cam['keys'][11]   # the camera passes through the Observatory's window

def build():
    # 1  over the lawn to the door: the theme of the house, piano alone, then strings
    S = Sec(.7, s('hall') - .5, 16, 3, 8, dyn=ramp((0, .82), (4, .9), (8, 1.0), (13, 1.18), (15, 1.1), (16, .95)))
    line(S, 'felt', mel(A1), 0, .56); arp(S, 'felt', prog(cA1, 3), WZ, .5, 0, .30, 38, 74); pad(S, 'strings', prog(cA1, 3)[4:], 4, 54, 69, 3, .34); bass(S, 'bass', prog(cA1, 3)[4:], 4, .34)
    line(S, 'violins', mel(A2), 8, .56); arp(S, 'piano', prog(cA2, 3), WZ, .5, 8, .34, 38, 76); pad(S, 'low', prog(cA2, 3), 8, 50, 67, 3, .44); bass(S, 'bass', prog(cA2, 3), 8, .46)
    line(S, 'horn', mel('F#4:3 | E4:3 | D4:3 | F#4:3 | G4:3 | F#4:3 | B3:2 C#4:1 | F#4:3'), 8, .36); line(S, 'glock', mel('r:3 | r:3 | r:3 | r A5 D6 | r:3 | r:3 | r:3 | r A5 D6'), 8, .22)
    # 2  hall, Winter Garden, the tiled vault
    S = Sec(s('hall') - .5, s('billiard') - .35, 16, 3, 4, dyn=ramp((0, .86), (5, .92), (8, 1.0), (13, 1.06), (16, .8)))
    line(S, 'clar', mel(AB), 0, .52); arp(S, 'guitar', prog(cAB, 3), WZ, .5, 0, .50, 43, 74); pad(S, 'strings', prog(cAB, 3), 0, 55, 71, 3, .32); bass(S, 'pbass', prog(cAB, 3), 0, .46, ((0, .9, 0),))
    line(S, 'flute', mel(A2), 8, .55); arp(S, 'harp', prog(cA2, 3), [0, 2, 4, 5, 4, 3], .5, 8, .46, 43, 84); pad(S, 'strings', prog(cA2, 3), 8, 55, 71, 3, .40); bass(S, 'bass', prog(cA2, 3), 8, .38)
    line(S, 'cello', mel('F#3:3 | A3:3 | F#3:2 G3:1 | F#3:3 | D3:3 | A3:3 | B3:2 G3:1 | F#3:3'), 8, .40)
    # 3  Billiard Room, the door in the panelling, Smoking Room: light feet
    S = Sec(s('billiard') - .35, s('banquet') - 1.0, 14, 4, 4, .03, dyn=ramp((0, .9), (10, 1), (13, .8)))
    bass(S, 'pizz', prog('A | A/C#', 4), 0, .5, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', prog('A | A/C#', 4), ((1, .9), (3, .8)), 0, .42)
    line(S, 'clar', mel(D1), 2, .55); bass(S, 'pizz', prog(cD1, 4), 2, .56, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', prog(cD1, 4), ((1, .9), (3, .8)), 2, .44); pad(S, 'strings', prog(cD1, 4), 2, 55, 70, 3, .26)
    line(S, 'bassoon', mel(' '.join(D1.split('|')[4:7]) + ' A4:3 r', -12), 10, .52); line(S, 'flute', mel('A4:.5 C#5:.5 E5 r:2 | r:4 | r:2 D5:.5 E5:.5 D5 | C#5:3 r'), 10, .40); bass(S, 'pizz', prog('F#m | D | Bm7 E7 | A', 4), 10, .5, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', prog('F#m | D | Bm7 E7 | A', 4), ((1, .9), (3, .7)), 10, .38); pad(S, 'strings', prog('F#m | D | Bm7 E7 | A', 4), 10, 55, 70, 3, .28)
    # 4  Banquet Hall: horns and strings under the high vault
    S = Sec(s('banquet') - .9, s('breakfast') - .4, 16, 4, 4, .05, dyn=ramp((0, .84), (4, .9), (8, .96), (11, 1.1), (13, 1.22), (15, 1.1), (16, .8)))
    line(S, 'horn', mel(B1), 0, .58); pad(S, 'low', prog(cB1, 4), 0, 48, 66, 4, .44); bass(S, 'bass', prog(cB1, 4), 0, .48); arp(S, 'harp', prog(cB1, 4), [0, 2, 3, 4], 1, 0, .34, 43, 74)
    line(S, 'violins', mel(B2), 8, .60); line(S, 'horn', mel('B3:4 | E4:4 | D4:4 | B3:4 | E4:2 G4:2 | D4:4 | G4:2 F#4:2 | G4:4'), 8, .52); pad(S, 'low', prog(cB2, 4), 8, 48, 67, 4, .54); bass(S, 'bass', prog(cB2, 4), 8, .58)
    line(S, 'cello', mel('G3 B3 D4:2 | C4 G3 E4:2 | A3:2 F#3:2 | G3 B3 E3:2 | E3 G3 C4:2 | D4:2 B3:2 | C4:2 A3 F#3 | G3:4'), 8, .44); roll(S, 7 * 4 + 2, 2, 38, .10, .38); roll(S, 46 + 10, 2, 38, .16, .44); note('timp', S.t(32), S.t(34), 43, .5); note('timp', S.t(60), S.t(63), 43, .46)
    # 5  Breakfast Room and Salon: a small minuet
    S = Sec(s('breakfast') - .4, s('music') - .5, 24, 3, 4, .03, dyn=ramp((0, .9), (8, .94), (16, 1.02), (23, .85)))
    line(S, 'violin', mel(M1), 0, .52); line(S, 'cello', mel('G3:3 | E3:3 | B2:3 | D3:3 | E3:3 | A2:3 | D3:3 | G2:2 r'), 0, .42); chug(S, 'pizz', prog(cM1, 3), ((1, .9), (2, .8)), 0, .36, 55, 70); line(S, 'viola', mel('B3:3 | C4:3 | D4:3 | F#3:3 | G3:3 | E4:3 | C4:3 | B3:2 r'), 0, .36)
    line(S, 'flute', mel(M2), 8, .52); arp(S, 'harp', prog(cM2, 3), [0, 2, 3, 4, 3, 2], .5, 8, .38, 43, 79); pad(S, 'strings', prog(cM2, 3), 8, 55, 70, 3, .30); bass(S, 'bass', prog(cM2, 3), 8, .32)
    line(S, 'violin', mel(M1), 16, .52); line(S, 'flute', mel('B5:3 | G5:3 | r:3 | F#5:2 r | G5:3 | E5:3 | F#5 A5 C6 | B5:2 r'), 16, .32); line(S, 'cello', mel('G3:3 | E3:3 | B2:3 | D3:3 | E3:3 | A2:3 | D3:3 | G2:3'), 16, .42); chug(S, 'pizz', prog(cM1, 3), ((1, .9), (2, .8)), 16, .36, 55, 70); line(S, 'viola', mel('B3:3 | C4:3 | D4:3 | F#3:3 | G3:3 | E4:3 | C4:3 | B3:3'), 16, .36)
    # 6  Music Room: someone at the piano
    S = Sec(s('music') - .4, s('gallery') - .3, 16, 3, 4, .08, .2, tr=-4, dyn=ramp((0, .92), (9, 1.05), (12, 1.1), (16, .8)))
    line(S, 'piano', mel(A1, -4), 0, .58); arp(S, 'piano', prog(cA1, 3), WZ, .5, 0, .34, 34, 70); line(S, 'piano', mel(A2, -4), 8, .62, 0); line(S, 'piano', mel(A2, -4), 8, .34, 1); arp(S, 'piano', prog(cA2, 3), [0, 1, 2, 3, 2, 1], .5, 8, .38, 34, 72)
    # 7, 8  Tapestry Gallery, Library: the long theme, oboe, then the cello
    S = Sec(s('gallery') - .3, s('library') - .5, 8, 4, 4, .05, .08, dyn=ramp((0, .88), (4, .96), (7, 1.0)))
    line(S, 'oboe', mel(C1), 0, .50, 1); arp(S, 'harp', prog(cC1, 4), RIV, .5, 0, .40, 41, 79); pad(S, 'strings', prog(cC1, 4), 0, 53, 69, 3, .36); bass(S, 'bass', prog(cC1, 4), 0, .38)
    S = Sec(s('library') - .5, s('secret') - .2, 8, 4, 4, .06, .18, dyn=ramp((0, .95), (3, 1.08), (6, 1.05), (8, .8)))
    line(S, 'cello', mel(C2), 0, .66); arp(S, 'guitar', prog(cC2, 4), RIV, .5, 0, .46, 41, 72); pad(S, 'strings', prog(cC2, 4), 0, 57, 74, 3, .40); bass(S, 'bass', prog(cC2, 4), 0, .42); line(S, 'violins', mel('A4:4 | C5:4 | D5:4 | C5:2 G4:2 | G4:4 | F4:2 A4:2 | G4:2 E4:2 | F4:4'), 0, .30)
    # 9  the stair inside the wall, on tiptoe; then the light of the upper floor
    S = Sec(s('secret') - .2, s('living2') - .5, 16, 4, 4, .03, .14, dyn=ramp((0, .84), (8, .9), (12, .98), (15, 1.08), (16, 1.0)))
    bass(S, 'pizz', prog('A | A | D/A | A', 4), 0, .46, ((0, .2, 0), (1.5, .2, 7), (3, .2, 12)), 40); line(S, 'clar', mel('r:2 E4:.5 A4:.5 C#5 | r:4 | r:2 F#4:.5 A4:.5 D5 | r:2 C#5:.5 B4:.5 A4', -12), 0, .50, 1); line(S, 'glock', mel('r:4 | r:2 A5:.5 E5:.5 C#6 | r:4 | r:3 E6'), 0, .22)
    line(S, 'bassoon', mel(D1, -12), 4, .50); bass(S, 'pizz', prog(cD1, 4), 4, .50, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', prog(cD1, 4), ((1, .9), (2.5, .6), (3, .8)), 4, .38); line(S, 'flute', mel('r:4 | r:2 D5:.5 C#5:.5 B4 | r:4 | r:2 A4:.5 B4:.5 C#5 | r:4 | r:2 F#5:.5 E5:.5 D5 | r:4 | r C#5:.5 D5:.5 E5:2'), 4, .36); pad(S, 'strings', prog(cD1, 4), 4, 55, 70, 3, .24)
    P = prog('Bm7 | G | Em7 | A7sus A7', 4); pad(S, 'strings', P, 12, 54, 71, 3, .40); bass(S, 'bass', P, 12, .38); arp(S, 'harp', P, RIV, .5, 12, .36, 40, 79); line(S, 'flute', mel('D5:2 F#5:2 | B4:2 D5:2 | G5:2 E5:2 | D5:2 C#5:2'), 12, .40)
    # 10  the family's own hall: the house theme, strings
    S = Sec(s('living2') - .5, s('mrv') - .4, 12, 3, 4, .06, .14, dyn=ramp((0, .94), (6, 1.06), (9, 1.1), (12, .85)))
    P = prog(cA1, 3) + prog('G | D/F# | E9s A7 | D', 3); line(S, 'violins', mel(A1 + ' | ' + ' | '.join(A2.split('|')[4:])), 0, .56); pad(S, 'low', P, 0, 50, 67, 3, .44); bass(S, 'bass', P, 0, .44); arp(S, 'piano', P, WZ, .5, 0, .30, 38, 74); line(S, 'cello', mel('F#3:3 | A3:3 | F#3:3 | C#4:3 | D4:3 | A3:3 | B3:2 G3:1 | D4:2 C#4:1 | D4:3 | A3:3 | E3:2 A3:1 | F#3:3'), 0, .44)
    # 11  his room and the oak room
    S = Sec(s('mrv') - .4, s('mrsv') - .4, 12, 4, 4, .05, .14, tr=2, dyn=ramp((0, .92), (6, .98), (9, 1.06), (12, .8)))
    P = prog(cC1, 4)[:8] + prog(' | '.join(cC2.split('|')[4:]), 4); N = mel(' | '.join(C1.split('|')[:7]) + ' | E4:2 C4:2 | ' + ' | '.join(C2.split('|')[4:]), 2); P = prog(' | '.join(cC1.split('|')[:7]) + ' | C7 | ' + ' | '.join(cC2.split('|')[4:]), 4)
    line(S, 'cello', N, 0, .60); arp(S, 'guitar', P, RIV, .5, 0, .40, 40, 74); pad(S, 'strings', P, 0, 55, 74, 3, .36); bass(S, 'bass', P, 0, .38); line(S, 'horn', mel('r:4 | r:4 | D4:4 | E4:4 | r:4 | r:4 | F4:4 | E4:2 G4:2 | G4:4 | F4:4 | D4:2 E4:2 | C4:4', 2), 0, .32)
    # 12  her room
    S = Sec(s('mrsv') - .4, s('guests') - .5, 8, 3, 4, .05, .16, tr=3, dyn=.98)
    line(S, 'flute', mel(M1, 3), 0, .54); arp(S, 'harp', prog(cM1, 3), [0, 2, 3, 4, 3, 2], .5, 0, .46, 43, 82); pad(S, 'strings', prog(cM1, 3), 0, 57, 73, 3, .32); bass(S, 'bass', prog(cM1, 3), 0, .30)
    # 13  the guest rooms: the house theme as a quick waltz
    S = Sec(s('guests') - .5, SH['stair']['s'] + .1, 24, 3, 4, .04, .12, tr=3, dyn=ramp((0, .92), (8, .96), (16, 1.02), (23, .86)))
    for k, (T, C, w) in enumerate(((A1, cA1, 'clar'), (AB, cAB, 'violin'), (A2, cA2, 'clar'))):
        P = prog(C, 3); line(S, w, mel(T, 3), 8 * k, .52); bass(S, 'pbass', P, 8 * k, .46, ((0, .5, 0),), 36); chug(S, 'piano', P, ((1, .9), (2, .8)), 8 * k, .34, 55, 72, 3, .5); pad(S, 'strings', P, 8 * k, 57, 73, 3, .26)
    line(S, 'flute', mel('r:3 | r:3 | r:3 | r C6 A5 | r:3 | r:3 | r:3 | C6:3'.replace('C6', 'A5').replace('A5 A5', 'A5 F#5'), 3), 16, .34)
    # 14  the Grand Staircase, step by step upward, and the guests' hall
    S = Sec(SH['stair']['s'] + .1, SH['top']['s'] + .1, 8, 4, 4, .04, .12, tr=3, dyn=ramp((0, .9), (4, 1.08), (6, 1.0), (8, .84)))
    P = prog(cB2, 4); line(S, 'violins', mel(B2, 3), 0, .52); line(S, 'horn', mel('B3:4 | E4:4 | D4:4 | B3:4 | E4:2 G4:2 | D4:4 | G4:2 F#4:2 | G4:4', 3), 0, .40); pad(S, 'low', P, 0, 50, 68, 3, .42); bass(S, 'bass', P, 0, .46)
    arp(S, 'harp', P, [0, 1, 2, 3, 4, 5, 6, 7], .5, 0, .40, 43, 86)
    # 15  the model and the Observatory: waiting for the window
    S = Sec(SH['top']['s'] + .1, LEAVE - .1, 8, 4, 4, .04, .05, dyn=ramp((0, .82), (4, .9), (6, 1.0), (8, 1.25)))
    P = prog('Ab | Bb/Ab | Gm7 | Cm | Fm7 | Ab/Bb | Bb7sus | Bb7', 4); arp(S, 'felt', P, [0, 2, 3, 4, 5, 4, 3, 2], .5, 0, .38, 39, 79); line(S, 'felt', mel('r:2 C5 Eb5 | D5:3 r | r:2 Bb4 D5 | Eb5:3 r | r:2 C5 Eb5 | F5:3 Eb5 | Eb5:2 Bb4:2 | D5:2 F5:2'), 0, .50); pad(S, 'strings', P, 0, 55, 72, 3, .36); bass(S, 'bass', P[2:], 2, .34); roll(S, 7 * 4, 4, 46, .06, .42)
    # 16  over the roofs and the forest: the widest music of the film
    t1 = SH['hallow']['s'] - .2; S = Sec(LEAVE - .1, t1, 20, 4, 4, .05, .22, dyn=ramp((0, 1.08), (2, .98), (8, 1.08), (12, 1.18), (15, 1.05), (18, .9), (20, .68)))
    P = prog(cE1, 4); line(S, 'violins', mel(E1), 0, .60); line(S, 'horn', mel(E1), 0, .52, -1); pad(S, 'low', P, 0, 50, 68, 4, .52); bass(S, 'bass', P, 0, .56); arp(S, 'piano', P, [0, 1, 2, 3, 4, 5, 4, 3], .5, 0, .40, 39, 82); note('timp', S.t(0), S.t(3), 39, .5)
    P = prog(cE2, 4); line(S, 'violins', mel(E2), 8, .66); line(S, 'cello', mel('Eb3:2 G3:2 | F3:2 Bb3:2 | G3:2 C4:2 | Eb4:3 F4 | G4:2 Eb4:2 | C4:2 Ab3:2 | F3:2 Ab3:2 | G3:4'), 8, .54); line(S, 'horn', mel('Bb3:4 | Bb3:2 D4:2 | C4:2 Eb4:2 | Eb4:4 | Bb3:4 | Ab3:2 C4:2 | D4:2 F4:2 | Eb4:4'), 8, .50); pad(S, 'low', P, 8, 50, 70, 4, .56); bass(S, 'bass', P, 8, .60); arp(S, 'piano', P, [0, 1, 2, 3, 4, 5, 6, 5], .5, 8, .42, 39, 84); arp(S, 'harp', P, [None, 3, 4, 5, 6, 7, 6, 5], .5, 8, .34, 39, 88); roll(S, 30, 2, 46, .1, .42); note('timp', S.t(32), S.t(35), 39, .52)
    P = prog('Ab | Eb/G | Fm7 | Eb', 4); line(S, 'flute', mel('C5:2 Eb5 F5 | Eb5:2 Bb4:2 | Ab4:2 C5 Eb5 | Eb5:4'), 16, .44); pad(S, 'strings', P, 16, 55, 72, 3, .42); bass(S, 'bass', P, 16, .40); arp(S, 'harp', P, RIV, .5, 16, .36, 39, 80); line(S, 'cello', mel('C4:4 | Bb3:4 | Ab3:2 C4:2 | G3:4'), 16, .38)
    # 17  Halloween Room, bowling, pool, gymnasium: the light feet again, downstairs
    S = Sec(SH['hallow']['s'] + .1, SH['kitchen']['s'] + .1, 14, 4, 4, .03, .08, tr=-2, dyn=ramp((0, .92), (6, .98), (13, .92)))
    bass(S, 'pizz', prog('A | A/C#', 4), 0, .52, ((0, .2, 0), (1.5, .2, 7), (2.5, .2, 12)), 40); line(S, 'bassoon', mel('A2:.5 r:.5 E3:.5 r:.5 A3 E3 | C#3:.5 r:.5 E3:.5 r:.5 A3:2', -2), 0, .44)
    line(S, 'clar', mel(D1, -2), 2, .54); bass(S, 'pizz', prog(cD1, 4), 2, .56, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', prog(cD1, 4), ((1, .9), (2.5, .5), (3, .8)), 2, .42); line(S, 'marimba', mel('r:4 | r:2 D5:.5 C#5:.5 B4 | r:4 | r:2 E5:.5 D5:.5 C#5 | r:4 | r:2 F#5:.5 E5:.5 D5 | r:4 | A4:.5 B4:.5 C#5:.5 D5:.5 E5 r', -2), 2, .44); pad(S, 'strings', prog(cD1, 4), 2, 53, 68, 3, .24)
    P = prog('D | A/C# | Bm7 E7 | A', 4); line(S, 'flute', mel('F#5 E5:.5 D5:.5 A4:2 | E5 D5:.5 C#5:.5 A4:2 | D5:.5 C#5:.5 B4 G#4 B4 | A4:3 r', -2), 10, .48); bass(S, 'pizz', P, 10, .54, ((0, .2, 0), (2, .2, 7)), 40); chug(S, 'guitar', P, ((1, .9), (3, .8)), 10, .42); pad(S, 'strings', P, 10, 53, 68, 3, .30); line(S, 'clar', mel('A4:4 | A4:4 | F#4:2 G#4:2 | E4:3 r', -2), 10, .34)
    # 18  the kitchens and the laundry: a little dance at work
    S = Sec(SH['kitchen']['s'] + .1, SH['close']['s'] + .1, 24, 2, 4, .02, .12, dyn=ramp((0, .9), (8, .96), (16, 1.02), (23, .85)))
    for k, w in enumerate(('clar', 'violin', 'flute')):
        P = prog(cF1, 2); line(S, w, mel(F1), 8 * k, .52); bass(S, 'pbass', P, 8 * k, .50, ((0, .4, 0), (1, .4, 7)), 36); chug(S, 'guitar', P, ((.667, .7), (1.667, .7), (0, .8), (1, .75)), 8 * k, .42, 52, 69, 3, .3)
        if k: line(S, 'marimba', mel('r:2 | r C5:.333 A4:.333 G4:.334 | r:2 | r E5:.333 D5:.333 C5:.334 | r:2 | r A4:.333 B4:.333 C5:.334 | r:2 | C5:.5 G4:.5 C5'), 8 * k, .38); pad(S, 'strings', P, 8 * k, 55, 69, 3, .24)
    # 19  evening: the house theme once more, the piano, then everybody, softly
    S = Sec(SH['close']['s'] + .2, LEN + 1.6, 12, 3, 4, .07, .34, dyn=ramp((0, .9), (4, .94), (8, 1.08), (10, 1.05), (12, .86)))
    P = prog(cA1, 3); line(S, 'felt', mel(A1), 0, .56); arp(S, 'felt', P, WZ, .5, 0, .30, 38, 74); pad(S, 'strings', P[4:], 4, 54, 69, 3, .34); bass(S, 'bass', P[4:], 4, .34)
    P = prog('G | D/F# | E9s A7 | D', 3); line(S, 'violins', mel(' | '.join(A2.split('|')[4:])), 8, .54); line(S, 'felt', mel(' | '.join(A2.split('|')[4:])), 8, .42, 1); arp(S, 'piano', P, WZ, .5, 8, .30, 38, 76); pad(S, 'low', P, 8, 50, 67, 3, .44); bass(S, 'bass', P, 8, .44); line(S, 'horn', mel('G4:3 | F#4:3 | B3:2 C#4:1 | F#4:3'), 8, .36)
    a = LEN + 1.6; [note(i, a + d, END - .8, p, v) for i, p, v, d in (('strings', 62, .34, 0), ('strings', 66, .32, 0), ('strings', 69, .32, 0), ('violins', 74, .28, .05), ('bass', 38, .34, 0), ('felt', 50, .36, .02), ('felt', 57, .32, .14), ('felt', 62, .32, .26), ('felt', 66, .32, .38), ('felt', 74, .36, .52), ('harp', 81, .26, .8), ('glock', 86, .14, 1.0))]
    for i in ('strings', 'violins', 'bass'): CC[i].append((a, END - .8, 1.0, .35))

def render(i):
    """one instrument on its own, with the breath of its held notes"""
    pre, lvl, send, pan, lp, kind = I[i]; y = np.zeros((int(END * SR) + SR * 4, 2), np.float32)
    if not EV[i]: return y
    syn = tinysoundfont.Synth(gain=0, samplerate=SR); sid = syn.sfload(SF2); syn.program_select(0, sid, 0, pre); ev = [(t, 0 if not on else 2, p, v) for t, on, p, v in EV[i]]
    if kind != 'p' and CC[i]:   # breath: every 24 ms, the last written value counts
        g = np.arange(0, END, .024); val = np.full(len(g), .9)
        for t0, t1, a, b in sorted(CC[i], key=lambda q: q[0]): k0, k1 = int(t0 / .024), min(len(g), int(t1 / .024) + 1); val[k0:k1] = np.interp(g[k0:k1], [t0, max(t1, t0 + .01)], [a, b])
        val = np.convolve(np.pad(val, 3, 'edge'), np.ones(7) / 7, 'valid'); cc = np.clip(val * 118, 1, 127).astype(int); last = -1
        for t, c in zip(g, cc):
            if c != last: ev.append((float(t), 1, int(c), 0)); last = c
    ev.sort(key=lambda q: (q[0], q[1])); pos = 0
    def upto(n):
        nonlocal pos
        while pos < n: k = min(n - pos, 48000); y[pos:pos + k] = np.frombuffer(syn.generate(k), dtype=np.float32).reshape(-1, 2); pos += k
    for t, k, a, b in ev:
        n = min(len(y), int(t * SR)); upto(n)
        if k == 0: syn.noteoff(0, a)
        elif k == 1: syn.control_change(0, 11, a)
        else: syn.noteon(0, a, int(max(1, min(127, b * 127))))
    upto(len(y)); return y

def hall():
    """a warm stone-and-wood hall: early echoes, then 2.3 s of dying sound, darker as it goes"""
    n = int(2.9 * SR); t = np.arange(n) / SR; r = np.random.default_rng(5); out = []
    for c in range(2):
        x = r.standard_normal(n); lo = sosfilt(butter(2, 1500, fs=SR, output='sos'), x); mid = sosfilt(butter(2, [1500, 5200], 'band', fs=SR, output='sos'), x)
        y = (lo * np.exp(-t * 6.91 / 2.4) * 1.5 + mid * np.exp(-t * 6.91 / 1.5)) * np.clip((t - .014) / .03, 0, 1)
        for k in range(9): d = int((.011 + .009 * k + .004 * r.random()) * SR); y[d] += (.9 - .07 * k) * (1 if r.random() < .5 else -1) * 7
        y = sosfilt(butter(1, 140, 'high', fs=SR, output='sos'), y); out.append(y / np.sqrt(np.sum(y * y)))
    return np.stack(out, 1)

def check():
    """what an ear would catch at once: two held notes a half step (or an octave and a half step) apart, and notes outside an instrument's range"""
    N = []; RG = dict(violin=(55, 96), viola=(48, 84), cello=(36, 76), flute=(60, 93), clar=(50, 86), oboe=(58, 88), bassoon=(34, 70), horn=(41, 75), violins=(55, 93), guitar=(40, 79), harp=(24, 100), pizz=(36, 84), glock=(72, 108), marimba=(45, 96), bass=(28, 60), pbass=(28, 60))
    for i in EV:
        on = {}
        for t, k, p, v in sorted(EV[i]):
            if k: on.setdefault(p, []).append((t, v))
            elif on.get(p): t0, v0 = on[p].pop(0); N.append((t0, t, p, i, v0))
    N.sort(); bad = []
    for a in range(len(N)):
        for b in range(a + 1, len(N)):
            if N[b][0] > N[a][1]: break
            d = abs(N[a][2] - N[b][2]); o = min(N[a][1], N[b][1]) - N[b][0]
            if d in (1, 13) and o > .45 and not (I[N[a][3]][5] == 'p' and I[N[b][3]][5] == 'p'): bad.append((round(o, 2), round(N[b][0], 1), N[a][3], N[a][2], N[b][3], N[b][2]))
    for q in SECS: print(f'   {q[0]:6.1f} to {q[1]:6.1f} s  {q[2]:2d} bars of {q[3]}  {q[4]:5.0f} beats a minute')
    print(len(N), 'notes;', len(bad), 'half steps held together'); [print('  ', *q) for q in sorted(bad, key=lambda q: q[1])]
    for i, (lo, hi) in RG.items():
        q = [(round(n[0], 1), n[2]) for n in N if n[3] == i and not lo <= n[2] <= hi]
        if q: print('   out of range:', i, q[:8])

def main():
    if '--check' in sys.argv: build(); check(); sys.exit()
    T0 = time.time(); build(); n = int(END * SR) + SR * 4; dry = np.zeros((n, 2)); wet = np.zeros((n, 2))
    for i in I:
        y = render(i).astype(np.float64)
        if not np.any(y): continue
        pre, lvl, send, pan, lp, kind = I[i]; y = sosfilt(butter(1, lp, fs=SR, output='sos'), y, axis=0); y = sosfilt(butter(2, 32 if i in ('bass', 'pbass', 'timp', 'piano', 'felt') else 90, 'high', fs=SR, output='sos'), y, axis=0)
        w = SR // 2; r = np.sqrt((y[:len(y) // w * w].reshape(-1, w, 2) ** 2).mean((1, 2))); r = r[r > r.max() * .02]; g = 10 ** (lvl / 20) / np.percentile(r, 72); m = y.mean(1); wd = .55
        L, R = m * (1 - wd) + y[:, 0] * wd, m * (1 - wd) + y[:, 1] * wd; a = (pan + 1) * math.pi / 4; y = np.stack([L * math.cos(a), R * math.sin(a)], 1) * math.sqrt(2) * g; dry += y; wet += y * send
        print(f'{i:9s} {len(EV[i]) // 2:5d} notes  {20 * math.log10(np.abs(y).max() + 1e-9):6.1f} dB peak', flush=True)
    h = hall(); wet = np.stack([fftconvolve(wet[:, c], h[:, c])[:n] for c in (0, 1)], 1); y = dry * .86 + wet * 1.25; t = np.arange(n) / SR
    y *= np.clip((END - t) / 2.4, 0, 1)[:, None] ** 1.2; y = y[:int(END * SR)]; pk = np.abs(y).max(); y *= .8 / pk
    sf.write(ROOT + FO + '/music.wav', y.astype(np.float32), SR, subtype='FLOAT'); w = SR; r = 20 * np.log10(np.sqrt((y[:len(y) // w * w].reshape(-1, w, 2) ** 2).mean((1, 2))) + 1e-9)
    print(f'{len(y) / SR:.1f} s, peak before levelling {20 * math.log10(pk):.1f} dB, one second in the middle {np.median(r):.1f} dB, loudest {r.max():.1f} dB at {r.argmax()} s; {time.time() - T0:.0f} s of work')

if __name__ == '__main__': main()
