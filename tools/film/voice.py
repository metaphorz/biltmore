"""voice.py [id …] : records the narration of film/script.mjs with the offline Kokoro voice 'Heart' and keeps word timings.
Run it with a Python that has kokoro, torch and soundfile. The model comes from Hugging Face by itself, or from the folder named in KOKORO (model/, voices/). Writes out/film/voice/ID.wav (24 kHz) and lines.json { id: { dur, words, phon } }"""
import sys, os, json, subprocess, warnings
from pathlib import Path
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, torch
from kokoro import KModel, KPipeline
HERE = Path(__file__).resolve().parents[2]; SRC = os.environ.get('FILMDIR', 'film'); OUT = HERE / os.environ.get('FILMOUT', 'out/film') / 'voice'; OUT.mkdir(parents=True, exist_ok=True)
K = os.environ.get('KOKORO'); SPEED = .92; PAD = .06
SAY = json.load(open(HERE / SRC / 'say.json')) if (HERE / SRC / 'say.json').exists() else {}
L = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import {lines} from '" + str(HERE / SRC / 'script.mjs') + "'; console.log(JSON.stringify(lines))"]))
model = (KModel(repo_id='hexgrad/Kokoro-82M', config=K + '/model/config.json', model=K + '/model/kokoro-v1_0.pth') if K else KModel(repo_id='hexgrad/Kokoro-82M')).eval()
pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M', model=model); voice = K + '/voices/af_heart.pt' if K else 'af_heart'
F = OUT / 'lines.json'; R = json.load(open(F)) if F.exists() else {}; R = {k: v for k, v in R.items() if k in L}
for i, l in L.items():
    if sys.argv[1:] and i not in sys.argv[1:]: continue
    text = l['say']
    for a, b in SAY.items(): text = text.replace(a, f'[{a}](/{b}/)')
    torch.manual_seed(0); au, words, ph, t0 = [], [], [], 0.
    for r in pipe(text, voice=voice, speed=l.get('speed', SPEED)):
        x = np.asarray(r.audio, np.float32); ph.append(r.phonemes)
        for k in r.tokens or []:
            if k.start_ts is None or not any(c.isalnum() for c in k.text): continue
            words.append([k.text, round(t0 + k.start_ts, 3), round(t0 + (k.end_ts or k.start_ts), 3)])
        au.append(x); t0 += len(x) / 24000
    x = np.concatenate(au); e = np.sqrt(np.convolve(x * x, np.ones(480) / 480, 'same')); on = np.nonzero(e > .004)[0]; a, b = max(0, on[0] - int(PAD * 24000)), min(len(x), on[-1] + int(PAD * 24000 * 2)); x = x[a:b]
    n = 240; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); sf.write(OUT / f'{i}.wav', x, 24000, subtype='PCM_16')
    R[i] = dict(dur=round(len(x) / 24000, 3), words=[[w, round(p - a / 24000, 3), round(q - a / 24000, 3)] for w, p, q in words], phon=' '.join(ph)); print(f"{i:10} {R[i]['dur']:6.2f} s {len(words):3} words  {R[i]['phon']}")
json.dump(R, open(F, 'w')); print('all', round(sum(v['dur'] for v in R.values()), 1), 's')
