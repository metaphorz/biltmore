# The film: a narrated walk through the house

Everything in it is made here: the house by `build.mjs`, the light by `bake/main.swift`, the pictures by the film renderer (`bake/film.swift`, `bake/film.metal`, path-traced light with memory, no denoiser), the voice by ElevenLabs (Frederick Surrey, a synthetic British voice), the music by `tools/film/score.py` (instruments of MuseScore General), the captions by `tools/film/caps.py`.

## The finished film (December 28, 2026)
`out/film/finished/biltmore_4k.mp4`: 3840 x 2160, 30 pictures a second, HEVC 10 bit at 52 Mbit/s, 698.6 s, 4.5 GB, stereo at -16 LUFS (peak -1.5 dB), 35 chapters, English subtitles that can be switched on. `biltmore_1080p.mp4` is the small copy (1.2 GB), `biltmore_part1.mp4` to `biltmore_part4.mp4` are for a phone (each under 30 MiB). Filmed from December 27, 18:21, to December 28, 11:05, 183 pieces, eight exchanges of the house on the way; the last one (arched windows of the tower) took the roofs from frame 1,680 on.
**The film shows the house as it stood on those two days.** Since then doors have got other numbers (a refrigerator door moved) and many rooms have been rebuilt, so a film of today's house needs a full run of its own.

## The film's own copy of the house: `out/fm`
`./tools/film/film.sh [RAYS] [-q]` builds the house with `FILM=1` (finer pieces, more trees, woods on the hills: `tools/film/forest.py`, `src/kit/woods.js`), links the finished light files from `out/all/bake` and lights only the zones that differ. **Never light into `out/fm/bake` by hand while the file there is a link.**
After a tiny shift everywhere (such as 12 mm at every door case) put `STALE=1` before it: only rooms whose light no longer fits are lit again. After any change to the house: `./tools/film/refresh.sh "" 384` (brings `out/all` up to date and lights only what changed, found by `tools/film/diff.mjs`), then `./tools/film/film.sh 256`, then `node tools/film/path.mjs -q`.
Compile the renderer: `swiftc -O bake/main.swift bake/film.swift -o out/filmbin` (both files together; the same for `out/bakebin`). `film.metal` is read at run time and needs no compiling. Its lines are long: comments inside a line must be `/* */`.
Textures for the film are 1024 px: `TEXN=1024 TEXOUT=out/tex1k .venv/bin/python src/tex/make.py [layers…]`; `node tools/film/mats.mjs` and `tools/film/assets.py` pack materials, textures and pictures into `out/film/*.raw`.

### Exchanging the house while the film is being made (done eight times on December 27 and 28, 2026)
The film stops after any piece (`touch out/film/STOP`) and goes on with another house, if rooms already filmed look the same. A branch of its own holds the sources of the house as in the finished pieces plus the change; it is never merged, its commits are carried over one by one.
1. `PICS=out/fm FILM=1 OUT=out/fm2 node --max-old-space-size=6000 build.mjs all` (`PICS`: pictures keep the numbers of that build; this switch existed only on that branch); `node tools/film/diff.mjs out/fm/scene out/fm2/scene` lists zones that differ. Doors, pictures and materials must keep their numbers.
2. Finished light is linked from `out/fm/bake` into `out/fm2/bake` for every zone whose light map and mesh still fit; `OUT=out/fm2 ./out/bakebin light ZONES 384`, then `ao`; `node tools/film/mats.mjs` if the list of materials grew.
3. `OUT=out/fm2 CAMS=out/film/cam_new/ node tools/film/path.mjs -q` writes the cameras beside those in use; only frames that see the changed room take their exposure (columns 7 and up) from there, so that nothing jumps.
4. Exchange the folders, stills with `shoot.mjs look TAKE at=SECONDS`, move pieces that show the old room aside, start again.
`tools/film/exchange.sh` does 1 to 3 in one go. `TEX="layer layer"` in front writes new or redrawn cloths and stones into the packed textures (`addtex.py`), `AGAIN=rug_a,rug_b` writes redrawn pictures of the same size over their old places (`addpics.py again=`). `camjoin.py` (first without, then with `write`) takes over the exposure of all frames still to come, and with `path=walk:9600:120` also a changed route: from frame 9600 on, gliding from the old to the new one within 120 frames. It refuses when the frames are filmed already or when the two routes lie too far apart at the joint.
The sequence of the door leaves must stay the same (the film opens doors by number); library number and room of a leaf may change.
`zsh tools/film/sheetcpu.sh CAM.f32 DIR ZONES OUT.jpg FRAMES W H` draws a camera path without the graphics chip while the film runs.

