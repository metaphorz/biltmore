# Changes from the original source

Original: [michaellomuscio/biltmore-house-model](https://github.com/michaellomuscio/biltmore-house-model), commit `f5335cc` of 28 December 2026.
This version: local branch `local-fixes-and-docs` up to commit `ef0b616` of 31 December 2026: 23 commits, 53 files changed, 74 added, none removed. The live flicker repairs and this list came in the commit after it. Published at [metaphorz/biltmore](https://github.com/metaphorz/biltmore), with the page at <https://metaphorz.github.io/biltmore/>.

The full differences: `git diff f5335cc ef0b616`. One file: `git diff f5335cc ef0b616 -- src/view/engine.js`.

"Guess" below means that no photograph or film frame shows it.

## 1. Web page: new things for the visitor

| Change | Files | Commit |
|---|---|---|
| Fly with E and Q, crouch with C; F opens doors, R turns round | `src/view/player.js`, `main.js` | `419367e` |
| Window blinds roll up and down at a click or F | `player.js`, `engine.js`, `src/kit/maidset.js`, `src/rooms/r_maids.js` | `419367e` |
| 24-hour slider in place of Day and Night; sun, shadows and colours follow it | `src/view/sun.js` (new), `main.js`, `engine.js` | `419367e` |
| Photo, Record and Hide buttons; photos and films leave out the controls | `main.js`, `index.html` | `419367e` |
| The view keeps turning when the mouse reaches the edge of the window | `main.js` | `7966294` |
| A click on a picture names it | `main.js` | `ea7afc2` |
| A further click opens a page about the picture; all 304 works have an address | `src/art/pages.mjs` (new), `titles.mjs`, `main.js`, `pack.mjs` | `e4fda77` |
| With a mouse, one click opens that page, also before the label is up or just back from another page | `main.js` | after `1e6faec` |
| Local pages for the 94 works in the Art Institute of Chicago, whose site blocks some visitors | `src/art/sheet.mjs`, `aic.json` (new) | `feea450` |
| Net curtains slide aside with the Winter Garden's glass doors, or at a click from inside | `src/rooms/r_wgfront.js`, `engine.js`, `player.js` | `bcc6076` |
| Credits on the front page | `index.html` | `bcc6076`, `1aa176a`, `9bc7520` |

## 2. Web page: picture faults repaired

| Fault | Repair | Commit |
|---|---|---|
| Jagged and sparkling edges | Values read inside the triangle (centroid), edges smoothed as a last step, higher pixel limit on computers | `e47648a` |
| Picture stayed at low resolution on 60 Hz screens | Resolution recovers | `e47648a` |
| Short black flashes | Canvas resized before drawing, not after | `e47648a` |
| Surfaces in one plane flickered, also at thresholds and ledges shared by two rooms | Moved apart by millimetres while packing: `src/kit/planes.js` (new), `pack.mjs` | `419367e`, `525b056`, `12aa823` |
| A blur for a moment in 7 of 18 outside doorways | The distant picture of a room is no longer drawn in its own doorway | `bcc6076` |
| A page left open over a rebuild mixed two builds | It notices and asks to be reloaded | `419367e` |
| Rooms seen through two openings, and hidden doors seen from behind, dropped out | Visibility search corrected in `engine.js` | `c3a41e6` |
| Door linings vanished when only they were in view | The room's bounds now include them | `43aacce` |
| Window reflections changed at once every 12 m of the way, so that whole windows flashed | The new ones fade in over 1.5 seconds: `renew`, `fade` in `engine.js` | after `ef0b616` |
| Plants, flowers, leaves of columns, trees and statues changed shape at a certain distance (a pop) | Always drawn in full, indoors and out; only phones still change to the simpler shapes: `scene` in `engine.js` | after `1e6faec` |
| Far from the house, surfaces close behind each other flickered | The near plane moves out where nothing stands near the eye: `src/view/near.js` (new) | after `ef0b616` |

## 3. The house

| Place | Change | Commit |
|---|---|---|
| Model Room | The architect's model redrawn after its two photographs, later refined from film frames: `src/kit/huntmodel.js` (new). Its north and west sides were first copied from the house; the west was later refined | `e2fe523`, `7966294` |
| Sheraton, Chippendale and Louis XVI Rooms | Refurnished from film frames; in the Chippendale Room fireplace and hall door changed places (`src/plan/L2.js`) | `7966294` |
| Butler's Pantry | Rebuilt from film frames: two storeys of cupboards, iron gallery, double sink | `7966294` |
| Laundries, Drying Room, Dynamo Room, Servants' Hall, Observatory | New or corrected furniture, machines and colours | `7966294` |
| Lady's maid's, sewing and housekeeper's rooms | Furnished from frames; which rooms they were is a guess | `7966294` |
| Attic bedrooms | Darker woodwork, white bed covers | `7966294` |
| Stable court | Dormers, stone gable, canopy on posts, arched passage | `7966294` |
| Roof | Dome over the staircase brown, not green | `7966294` |
| Den and Salon balcony | 19 brackets that hung in the air put back into the wall | `b31aee0` |
| Roof finial, Banquet Hall flags | No longer hang in the air | `1aa176a` |
| Oak Sitting Room | Door arch and cabinet inlay moved slightly, against flicker | `12aa823` |
| 48 avenue trees | Grown branch by branch, bare in the evening and green by day: `src/kit/avenue.js` (new) | `78c5458` |
| Front at evening | Lamps on the front and under each tree, lit fir beyond the pool, lanterns, blue sky, after Biltmore's Christmas photograph: `src/view/evening.js` (new) | `78c5458` |

What was seen and what was guessed for each room: [ROOMS.md](ROOMS.md).

## 4. The night film (new, `video/`)

- A narrated walk of about eleven and a half minutes at 9:30 on a December evening, drawn by the web page's renderer; 1080p and 4K, with chapters and subtitles.
- Christmas trees, wreaths and fires: `src/kit/xmas.js`, `src/rooms/r_zz_xmas.js`. Built only with `XMAS=1`, so not on the web page.
- Script, camera, animated fires, and a score of public-domain carols; voice by Kokoro, instruments by MuseScore General.
- A page for marking flicker and pops with the mouse (`review.html`), and programs that search for them (`jumps.py`, `pops.py`, `flash.py`).
- For the film only: full plants at every distance, a near plane set by the real distance, window reflections held still, outdoor pictures averaged from four.
- The original's film tools (`tools/film/`) can now make either film.

## 5. Light program (Swift)

- One long expression split so that Swift 6.2.1 compiles it (`bake/film.swift`, `719be8b`).
- Things that stand there only on winter evenings throw no shade by day (`bake/main.swift`, `78c5458`).

The method of the light itself is unchanged.

## 6. Tools and tests (new)

| File | |
|---|---|
| `tools/coplanar.mjs` | surfaces that lie twice in one plane |
| `tools/floating.mjs` | pieces that hang in the air |
| `tools/artpages.mjs`, `tools/aicdata.mjs` | checks the addresses of the pictures; fetches Chicago's catalogue data |
| `tools/tests/` `art`, `controls`, `doorways`, `flicker`, `fly`, `nets`, `plants`, `pops`, `stale` | visitor tests of the new features |

`tools/play.mjs` and `tools/tests/closet.mjs` had small changes.

## 7. Documents

- `docs/biltmore.pdf` and its LaTeX files (new): the build, the light, Swift and three.js, the aliasing study, the real house's electric light and bathrooms, a ledger of requests.
- `docs/REFERENCE_REQUEST.md` (new): photographs still wanted.
- `README.md`, `NOTICE.md`, `docs/ART.md`, `DESIGN.md`, `ROOMS.md`: additions for all of the above, including licences for the bark texture, the catalogue data, voice and music.

## Unchanged

The overall plan of the house, the great majority of its rooms, the way light is computed and stored, and the original film's script and camera (`film/`).
