# Biltmore House on a winter evening

A narrated walk of about eleven and a half minutes through the house at 9:30 on a December evening: the lit fir on the lawn, a 35-foot tree in the Banquet Hall, smaller trees in other rooms, and fires in the hearths. It follows the film of the original project by Michael Lomuscio ([michaellomuscio](https://github.com/michaellomuscio/biltmore-house-model)): the same walk, shortened and changed where the night or the trees ask for it.

| File | |
|---|---|
| `biltmore_night_1080p.mp4`, `biltmore_night_4k.mp4` | the film, with chapters and subtitles that can be switched on. Too large for git, so only on this computer |
| `biltmore_night.srt` | the subtitles |
| `script.mjs`, `say.json` | what the narrator says, and how some names are pronounced |
| `walks.mjs` | the camera: the walks of `film/walks.mjs` with their changes |
| `film.js`, `shoot.mjs` | films with the page's own WebGL renderer in a headless Chrome, frame by frame, 3840 x 2160 |
| `fire.js` | the fires: flames, embers and sparks computed for every pixel, and their flicker on the walls |
| `near.mjs` | how far the nearest surface is from the camera; with it far things keep apart that would flicker |
| `jumps.py`, `pops.py` | look through the filmed parts for flashes and for things that appear at once |
| `flash.py` | looks for flicker of any cause: follows the motion of the camera and reports patches that change for a frame or two and come back: `python video/flash.py FILM [start] [length] [name]` |
| `carols.py` | the music: old carols for a small orchestra |
| `review.mjs`, `review.html` | `node video/review.mjs`, then http://127.0.0.1:8010/ : mark flicker and pops in the film with the mouse; the marks go to `notes.json` |
| `make.sh` | makes everything, or single steps: `ONLY="sound cut" zsh video/make.sh` |

The Christmas things are made in `src/kit/xmas.js` and placed by `src/rooms/r_zz_xmas.js`. They are built only with `XMAS=1`, so the house on the web page stays without them.

To look at single moments: `FILMOUT=out/night node video/shoot.mjs look walk at=31,142 w=1920`; a picture every 4 seconds: `node video/shoot.mjs sheet every=4`. Surfaces that would flicker: `node video/shoot.mjs flicker walk every=.5 w=1920` (`pic=1` paints them red in `out/night/flicker`). After a change to the house or the walks move the finished parts out of `out/night/parts`, or they are used again.

In the film, unlike on the web page, plants are always drawn in full, every window shows its real room, the reflections of the outside are held still for a whole stretch of the way (renewed for every picture, a lamp near the camera made whole windows flash), and pictures in the open are drawn four times, parts of a pixel aside, and averaged.

## What differs from the original film
The original was path-traced, about the finest light there is. This one shows what the web page shows, with baked light. The voice is Kokoro (synthetic, American) in place of ElevenLabs.

## What is known, and what is imagined
- George Vanderbilt opened the house on Christmas Eve 1895. A tree in the Banquet Hall held presents for the families of the estate, and he had asked for one of 35 feet. Biltmore still raises a 35-foot Fraser fir there every year: [The Banquet Hall tree](https://www.biltmore.com/blog/the-banquet-hall-tree-a-christmas-at-biltmore-tradition/), [A Gilded Age Christmas](https://www.biltmore.com/blog/celebrating-a-gilded-age-christmas/), [Tree raising](https://www.biltmore.com/news-release/christmas-tree-raising-kicks-off-biltmores-130th-holiday-season), [Decorations in numbers](https://www.biltmore.com/blog/biltmores-christmas-decor-by-the-numbers/).
- The ornaments, the places of the smaller trees, the wreaths and which fires burn are imagined. The electric lamps on the trees follow today's custom, not a record of 1895.

## Music
All tunes are in the public domain: The First Nowell; Angels We Have Heard on High; Good King Wenceslas; O Tannenbaum; Adeste fideles; Away in a Manger (Murray); Deck the Halls; O Little Town of Bethlehem (Redner); In the Bleak Midwinter (Holst); God Rest You Merry; Hark! the Herald Angels Sing (Mendelssohn); Joy to the World (Mason); Jingle Bells (Pierpont); Silent Night (Gruber). The settings are made in code.

## Credits
Initial model: Michael Lomuscio and Claude Code. Extensions and edits: Paul Fishwick.

## Licences
Like the original film it shows openly licensed pictures and is therefore under CC BY-SA 4.0 (see `NOTICE.md`). Voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache 2.0. Instruments: MuseScore General, MIT. An unofficial model, not connected with The Biltmore Company.