## Sources
- `film/walks.mjs`: 13 takes as lists of camera keys `[x, y, z, lookx, looky, lookz, {s, k, f, say, turn}]`. `s` = weight of the time up to that key (larger is slower), `k` = exposure, `f` = field of view (vertical degrees), `say: [line, seconds]` ties a spoken line to a place, `on: ['word', seconds]` puts the camera at this key when that word of the line is spoken (the whole word, its first place in the line). `walk.doors = [door, key, seconds later, seconds it takes, how far]` (−1 takes the leaf away), `hide` = furniture taken away near a point.
- `film/script.mjs`: the 40 spoken lines (`say` is spelled for the voice, `sub` for the reader). `film/say.json`: pronunciations.

## From sources to film
1. `ELEVENLABS_API_KEY=... python tools/film/voice11.py NAME VOICE_ID [ids]` records the script with an ElevenLabs voice (about 2,800 credits for everything) into `out/film/voice_NAME` and puts it in place as `out/film/voice`. Without a voice id it only puts a recording that exists in place. A first call with a library voice that is new to the account can answer 409: call again, one line at a time. `tools/film/voice.py` records the script with the free voice Kokoro instead. Then `tools/film/voicecheck.py` (levels, pace, pauses) and `.venv/bin/python tools/film/hear.py` (whisper.cpp reads it back; `WHISPER` names the model file).
2. `node tools/film/path.mjs [-q]` turns the keys into cameras for every frame (`out/film/cam`), with exposure from `tools/film/meter.mjs`. It warns (`!!`) where the time between two words is much too short for the way between their keys. `node tools/film/words.mjs OUTDIR [only=line,line]` makes a still for the moment each important word is spoken: after every new recording or new key, look at all of them. Keep turns under about 23° a second.
3. `node tools/film/edit.mjs` puts the takes in order (`timeline.json`, `film.srt`), `.venv/bin/python tools/film/caps.py` draws the captions.
4. `python tools/film/score.py` (add `--check` for the harmony report) writes `music.wav`, `tools/film/mix.py` the finished `sound.wav`. They need numpy, scipy, soundfile and tinysoundfont, and the free instruments `MuseScore_General.sf2` in `ref/` or named in `SF2`. Both follow `timeline.json`: run them again after every change to it.
5. `node tools/film/shoot.mjs hd` films in 1920 x 1080, `node tools/film/shoot.mjs final` in 3840 x 2160, in parts of 120 frames. Finished parts are kept; start again and it goes on where it stopped. A file `out/film/PAUSE` holds the work until it is removed; a file `out/film/STOP` ends it after the part in hand (up to 90 s; remove it before the next start). Never start two at once: `ps ax -o pid,command | grep "filmbin film"`.
6. `node tools/film/cut.mjs out/film/final out/film/biltmore_4k.mp4` joins parts, dissolves, captions, credits, sound, subtitles and chapters (`w=1920 rate=14M` for the small one).
   With `force=1` missing takes become black, so that the cut can be tried while the film is still being made (`from=0 to=4` for a few seconds).
