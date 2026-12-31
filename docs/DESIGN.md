# How the house is built (contract)

Goal: the whole house as visitors see it today, walkable in a browser, realistic. Rooms, doors and pieces stay addressable, so that something else can be built on them.

## Pipeline
1. `plan/*.json` + `tools/snap.py` traced wall faces from the as-built plans (px). `src/plan/*.js` = final rooms, openings, shell in px coordinates.
2. `node build.mjs [zones]` runs `src/` and writes `out/scene/` (geometry, charts, instances, sample lists).
3. `bake/bake` (Swift + Metal ray tracing) lights the samples: day set (sky + sun bounce) and lamp set. Writes `out/bake/`.
4. `node pack.mjs` compresses into `dist/`. `src/view/` is the viewer: raw WebGL2, no library.

## Units and axes
Metres. X north, Y up, Z east (front). `X(px)=(px-517)*.1088`, `Z(py)=(py-283)*.1072`. Y=0 main floor. Levels in docs/EXTERIOR.md.

## Geo (src/kit/geo.js)
`g.mat`, `g.tint` (0xRRGGBB multiplies albedo), `g.push(matrix)/pop()`. Vertex: pos, normal, uv in metres, material, tint, light class.
Light classes: L = lightmap (big flat or gently curved surfaces, has a chart), V = light baked per vertex (mouldings, small architecture), P = probe-lit instance (furniture library).
Furniture: a maker registers a mesh once under a key and returns a handle; rooms place instances (position, rotation, scale, up to 3 colour slots).

## Rooms
A room is a polygon of interior wall faces (px), floor Y, ceiling height, wall bands, mouldings, floor and ceiling spec, then a custom function for features and furniture.
Openings are defined once (centre, normal axis, width, sill, head, shape, kind) and are matched automatically to the faces on both sides; reveals join the two faces.

## Rules
- Real thickness everywhere, bevelled edges, no floating or intersecting furniture; nothing blocks a door.
- Every room reachable on foot from the front door (checked by flood fill).
- Pictures of real works must be public domain; otherwise a stand-in, listed in docs/ART.md.
- Unofficial: say so wherever the name is shown.

## Viewer and data, points that are easy to break
- **Vertex grid**: all zones share one grid of 1/1024 m (doubled until a zone fits: x, z 19 bits, y 16 bits). Low 16 bits in the position, upper bits in the material word. Data and app.js therefore belong together; replace both.
- **Light openings (links)**: every window, door and arch is a link with the quads on both wall faces and a plane between them. For windows the plane lies .075 m behind the glass and parallel to it, for a stone portal at its inner edge. Rooms seen from outside are drawn only inside that plane's outline; from inside, the outside is drawn only behind it. Outside window parts must lie in front of the plane, inside parts belong to the room.
- **Loggias and porches** (`log` links) use a box instead of a plane and are drawn whole from outside.
- **Window pictures**: every outside opening whose room is not drawn shows a small baked picture of that room (`bakebin windows`, `data/win.bin`), day and lamps apart. Curtains are treated like in the viewer.
- **Light of library pieces**: spherical harmonics per place, non-linear form (always positive). Lightmaps for walls and floors, light per vertex for mouldings; long strips need a frame every 2 m.
- **Sun**: shadow map at run time; casters are the outside, the visible rooms and the floors of all rooms (otherwise the sun shines through the house).
- **Outside tone**: a little more contrast than inside (`this.od`); the displayed sky is a deeper blue than the sky that lights the house.
- **Reflections**: one cube per room, taken in the middle, in small rooms at the place where visitors arrive. It is taken as soon as the room is there and taken again when rooms seen from it arrive later (`late`, `again`); otherwise a floor mirrors gaps.
- **First view** (`lean`, `portals`: `far`, `hd`): the page opens as soon as everything is there that one can really make out from the gravel court. Rooms behind windows keep their baked picture (`win.bin`) and pictures their mean colour until the visitor walks in; only rooms behind an open loggia, which have no such picture, are waited for when they are large enough in view. About 49 MB instead of 80.
- **No `flat` values in shaders**: material and kind of light travel as ordinary values and are rounded in the fragment shader. For `flat` ones WebGL on Apple graphics writes a new index list for every draw, and Safari stopped the page after a few seconds (34 GB). It needs one material and one kind of light at all three corners of every triangle: `node tools/flat.mjs out/all/dist` counts exceptions, `w.js` (`one`) splits those in library pieces.
- **Memory of the pictures** (`pic`, `dropPics`): counted apart from the rooms (110 MB on a phone, 240 MB on a tablet, 600 MB on a computer). What was not in view for a while is dropped, longest ago first. Phones and tablets load pictures in rooms one only looks into in half their size.
- **Lost graphics context** (`main.js`, `revive`): phones take the context away from pages in the background. The house is then built again at the same place, on the old canvas if the browser gives it back within 3 s, otherwise on a new one; each loss while the page is visible lowers the memory budget. Every part of a frame runs in its own `part(...)`, longer work in `hold(...)`: an error is reported once and never stops the picture or leaves the page busy. Test: `tools/tests/lost.mjs`.
- **Finding rooms** (`list` in `main.js`): the search looks in the names first, then in everyday words for them (`ALSO`: changing room, elevator, toilet, guest bedroom …) and knows which rooms have a hidden door ("secret"). Rooms that share their name on a floor say which room they are next to (`by`). Names follow the old plans in today's American spelling (the plan itself writes "Lift" and "Store Room"). `ABOUT`, `BY` and the notes in the rooms state only what a source in docs/ROOMS.md or docs/FILM.md confirms.
- **Arrival places** (`src/view/spots.json`, made by `tools/spots.mjs`): the longest view inside the room's own outline, clear of doors and furniture; hand-picked for the show rooms (`PICK`, `PLACE`). After small changes `KEEP=old.json NEW=room,room node tools/spots.mjs out/all` leaves every place that was already looked at where it is, as long as one can still stand there, and chooses again only for the rooms named and those whose place is gone. Small closets look at their clothes, not at the longest wall.
- **Shadows of plants outdoors** (`engine.js`, `drawShadow`): the shadow pass draws the simplified version of a piece where there is one; its number of instances comes from the piece in view, not from the simplified mesh (which has none, and then trees and the wisteria cast no shade).
- **Reflections outdoors** (`capture`): the cube the windows mirror is taken near the visitor and taken again when they have moved 12 m (24 m on a phone).
- **The eye under the arbor** (`shade`): inside the box of the Library terrace's arbor the exposure rises by 12 %.

