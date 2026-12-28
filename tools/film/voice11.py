"""voice11.py NAME VOICE_ID [id …] : records the narration of film/script.mjs with an ElevenLabs voice (model eleven_v4) into out/film/voice_NAME
and puts it where the film takes its voice from (out/film/voice/ID.wav, lines.json). Without a voice id it only puts a recording already made in place.
Needs an account of your own: the key comes from the environment variable ELEVENLABS_API_KEY and is never printed. About 0.44 credits a character, 2,800 for the whole script.
Run it with a Python that has numpy and soundfile; ffmpeg has to be installed."""
import sys, os, json, base64, subprocess, urllib.request, concurrent.futures as cf
from pathlib import Path
import numpy as np, soundfile as sf

R = Path(__file__).resolve().parents[2]; name = sys.argv[1]; vid = sys.argv[2] if len(sys.argv) > 2 else ''; only = set(sys.argv[3:]); D = R / f'out/film/voice_{name}'; V = R / 'out/film/voice'; SR = 48000
API = os.environ.get('ELEVENLABS_URL', 'https://api.elevenlabs.io')
IPA = {'Olmsted': '/ˈoʊmstɛd/', 'Pisgah': '/ˈpɪzɡə/'}   # names the voice would have to guess
L = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import {lines} from '" + str(R / 'film/script.mjs') + "'; console.log(JSON.stringify(lines))"]))
T = R / 'out/film/timeline.json'; order = [l['id'] for l in json.loads(T.read_text())['lines']] if T.exists() else []; seq = [i for i in order if i in L] + [i for i in L if i not in order]

def spoken(i):
    s = L[i]['say']
    for a, b in IPA.items(): s = s.replace(a, b)
    return s

def call(k):  # one line, sent with its neighbours so that the reading flows
    body = {'text': spoken(seq[k]), 'model_id': 'eleven_v4', 'seed': 7, 'previous_text': ' '.join(map(spoken, seq[max(0, k - 2):k])), 'next_text': ' '.join(map(spoken, seq[k + 1:k + 2]))}
    q = urllib.request.Request(f'{API}/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_192', data=json.dumps({a: b for a, b in body.items() if b}).encode(), headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(q, timeout=180) as r: return seq[k], json.loads(r.read()), r.headers.get('character-cost') or 0

def words(al, text):  # times of the characters -> times of the words, in the spelling of the script
    W, cur = [], None
    for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c.isspace(): cur = None; continue
        if cur is None: cur = ['', s, e]; W.append(cur)
        cur[0] += c; cur[2] = e
    ok = lambda t: any(c.isalnum() for c in t); W = [w for w in W if ok(w[0])]; show = [t for t in text.split() if ok(t)]
    if len(W) != len(show): raise SystemExit(f'{len(show)} words in the script, {len(W)} spoken: {text}')
    return [{'text': t, 'type': 'word', 'start': w[1], 'end': w[2]} for t, w in zip(show, W)]

def loud(y, db):  # is there sound? one value for every 10 ms
    h = SR // 100; n = len(y) // h; return 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)) > db

def bounds(y, w0, w1):  # first and last sample of speech; clicks and breaths that stand apart from it by a quarter of a second are left out
    on = np.flatnonzero(loud(y, -45))
    if not len(on): return 0, len(y)
    G = [[g[0], g[-1] + 1] for g in np.split(on, np.flatnonzero(np.diff(on) > 25) + 1)]; h = SR // 100
    G = [g for g in G if g[1] - g[0] >= 6 and (g[1] - g[0] >= 12 or (g[1] / 100 > w0 and g[0] / 100 < w1))] or G; return G[0][0] * h, G[-1][1] * h

def snap(W, y):  # the last word often comes back with a start at or after the end of the recording
    on = np.flatnonzero(loud(y, -40)); end = (on[-1] + 1) / 100 if len(on) else len(y) / SR; w = W[-1]; w['end'] = round(min(w['end'], end + .02), 3)
    if w['start'] > w['end'] - .12: w['start'] = round(max(W[-2]['end'] if len(W) > 1 else 0, w['end'] - .04 * max(4, len(w['text'])) - .1), 3)

if vid:
    D.mkdir(parents=True, exist_ok=True); cost = 0
    with cf.ThreadPoolExecutor(4) as pool:
        for i, d, c in pool.map(call, [k for k, i in enumerate(seq) if not only or i in only]):
            (D / f'{i}.mp3').write_bytes(base64.b64decode(d['audio_base64'])); y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / f'{i}.mp3'), '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout, np.float32)
            W = words(d.get('alignment') or d['normalized_alignment'], L[i]['say']); a, b = bounds(y, W[0]['start'], W[-1]['end']); a, b = max(0, a - int(.04 * SR)), min(len(y), b + int(.12 * SR)); y = y[a:b]
            for w in W: w['start'], w['end'] = round(max(0, w['start'] - a / SR), 3), round(min(len(y) / SR, w['end'] - a / SR), 3)
            snap(W, y); sf.write(D / f'{i}.wav', y, SR, subtype='FLOAT'); (D / f'{i}.json').write_text(json.dumps({'text': L[i]['say'], 'dur': round(len(y) / SR, 3), 'words': W})); cost += int(c); print(f'{i:10} {len(y) / SR:6.2f} s {len(W):3} words')
    print('credits', cost)

V.mkdir(parents=True, exist_ok=True); out = {}
for i in seq:
    j = json.loads((D / f'{i}.json').read_text()); x, sr = sf.read(D / f'{i}.wav'); sf.write(V / f'{i}.wav', x, sr, subtype='PCM_16'); out[i] = dict(dur=round(len(x) / sr, 3), words=[[w['text'], w['start'], w['end']] for w in j['words']], voice=name)
(V / 'lines.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out), 'lines,', round(sum(v['dur'] for v in out.values()), 1), 's')
