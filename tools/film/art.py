# art.py [name ...] : the pictures that are drawn with code, drawn again for the film with more points: carpets with knots of 4 mm, Halloween Room murals with 420 points to the metre. they go into out/film/art, assets.py prefers them there
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); OUT = 'out/film/art'; os.makedirs(OUT, exist_ok=True)
# widest use on the way of the camera in metres, points across and knots across as drawn for the browser
RUG = dict(farah=(4.7, 1400, 700), herati=(4.7, 1400, 700), kerman=(5.2, 800, 320), heriz=(5.2, 800, 260), run_navy=(1.8, 400, 170), run_red=(1.8, 400, 170), navy=(3.0, 800, 320), caucas=(2.4, 660, 190), bokhara=(4.6, 800, 300), clred=(3.0, 1400, 700), savonn=(2.4, 1040, 520), louis15=(4.8, 1040, 520), bijar=(5.0, 1400, 700), paisl=(4.9, 1470, 742), pale=(3.5, 1040, 520), smyrna=(5.7, 840, 340), ziegler=(3.3, 800, 330), ushak=(5.8, 800, 330), tabriz=(4.0, 800, 320), smoking=(1.92, 700, 264))
def one(n):
    t = time.time(); e = dict(os.environ)
    if n in RUG: w, px, kn = RUG[n]; k = max(1, 540 * w / px); e |= dict(RUGOUT=OUT, RUGK=f'{k:.3f}', RUGN=f'{max(1, min(w / .004 / kn, k * px / kn / 2)):.3f}'); a = ['src/tex/rugs.py', n]
    else: e |= dict(MUPX='420', MUOUT=OUT); a = ['src/tex/murals.py', n]
    r = subprocess.run([sys.executable, *a], env=e, capture_output=True, text=True); return f'{n}: {r.stdout.strip()} {r.stderr.strip()[-300:]} {time.time() - t:.0f} s'
MU = 'houses hills palace soldiers pines sunbat witch lady cloak tent crone vines flank'.split()
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, sys.argv[1:] or [*RUG, *MU]): print(r, flush=True)