## Release (public page)
`zsh tools/publish.sh MESSAGEFILE` builds https://michaellomuscio.github.io/biltmore-house-model/ from the packed house in `out/all` into `out/all/site`, searches it for anything private and makes one commit of it in a repository of its own (`out/site.git`); with `--push` that commit replaces the branch `gh-pages`, which holds the page and nothing else. Data files are kept for ten minutes by browsers, so a changed house needs a new folder name (`D=` in the script); `app.js` and `w.js` carry a check sum in their address. The wording of the credits and privacy pages is in `src/site/`, the start picture for links is drawn by `tools/card.py`.

## Film
The narrated film has its own renderer and its own copy of the house: docs/FILM.md.

The night film (`video/README.md`) is made with the page's renderer from a build with `XMAS=1`. The tools in `tools/film` serve both: `FILMDIR` says where script and walks lie (default `film`), `FILMOUT` where the work goes (default `out/film`), `NOMETER=1` leaves out the exposure measured by the film renderer, and `FILMTITLE`, `SUBTITLE` and `CREDITS` (lines divided by `|`) set the captions.

## Checks before a release
Flicker on the live page: outside, the windows' reflections are taken anew every 12 m; the new ones now fade in (`renew` and `fade` in `engine.js`), for a lamp beside one of the two places made whole windows flash. `src/view/near.js` moves the near plane out far from the house. `tools/tests/flicker.mjs` measures both. The film's averaging of four pictures is left out: it would cost four times the drawing.

Pieces that hang in the air: `node --max-old-space-size=20000 tools/floating.mjs out/all [zones]` lists parts that touch nothing. It found the brackets of the balcony by the Den and the Salon, which had moved away from the wall when its line was changed, a finial above its gable, and flags beside the window heads. Most other hits are right to be there (stems in pots, lampshades, boards a few centimetres off a wall), so look before changing anything.

Walls seen from behind are not drawn in the browser, but the renderer of the film shows both sides: every room that was built or judged only with it needs `NOBUILD=1 tools/insidecheck.sh out/all` afterwards (the walls under and above the Grand Staircase stood the wrong way round for a day). `tools/film/turned.py BUILD` lists surfaces whose light direction points to their back; `upright` in `src/kit/out.js` turns those round where all faces of a point agree. `tools/leaks.mjs` shows openings in the roofs; outside the Winter Garden only a sill in the kitchen court and a hairline at the Banquet Hall's gable are left.

Roofs: faces whose upper edge is turned against the eave are ruled between both hips (`runB` in `ext.js`), all faces are divided at the same heights, and the slates stay whole over the head of a door that comes too close to the eaves (`eave` in `carve.js`, the build names these doors).

Rooms under the roof (`src/kit/attic.js`): the ceiling follows the roof's faces. A neighbour's roof or gutter that covers only a strip as deep as a wall along a room's edge does not raise the ceiling there (`slivers`); without this rule a dark slot stood in the corner of the Model Room and of five other rooms. A roof that dips into a room by 2 or 3 cm leaves a light line across the wall: move the wall in `src/plan/`. Stairs with a ceiling of their own close under the slates take it from `underRoof`, so that walls and ceiling are cut at the same places and close without a gap.

Pieces of the outside that reach into a room, such as the end of a parapet that runs on under the slates, are cut off at the room's surfaces (`hidden` in `carve.js`, the build names them). Inside they would not be drawn, but they would cast a shadow: a black smear on the wall. `tools/instpoke.mjs` lists any that are left.

Windows between two rooms: each side has the reveal and the casing of its own room (`finishOpenings` in `src/kit/finish.js`). The loggias keep a frame of limestone (`src/rooms/r_hall.js`); the small openings between the Bowling Alley and the dressing rooms have no wooden frame on the alley's side, as in the photographs.