7. `zsh tools/film/finish.sh` does everything that follows the filming: checks all parts, cuts the 4K film (8 minutes), makes the 1080p copy, four small parts for a phone (`phone.sh`, each under 30 MiB, cut in pauses between spoken lines found by `parts.py`) and measures the sound. Results in `out/film/finished`.
8. `zsh tools/film/web.sh` makes the copies for the film's own page out of the finished 4K film: 1080p in HEVC, 720p in H.264 for browsers without it, both below the 100 MiB that GitHub allows for one file. `tools/site.mjs` puts them on the public page as `film.html`, with the subtitles and a list of the rooms from the chapters. Without these copies the page is built without the film. The film files are not part of the repository. `DIST=out/all/site node tools/play.mjs tools/tests/film.mjs out/play/film [phone]` uses the page like a visitor.
9. `zsh tools/film/guard.sh [GB=2.5] [MB=7000]` stands by while the machine films: too little disk pauses the work, too much memory ends it after the piece.

## Light in the film
Camera records carry daylight, lamplight and night. Day takes: sun azimuth 118°, elevation 38°. The last take is evening (`DUSK` in `walks.mjs`; the renderer's evening mode is on when night lies between .1 and .5: lit windows, glowing sky in the west). The sky with clouds is made once per setting and kept as `out/film/sky_*.raw`.
Per frame: light at every pixel with memory of earlier frames (`flight`), smoothing (`lsmooth`), camera rays with motion blur and depth of field (`fcam`), glow, tone curve and grain (`ptex … ptone`). `rest`, `first`, `sppLow` save work where the picture hardly changes.

Exposure for each room stands in the LOOK table of `tools/film/meter.mjs`; paths must be made again (`path.mjs -q`) after a change, and finished film parts then no longer fit.

### Brightness: the same rule in the film and in the browser
- Outside: `.50 / sqrt(l)` in the film, `.355 / sqrt(l)` in the browser. Inside: `min(10, .52 / l^.94 * ev * LOOK)` in the film, `min(10, .47 / l^.94 * ev)` in the browser. `l` = exp(.35 ln(light at the eye) + .65 ln(mean of the room)).
- Light at the eye comes from the probes in `bake/ZONE.bin`. A probe next to a flame is many times brighter than its neighbours and made the picture sink when one walked by: `tools/calm.mjs` brings every probe down to 2.5 times the median of its six neighbours. Film (`meter.mjs`) and browser (`pack.mjs`) both use it.
- `pack.mjs`, table `SEE`: a factor for rooms whose look depends on what one sees from the door (a dark room seen from a bright hall). Compared with the film at 48 identical cameras.

## Furniture and cloth for the film
- `FILM=1` makes every library piece finer (`g.fine`, `nn(film, browser)` in the kit files). Browser versions of the newest pieces are lighter on purpose.
- Colours in the film: `tools/film/mats.mjs`, one line per material `[colour, roughness, relief, mirror, sheen, metal]`; 0 keeps the value of `src/kit/mats.js`.
- Slots of a library piece are `[material, tint]`. A name is turned into its number by `H.put`; pictures (`K.pic(...).mat`, 0x8000 + number) work in slots and in the mesh. In the film a picture's colour replaces the material's colour, so white grounds need a cream tint.
- uv of patterned cloths are metres (`UVY` corrects patterns that are not square), uv of pictures are 0 to 1 with v = 0 at the bottom.
- Library keys are global: a key that exists returns the old piece without a word. The build prints pieces with too few materials: often such a collision.
- Library pieces are drawn from both sides, rooms only from inside. Normals must still be right: `node tools/film/normals.mjs MODULE [regex]`; a whole part turned inside out (normals and winding both wrong, black in the browser) is found by `node tools/inout.mjs` (see "Looking and checking").
- Floors: style option `frot` (radians) turns the pattern. Doors: leaf styles `lin`, `lin2` (linenfold), `dia` (strapwork, iron lock). Curtains: `braid`, `tie: 0`, `vtrim: 0`.
- Rooms with their own files: `src/rooms/r2_oak.js`, `r2_damask.js`, `r2_tyrol.js`, kit files `plaster`, `bftable`, `bfchair`, `violet`, `libset`, `livhall`, `muses`, `tuft`, `claudebed`, `claudedoor`, `oakset`, `oakwood`, `oakwares`, `mvbed`, `mvwares`, `tape`, `faience`, `tyrol`, `damaskset`.

## Doors
`src/kit/lining.js` lines every door opening after photograph 158: boards 12 mm proud from the shut leaf to the far wall face, in the colour of the casing behind the door (their edge is the stop), and a strip in the rebate in the colour of the room the leaf opens into. Two library meshes for the whole house, stretched by their matrices. Openings with their own `jamb` colour get it with `lining: 1`. `fit.js` hangs the leaves on butt hinges. Casings reach in to the edge of the opening (`caseOn` in `finish.js`).
One face of a leaf can be carved by a function: `LEAF.name = (g, w, h, side)` (`fit.js`; the Louis XV Room registers its rococo doors there). `cuts(H)` of a room sets `H.opStyle[id] = {style, styleB, mat, matB, into, open}`: `style` is the face towards the room the leaf hangs in, `styleB` the other one, `into` the side it opens to.

## Pictures for 4K
- `tools/film/need.py` works out how many points every picture needs at its closest view in the frame (walls in between are not looked at) and names that moment. `assets.py out/fm` uses it: pictures the camera never comes near are made smaller, those it comes close to are enlarged by `crisp.py` (Lanczos, then points at strong contours are drawn away from the contour once; more of it breaks faces into patches).
- What is drawn by code is drawn again for the film: `.venv/bin/python tools/film/art.py [names]` puts carpets (knots of 4 mm, one colour a knot) and the murals (420 points to the metre) into `out/film/art`, where `assets.py` prefers them. Run it again after a change to `src/tex/rugs.py` or `murals.py`.
- Carpets the camera sees up close have a film size of their own in `out/film/art/rug_NAME.webp`: `RUGOUT=out/film/art RUGK=.. RUGN=.. .venv/bin/python src/tex/rugs.py NAME` (`RUGK` points, `RUGN` knots). For the film carpets are toned down (colour x .80, brightness x .74), except those whose name contains `savonn` or `louis15`.
- `node tools/film/rugs.mjs [DIR]` finds carpets of one room lying over each other at the same height; `rug()` in `decor.js` lays the later one on top by itself.
- Bent rods and pipes become curves in the film copy (`bendy` in `geo.js`).

## Memory
The goal is less than 6 GB on this 16 GB machine. At 3840 x 2160 the renderer needed 6.5 GB; it lets go of what only the preparation needs (first corner list, long normals), keeps normals in 4 bytes (`nq` in `kernels.metal`), light coordinates only for rooms, and pictures as ASTC (`small()` in `film.swift`; `"plain": 1` in a job switches that off for comparison). Textures stored with `compressionType = .lossy` once gave a magenta ceiling: not used. Look at every finished part for wrong colours all the same: `tools/film/watch.py`.

## Patterns and measures out of photographs
Fit a camera or a homography to things of known size, straighten, average with the mirror image, sort into colours, clean. Scripts and results: `tools/trace/README.md`. The mitre of a cornice in a corner gives its profile; a grid of tiles gives a true top view of the floor. Round things seen from the side look narrow: check that a circle stays a circle. Smooth a raw photograph before sharpening contours.

## Looking and checking
- `FILM=1 node tools/film/part.mjs OUT.ppm MODULE EXPORT view=ay,ax box=x0,y0,x1,y1` one piece; `node tools/film/peek.mjs DIR OUT.ppm zones "eye=px,py,h look=px,py,h fov=60"` a whole room without the graphics chip (door leaves missing, pictures as plain colours); `.venv/bin/python tools/film/grab.py OUT.jpg out/film/hd COLS WIDTH walk:1460 …` frames out of finished parts; `node tools/film/diff.mjs A B` which rooms differ.
- `node tools/film/review.mjs OUT [every=6.5] [shot:frame,frame …]` stills along the film; `tools/film/at.mjs` stills from anywhere; `shoot.mjs sheet` contact sheets; `tools/film/luma.py` brightness; `tools/film/quads.py` the finest noise.
- `node tools/film/pick.mjs SHOT FRAME x,y` says what is at a pixel; `tools/film/tosun.mjs` whether a place sees the sun.
- `node tools/film/poke.mjs [shots] [step=12] [kind=1,2,3] [pw=960]` looks along the whole film (about 30 s). Kinds 1 and 3: surfaces standing a hair in front of each other. Kind 2: the back of a wall seen through a gap; it follows the ray to what is visible behind and lists only places where that is more than 12 cm behind. Harmless hits that stay: ceiling ornaments of the Breakfast Room and Oak Sitting Room, the architect's model, doors standing in their frames, window walls near Mrs. Vanderbilt's rooms.
- `node tools/inout.mjs [DIR=out/all] [regex] [sheets=1] [json=FILE] [top=N] [show=N]` (chip not used; all pieces about 3.5 min, `module=src/kit/FILE.js`: only the pieces of one file, fresh from the source, seconds) finds furniture parts that face inwards: it compares how open the surroundings are on both sides of every surface, and for closed bodies the winding number and the sign of the volume. The film draws both sides and hides such errors, the browser shows them black. Not errors: panels covered by a door, bed linen under its cover, leaves.
- `node tools/film/pierce.mjs [DIR]` finds furniture and leaves that stick through a tapestry or print. `node tools/film/fronds.mjs [DIR] [points]` finds plants whose leaves pass through a lamp, chair or curtain beside them (greenery of the Winter Garden and a plant in its own pot are meant to). Plants bend back at the walls of their room by themselves (`lean` in `decor.js`, called by `q.pot`); `by: [[px, py, radius]]` names a neighbour to keep clear of.
- `node tools/film/poke.mjs kind=4 pw=3840 step=60 [dark=.002]` (about 75 s for the whole film) finds slits of one pixel through which one sees a place that no light reaches: ground under a drive, the inside of a wall. Many hits are ordinary shadows; look at them in a still at 3840 x 2160.
- `node tools/film/slits.mjs [DIR] [step=.25]` (about 20 s, graphics chip) walks along the edge of every floor, terrace and lawn of the house and looks down beside it: narrow gaps before the wall, coping or next floor. Openings of railings, stairs and the edge of the pool are normal.
- `node --max-old-space-size=3000 tools/film/alien.mjs [DIR] [EYES] [top=60] [in]` (about 15 s, graphics chip) looks around from 6,117 places in all rooms and lists ground, outside walls and roofs that lie inside a room or doorway (`in`: also surfaces of other rooms). The browser never shows such faults, because it draws only rooms seen through openings; the film draws everything. Glass and sashes of windows and French doors are normal. What it finds is cut away in `src/kit/carve.js`: every doorway between two rooms is kept clear, `OWN` in `src/plan/attic.js` names walls that would otherwise count as part of a room.
- `tools/film/watch.py [DIR]` looks once at every finished film part: magenta, white or black frames, jumps, missing frames, decoding errors; contact sheets `watch_NN.jpg`.

- `.venv/bin/python tools/film/nonormal.py DIR [cm2] [slant]` (seconds, chip not used) lists faces without a normal, which the browser draws black; `slant` those whose normal lies far off the face. A finished room should say 0 places.
- `node tools/film/clear.mjs DIR CAM.f32 ZONE,ZONE [from=] [to=] [step=6] [min=.45]` (chip not used) measures how close the camera passes to furniture and walls of the named rooms.
- `node --max-old-space-size=2500 tools/film/sunk.mjs [DIR] [reach=.12]` (whole house in 7 s) lists pictures that are partly buried in a wall or covered by something right in front of them, with the material that covers them and the side (measured from the picture's middle), so that it is clear which way to move them. Flat frames on the curved walls of Mrs. Vanderbilt's bedroom need .035 to .055 m of air behind them.
- `node --max-old-space-size=2500 tools/film/lampgap.mjs DIR ZONE,ZONE` lists what stands so close to a lamp that light passes through it. Shadow rays to a lamp end 2.2 times its radius + 2 cm before it: anything thinner than a wall that is nearer than about 3.2 radii + 2 cm lets light through and shows a pale round spot on whatever is behind.
- Views without the graphics chip while the film runs: `tools/film/peek.mjs` (one view), `tools/film/sheetcpu.sh` (film frames), `tools/film/part.mjs` (one piece; its arguments follow as separate JSON values, not as one list; only faces turned towards the viewer are drawn).
- `shoot.mjs look` and `sheet`: `at= from= to= every=` are seconds within the take, several takes are separated by spaces.

## Rules learned the hard way
- `lathe` faces outwards when the profile is drawn from bottom to top. Closed bodies and closed rings drawn the other way round are turned round by the function itself (`o.inner`: leave it as it is; `LATHE=1` prints every case). A bowl or dome that is open at its widest place is taken as drawn.
- `sweepF` takes the outside from the turning sense of the profile: a hollow (concave) strip that belongs to a frame needs the same `inv` as its neighbours, given by hand.
- What is scattered with the golden angle and the golden ratio together falls into lines; the pair .7548776662 and .5698402910 spreads evenly.
- A relief drawn in the plane z = 0 can be laid on a curved surface afterwards by moving points and normals (`drape` in `mvfire.js`).
- `grid` negates a `normal` function of its own when `inv` is set; without one the normals follow the winding.
- The colours of woods, metals and leaves in the film are in `src/kit/filmmats.js`; `pack.mjs` gives the browser the same ones (list `SCREEN`).
- **Sweeps.** `sweepF` guesses the outside from the signed area of the profile. In `frames2(points, closed, map, dir, up, side, ...)` side 1 points INWARDS for a path that runs counter-clockwise in (x, z): outer mouldings need side -1. `closed` in `frames2` does not close the sweep: pass `closed: true` to `sweepF` as well. Frames turned on their side need `on2: null`.
- A polygon that turns from x to z (counter-clockwise in (x, z)) faces down, reversed it faces up.
- What lies in the zone `roof` inside the body of a roof is carved away: put it into the zone `ext`.
- `barrel(r, {dir})`: any value of `dir` means "across x".
- The browser used to show wrong cloths on furniture: a picture in a colour slot has to be bound for every way of drawing (rooms, furniture in many copies, door leaves; `usePic` in `src/view/engine.js`). The screen program knows three colour slots; `pack.mjs` fills in a fourth in the mesh itself.
- More searching tools: `tools/thin.py` (sheets without thickness), `tools/ring.mjs` (open rings), `tools/corn.mjs` (cornices turned the wrong way), `tools/holes.mjs`, `tools/leaks.mjs`.
- New materials go at the **end** of `src/kit/mats.js`: numbers are stored in the light files.
- Wood grain runs along v; turn the uv, not the texture.
- Pictures with transparent parts throw the shadow of their whole rectangle: use real geometry for letters and crests.
- Outside stone that crosses a room is cut 3 mm behind the room's surfaces (`src/kit/carve.js`, field `x` of the solids); stone parallel to a wall keeps 12 mm.
- Vaults over ring-shaped rooms are cut into strips first (`src/kit/vaults.js`), otherwise the outline folds.
- No clock times, no "we", nothing that announces changes; only facts from the sources below.

- The film's memory of earlier light checks all 16 pixels round a point for the same surface; without it bright colours bleed over edges.
- Pictures in colour slots were invisible until December 27, 2026 (numbers were not converted in `bake/main.swift`, `nPlain`): light baked before that lacks them.
- `sweepF` frames: `o` (sideways), `u` (up), `on` (direction the profile's sideways part turns into for the normals: normally the same as `o`). With `on` = `u` some faces look away and the sky shows through grooves; `grep -n "on: n" src` finds such slips.
- A function given to `grid` without `normal` has to be continuous: a `Math.round` in it makes normals of length zero, which are black.
- A ledge, a sill or a frame at constant height beside a flight cuts the next window: take the height from the flight (`ledgeAt` in `r_front.js`).
- Mouldings show in traced light only with real depth: a relief of 14 mm + 1.45 times the measured height reads like the photograph, a flat one disappears.
- A grid calls its function with fractional u and v (it measures the slope there): lists must be read with interpolation or rounding, never as `LIST[j + v]`.
- Two `export *` in `src/kit/all.js` with the same name cancel each other without a word: export such names explicitly, or as a group (`export * as LF`, `WD`, `MF`, `KT`).
- `SL(a, b, c, ta, tb, tc)` takes three materials and three tints. A fourth material is appended by hand: `[...SL(a, b, c), [M.fandam, 0xffffff]]`.
- Cloth folded to and fro needs one grid per layer, turned alternately; otherwise every second layer is dark.
- Tile, brick and ashlar on the upright sides of an opening lie level and meet the courses of the wall (`reveal`, `revealCut` in `src/kit/arch.js`).
- `heightCeil(..., {webs})` cuts a vault exactly along its groins; `lines` of a web place the courses along the curve (swimming pool).
- `links.mjs` takes finished light over only where every vertex keeps its place in the light map; it names zones whose vertices moved although everything else fits.
- `Opening.resolve` drops samples of a head that lie nearer than 4 mm: a head must reach exactly +-w/2 and take steps of at least 4.3 mm; a head that jumps (trefoil) declares `J`.
- The number of a library piece can be 0: test with `??`, never with `||`.
- Heights and widths out of a photograph: enlarge first, with a pixel scale beside it. Solve the camera with the distances of the walls left free, then place furniture by casting rays onto a known height. If every height comes out too large by the same factor, the camera stood nearer than solved (Watson Room: 5.5 per cent).
- A cornice under a sloping ceiling: `corn.sink` moves its line outwards until the foot lies on the slope.
- A soft cushion is two domed sheets meeting in a knife edge, corners standing out, folds running in from the seams (`plump` in `src/kit/guest3.js`); a cushion made of a box looks like a box.
- A camera solved from one end wall alone leaves focal length and room depth open (Gun Room: a quarter too short). Add a door or casing on a side wall whose place is known from the plan, and one line on the floor, otherwise all heights share a free offset. A coffered ceiling is the best target of all: twenty corners in one plane fix a camera within 3 px.
- Two cameras only 30 cm apart cannot triangulate depth; use the symmetry of the piece, or a third view from elsewhere.
- Depth behind an edge (coffers): the far side of the hole, seen under the edge, gives depth and step width together when it is read in two rows.
- `sweepF` guesses the outer side of an open outline from its turning sense. An outline that climbs in one direction only (steps of a coffer) needs `inv: false` or `true` in words.
- Buttoned cloth on a square net shows saw-toothed creases: `grid(..., { fold })` cuts every field along its lower diagonal. The number of columns must be even, or left and right differ; buttons sit two units apart.
- Turned parts that meet square blocks with bevelled edges need closed ends (`turn` in `src/kit/gunroom.js`).
- Photographs of one room can show different arrangements: take one as the rule and note it.
- Light dashes at the foot of a plinth: the chamfer there reflects, its ray starts 3 mm along the normal, under the floor, and finds the sky below. `seen` in `bake/film.metal` returns black for rays from a room that reach the open only through the back of a floor or wall. To enlarge a detail with the film renderer itself, repeat one row of the camera file with a narrower angle and give it to `out/filmbin film job.json`.

- zsh reads `$H:flags` as the variable with the modifier `:fl`; write `${H}:flags` in filter strings.

## Exchanging the house in the middle of a run
Rooms that the camera has not reached yet can still be improved. `tools/film/exchange.sh ZONE,ZONE` (film stopped with `out/film/STOP`) builds the house anew as `out/fm2`, with the picture numbers of the running film (`PICS=out/fm`), lights the named rooms and those that share light with them (`links.mjs`), packs new pictures behind the old ones (`addpics.py`) and writes cameras to `out/film/cam_new`. Then: copy the exposure columns (7 and up) of the frames that see these rooms, compare numbers of materials and doors, move `out/fm` away and `out/fm2` in, look at stills, start the film again. Changes to pieces that finished shots already show must stay out: they live on a branch of their own, which keeps those files in their old state and is never merged.

A new way through one room of a walk that is already filmed: change the keys in `film/walks.mjs` and give the new ones `s:` so that the time between the two spoken lines stays the same to a thousandth of a second (then all other frames stay where they were, to 1-2 mm); compute the walk into another folder, `tools/film/detour.py NEW.f32 OUT.f32 SHOT A0 A1 B0 B1` joins it into the finished camera (untouched before A0 and after B1), `tools/film/clear.mjs` measures the distances. Then move the pieces between A0 and B1 out of `out/film/final`; `shoot.mjs final` films only what is missing.

## Sources of the spoken facts
- Numbers (250 rooms, 35 bedrooms, 43 bathrooms, 65 fireplaces, six years, Banquet Hall 42 x 72 x 70 ft, 40 ft table, 64 chairs, 70,000 gallon pool): https://www.biltmore.com/wp-content/uploads/2019/07/FactSheet_BiltmoreBytheNumbers.pdf
- Begun 1889, opened Christmas Eve 1895: https://biltmore.com/blog/10-fast-facts-about-biltmore ; open to the public since 15 March 1930: https://www.dncr.nc.gov/blog/2024/01/22/biltmore-house-p-68
- Hidden doors: https://biltmore.com/blog/behind-biltmores-hidden-doors ; Library: https://www.smliv.com/stories/ex-libris-biltmoris/
- Winter Garden and Guastavino vaults: https://biltmore.com/blog/guastavinos-architectural-influence-in-asheville (no longer online) ; tapestries: https://biltmore.com/blog/tag/tapestries
- Staircase chandelier: https://www.biltmore.com/blog/winter-housekeeping-in-high-altitudes/ ; steps and bulbs: https://hikearizona.com/photo.php?ZIP=894847
- Napoleon's chess set: https://biltmore.com/blog/the-emperors-chess-set ; Music Room in the war: https://www.biltmore.com/blog/national-gallery-of-art-calls-on-biltmore/
- Louis XV Room: https://www.biltmore.com/our-story/estate-timeli/ ; Oak Sitting Room: yahoo.com/now/biltmores-newly-restored-oak-room-033600841.html
- Architect's model, Observatory: https://www.biltmore.com/blog/darrens-favorite-thing (no longer online) , https://www.deseret.com/2005/8/14/19906321/biltmore-offers-a-look-behind-scenes/
- Halloween Room: https://biltmore.com/blog/shedding-new-light-on-the-halloween-room ; basement: https://sah-archipedia.org/buildings/NC-01-021-0016 , https://www.ncpedia.org/biltmore-house , https://biltmore.com/blog/fine-linens-for-fine-living (no longer online)
- Forest and loggia: National Historic Landmark record (`ref/nhl/BN1835.txt`)
- Halloween Room, checked again on December 28: Biltmore's own article confirms drawings for the cabaret La Chauve-Souris as the source, painted in December 1925 for a New Year's party (the film does not mention it).
- Left out because unconfirmed or wrong: the maker of the bowling equipment, an organ in the Vanderbilts' time, a mechanized spit.
