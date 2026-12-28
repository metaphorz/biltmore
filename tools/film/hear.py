"""hear.py : has the recorded narration written down by Whisper and shows the words that differ from the script"""
import json, os, subprocess, re, difflib
from pathlib import Path
R = Path(__file__).resolve().parents[2]; V = R / 'out/film/voice'; C = V / 'chk'; C.mkdir(exist_ok=True)
L = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import {lines} from '" + str(R / 'film/script.mjs') + "'; console.log(JSON.stringify(lines))"]))
W = os.environ.get('WHISPER') or R / 'ref/ggml-small.en.bin'   # the model for whisper.cpp
N = lambda t: re.sub(r"[^a-z0-9' ]", ' ', t.lower().replace('-', ' ')).split()
ids = list(L)
for i in ids: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V / f'{i}.wav', '-ar', '16000', '-ac', '1', C / f'{i}.wav'], check=True)
args = [x for i in ids for x in ('-f', str(C / f'{i}.wav'))]
subprocess.run(['whisper-cli', '-m', W, '-t', '6', '-nt', '-np', '-otxt', *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
bad = 0
for i in ids:
    a, b = N(L[i].get('sub', L[i]['say'])), N((C / f'{i}.wav.txt').read_text())
    d = [(' '.join(a[p:q]), ' '.join(b[r:s])) for t, p, q, r, s in difflib.SequenceMatcher(None, a, b).get_opcodes() if t != 'equal']
    if d: bad += 1; print(f'{i:10}', ' | '.join(f'{x or "-"} > {y or "-"}' for x, y in d))
print(len(ids), 'lines,', bad, 'with differences')
