# Biltmore House, an unofficial model you can walk through

Biltmore House in Asheville, North Carolina, built entirely by code and walkable in a browser: 324 rooms from the wine cellar to the roof, furnished, with the service stairs, the hidden doors, the balconies and the terraces, by day and by night.

**[Walk through this version](https://metaphorz.github.io/biltmore/)** on a computer, a tablet or a phone.

This is an extended version by Paul Fishwick of the [original](https://github.com/michaellomuscio/biltmore-house-model) by Michael Lomuscio and Claude Code ([their page](https://michaellomuscio.github.io/biltmore-house-model/)). [docs/CHANGES.md](docs/CHANGES.md) lists every change: flying, a clock, photos and films, pages about the pictures, reworked rooms, a winter evening and less flicker. The film and the numbers below belong to the original.

This is not made, approved or sponsored by The Biltmore Company, and "Biltmore" is its trademark.

## The film

https://github.com/user-attachments/assets/940acf2c-027e-4969-a5c0-35258c7ea020

A narrated walk of eleven and a half minutes through the model. The player starts without sound, so switch it on to hear the narration. The film was made in 3840 x 2160 by a renderer that is part of this repository; the copy above is a small one (1280 x 720).

**[Watch it on its own page](https://michaellomuscio.github.io/biltmore-house-model/film.html)** for a sharper picture, subtitles and a list of the rooms. GitHub's link behind the player above works only for five minutes after this page has loaded.

## In numbers

| | |
|---|---|
| Triangles in the whole house | **32,565,124** |
| Tokens to build it | **17.5 million written, 1.9 billion read** |
| Rooms | 324 |
| Time | three days, December 25 to 28, 2026 |

**Triangles.** Walls, ceilings, roofs and grounds have 3,441,292. Furniture, lamps, plants and ornaments standing in 16,462 places have 28,542,794, and the 371 door leaves 581,038. A chair that stands in twelve places is stored only once, so the files hold 18,063,478 triangles. `node tools/count.mjs out/all/dist` counts them.

**Tokens.** This is everything Claude wrote and read from the first message until this page went online on December 28, 2026, with the film included: 17,471,352 tokens of output and 1,916,098,129 of input in 7,249 calls. 96 percent of the input was the running conversation, read again from the cache.

## How it was made

Claude (Opus 5.6) wrote all of it in Claude Code, at the direction of Michael Lomuscio. Nothing was modeled by hand, and no finished 3D models were used.

1. **Plan and heights.** Published floor plans were traced into wall lines and laid over a public laser scan by the U.S. Geological Survey. The scan gave the heights of the roofs, the terraces and the ground.
2. **Rooms.** Every room is a short program: outline, heights, openings, moldings, furniture. The sizes come from the plans and from free photographs on Wikimedia Commons. From things of known size in a photograph, such as tiles or doors, a script works out where the camera stood, and then furniture and ornaments can be placed along its lines of sight.
3. **Pieces.** Chairs, chandeliers, carved stone, stoves and trees are functions that turn measurements into triangles. There are 3,542 different pieces.
4. **Surfaces and pictures.** Wood, stone, damask, carpets and tiles are drawn by code. The paintings, prints and tapestries are pictures of works in the public domain, most of them from the open collections of the Cleveland Museum of Art and the Art Institute of Chicago. Where the house shows a modern work under copyright, an old print hangs in its place.
5. **Light.** A ray tracer written in Swift and Metal computes daylight and lamplight at about five million points, with 384 rays from each. That takes about eight minutes on a MacBook Air.
6. **Page.** The viewer is written directly in WebGL2, without a 3D library. The whole house is 146 MB. The page opens after about 50 MB and loads the other rooms as you walk.
7. **Film.** A second renderer traced the paths of light for each of its 20,958 frames. The score was composed by code, and a synthetic voice by ElevenLabs reads the narration.
8. **Checks.** Programs make sure that every room can be reached on foot from the front door and look for gaps, buried furniture and surfaces that face the wrong way. Others use the finished page like a visitor, on a computer, a tablet and a phone, in Chrome and in Safari's engine.

The model is not exact. Rooms without free photographs are furnished by guess, and most of them say so in their texts. [docs/ART.md](docs/ART.md) lists stand-ins and guesses.

## Build it yourself

You need a Mac with Apple silicon, the Xcode command line tools, Node 24, Python 3 and about 2 GB of free disk space. On a MacBook Air with an M4 and 16 GB it takes about ten minutes.

```sh
npm ci
python3 -m venv .venv && .venv/bin/pip install numpy pillow scipy
mkdir -p out && .venv/bin/python src/tex/make.py                 # surface textures, drawn by code
swiftc -O bake/main.swift bake/film.swift -o out/bakebin         # the program that computes the light
zsh tools/house.sh all 384                                       # builds, lights and packs the house
zsh tools/app.sh all                                             # the page
python3 -m http.server 8000 --bind 127.0.0.1 -d out/all/dist     # then open http://127.0.0.1:8000
```

After a change, `zsh tools/film/refresh.sh "" 384` lights only the rooms that need it.

### Controls

| Key | |
|---|---|
| W A S D or arrows, mouse | walk and look; Shift runs, R turns round |
| E, Q | fly up, down |
| C | crouch, and stand up again |
| F or a click | open a door, move a window blind |
| a click on a picture whose label shows | a page about it: Wikipedia, or the museum that keeps it |
| N, or the slider | evening and back; the slider sets any time of day |
| P, V, U | photo, start and stop a film, hide the controls |
| M, I, H | rooms, about this room, help |

On a touch screen there are buttons for the same things.

### Test it

```sh
DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/page.mjs out/test phone    # also: land, tablet, or nothing for a computer
DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/lost.mjs out/test
DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/closet.mjs out/test        # on foot through a narrow door and back
DIST=out/all/site node tools/play.mjs tools/tests/film.mjs out/test                      # the film's page, after tools/film/web.sh and tools/site.mjs
node tools/site.mjs all d8 && zsh tools/safari.sh out/test 390 844 phone                 # Safari's engine, with its memory
```

The first four need Google Chrome.

`fly.mjs` (flying, crouching, blinds), `controls.mjs` (time, hide, photo, film) and `stale.mjs` (a page left open over a rebuild; it changes and restores one file of `DIST`) in `tools/tests` run the same way. `node --max-old-space-size=8000 tools/coplanar.mjs 40 30 fix` lists surfaces that lie twice in one plane.

### Put a copy on the web

`zsh tools/publish.sh MESSAGEFILE` builds the public page and commits it to a small repository of its own. With `--push` it goes to the branch `gh-pages`, which GitHub Pages shows. For a copy of your own, set your addresses in `tools/publish.sh` and `tools/site.mjs` first.

## Where things are

| | |
|---|---|
| `src/plan`, `src/rooms` | the plan and the rooms |
| `src/kit` | everything that is built or stands in them, and the outside |
| `src/tex`, `src/art` | surfaces and pictures |
| `src/view`, `src/site` | the viewer and the texts of the public page |
| `bake` | the light and the renderer of the film (Swift and Metal) |
| `film`, `tools/film` | the film: script, camera walks, score, assembly |
| `docs` | notes: [how it is built](docs/DESIGN.md), [rooms](docs/ROOMS.md), [outside](docs/EXTERIOR.md), [sources](docs/RESEARCH.md), [pictures, stand-ins and guesses](docs/ART.md), [film](docs/FILM.md) |

Photographs, plans and laser scans that the house was measured from are not in the repository. They are not needed to build it, and [docs/RESEARCH.md](docs/RESEARCH.md) and [docs/photos.tsv](docs/photos.tsv) say where they come from.

## License

[MIT](LICENSE): use it, change it and share it. A few parts keep the terms of the people they come from, among them seven pictures taken from CC BY-SA photographs and the map data of OpenStreetMap contributors. [NOTICE.md](NOTICE.md) lists them all.