Coverings (a bedspread, a turned-down sheet, an apron) need the grid lines of what they lie on, or at least more distance than its waves are deep. Otherwise the lower layer shows through as a ragged patch. `node tools/cross.mjs` finds the places where two layers of a piece pass through each other at a flat angle; look at those between two different materials, cuts within one material are mostly joints. Net curtains hang 5 cm behind the face of the wall; where the bars of a window come that far forward, `shz` moves them before the wall and `shup` takes their top up behind the pelmet.

Two surfaces in the same plane that face the same way flicker when the eye moves, because the depth buffer cannot order them. `part` in `src/kit/planes.js` finds them while packing and moves the one made first 2 mm back (4 mm outside). Exact duplicates stay: both get the same depth, so they do not flicker. `apart` does the same between neighbouring rooms and between a room and the outside, for example at a threshold that both of them draw. `tools/coplanar.mjs` lists them.

Time of day: `src/view/sun.js` gives the direction and colours for every minute of a day in late March. 9:03 is the baked morning, unchanged. For other hours the page moves the direct sun and its shadows and works out again which openings it comes through (`sunRooms`, also used by the packer). The bounced light in the rooms was baked for the one morning sun; it only changes in strength and colour.

Winter evening: after sunset the front looks as in the photograph on Biltmore's own page at Christmas. `src/view/evening.js` holds the places and strengths: lamps on the front, one lamp at the foot of each of the 48 avenue trees, a lit fir with wound shrubs beyond the pool, and lanterns along the lawn. These lamps are worked out in the shader (`evening` in `shaders.js`), not baked; what they throw on the ground is one small map made in the page. `setEve` fades them in as the sun goes down. They cast no shadows. Strengths, spacing of the lanterns and the size of the fir were judged by eye.

A zone with `when: 1` is drawn only in the evening, one with `when: -1` only by day. The avenue trees (`src/kit/avenue.js`) are grown branch by branch, with their wood and their leaves in separate zones, so they stand bare in the evening and green by day. The light program leaves out zones with `when: 1`.

Pages about the pictures: a click on a picture whose label shows opens a web page in a window of its own (`read` in `main.js`). Coming back, the first click on that same picture takes hold of the view instead. `src/art/pages.mjs` has one address for each of the 304 works: a Wikipedia article where one is about this very work or the painting a print was made after (19), otherwise the page of the museum that keeps it (170, Cleveland), for the 94 works in the Art Institute of Chicago a page of our own (`src/art/sheet.mjs`, from the museum's open catalogue data in `src/art/aic.json`; its site blocks some visitors), for Biltmore's own works Biltmore's page opened at the passage about them (14), otherwise the file on Wikimedia Commons (7). Pages about a whole series, an artist or the house are not used. The packer writes the addresses into the titles, so a new one needs `pack.mjs`, no new light. `node tools/artpages.mjs` asks every address; `tools/tests/art.mjs` tests the clicks.

Window blinds are placed with `b: 1`; the page finds them by that mark and lets a visitor roll them up and down.

The net curtains behind the glass doors of the Winter Garden are marked `b: 2` or `b: 3` (which end they gather at). The page ties each to the glass door in its arch: opening the door draws them aside, a click from inside moves them alone. The fans in the corners of the arches stay. `tools/tests/nets.mjs` tests it.

Rooms seen in windows from afar are small pictures (`win.bin`). In a doorway the visitor already counts as inside while the plane of that picture is still ahead, so it filled the view with a blur for a step. `scene` in `engine.js` now leaves out the picture of the room one stands in when the opening is within reach. `tools/tests/doorways.mjs` walks through all 18 openings to the outside and looks for such frames: 7 before, none now.

Every packing writes a stamp to `data/v`. A page that is still open from an earlier build compares it before it uses a file, and asks to be reloaded instead of mixing two builds.

Placed pieces are drawn from both sides, so one sheet is enough for a hanging or a petal. Where two sheets lie in the same place and face opposite ways, the one drawn last is seen, whichever way it faces; `pack.mjs` gives both the lighter shading of the two, otherwise the dark inner side shows.

Light in small dark rooms: `lm` in a room's style is the number of points per meter in its light grid, `rays` multiplies the rays from each point. A nook that gets its light only through a doorway shows blotches with 384 rays; the closet beside the Model Room has `lm: 14, rays: 8`.

`tools/house.sh all 384`, `tools/bakenan.py`, `tools/spots.mjs`, `tools/app.sh all --dev`, `tools/insidecheck.sh`, `tools/aircheck.sh`, `tools/leaks.mjs`, `node tools/inout.mjs`, `node tools/cross.mjs`, then the visitor tests with `tools/play.mjs` (`tools/tests/page.mjs`, `tools/tests/lost.mjs`: desktop, phone, tablet, all hidden doors; `tools/tests/closet.mjs`: on foot into the closet beside the Model Room and back; `tools/tests/film.mjs`: the film's page) and `tools/safari.sh` (computer and phone). Chrome lets a page use any amount of memory, Safari does not: the page process should stay under about 2 GB on a computer and 1 GB on a phone.
