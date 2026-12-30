# Pictures, stand-ins and guesses

Everything in the house is drawn by code, except flat pictures of works in the public domain (paintings, prints, tapestries, the Library ceiling). Every downloaded picture has a line in `docs/art_sources.tsv` (name, museum or archive, title, licence, address). Terrain and roof heights come from public USGS laser scans, paths and roads from OpenStreetMap (ODbL, needs a credit line; it stands in the page's Help and on its credits page).

## Works straightened out of photographs
The works are old and in the public domain. The photographs carry their own licence; the public page names their authors and licences (`src/site/photos.json`, shown by `credits.html`). Script: `tools/rectify.py`. Photo numbers: `docs/photos.tsv`, set `int`.

| picture | work | photo | licence of the photo |
|---|---|---|---|
| monet_belle, monet_strada | Claude Monet, two canvases of the collection | 304 | CC BY-SA 2.0 |
| tap_prudence | Triumph of Prudence, Brussels, about 1530 | 186 | CC0 |
| tap_faith | Triumph of Faith, Brussels, about 1530 | 109 | CC BY-SA 2.0 |
| tap_vulcan1 | Vulcan and Venus series, Flemish, 16th century | 023 | CC0 |
| tap_vulcan2 | the same series | 060 | CC BY-SA 4.0 |
| hood1, hood2 | painted coats of arms on the Gallery's chimney hoods | 187, 188 | CC0 |
| minstrel1-5 | painted panels under the Banquet Hall's organ gallery | 027, 024 | CC0 |
| bq_frieze, bq_pil | carved frieze over the triple fireplace (as a flat picture) | 031 | CC0 |
| lib_ceiling | Pellegrini, The Chariot of Aurora | 270, 271 | CC0 |
| lib_mantel | tapestry over the Library's fireplace | 271 | CC0 |
| commodore | portrait over the Breakfast Room's fireplace | 061 | CC BY-SA 4.0 |
| tyrstove | painted tiles of the stove in the Tyrolean Chimney Room (a few hidden stems completed from other tiles) | 392, 393 | CC0 |
| tyrcov | printed coverlet in the same room | 394 | CC0 |
| tyrdam | damask of the armchairs in the same room | 390 | CC BY-SA 2.0 |
| kauf1-7 | round and oval engravings in the same room | 391, 392 | CC0 |
| rug_tyrol | rug in the same room | 390, 392 | CC BY-SA 2.0, CC0 |
| tap_stair | fragment of an early 16th-century tapestry with the Holy Family, on cords beside the Grand Staircase | 214 | CC0 |
| dam_paisley | paisley cloth of bed, chaise and curtains in the Damask Room | 155 | CC0 |
| marq_claude | inlay of the mirror and the chest of drawers in the Claude Room (one half of each symmetrical piece, mirrored) | 147 | CC0 |
| dam_market | Richard Earlom, A Vegetable Market, mezzotint (Cleveland Museum of Art 1948.147; which print really hangs there is not known) | - | CC0 |

Wall patterns traced from photographs and stored as masks in `src/tex/data`: `crimdam` (crimson damask, and in blue `clwp` for the Claude Room: photo 157, CC0; colours of the blue one from 147 and 148, CC0), `tyrpap` (Tyrolean Chimney Room, photo 393, CC0). The scripts of all these tracings are kept in `tools/trace`.

Carving under the staircase dome, stored as relief (height maps, no pictures): one leaf of the ring (`tools/ringleaf.py` → `src/kit/ringleaf.js`), one length of the acanthus frieze and one spandrel (`tools/frieze.py` → `src/kit/friezeleaf.js`), each averaged out of several repeats in photos 210 and 213, CC0.

`lib_ceiling`: the photographs do not show the north lunette and the clouds in the west; both were completed after the rest.

## Drawn by code
All rugs (`src/tex/rugs.py`; `clmahal`, the carpet of the Claude Room, follows the straightened floor of photo 144), the inlay of the Music Room's cabinet (`marq_music`, `tools/marq.py`, after photo 313), wallpapers and cloths (`src/tex/make.py`), the relief in the Breakfast Room (`reliefs.py`), the globe's map (`world.py`, from general knowledge), the carved inscriptions (`inscr.py`), the Halloween Room murals `mu_*` (`murals.py`; own paintings after the subjects of the originals from the 1920s). Also drawn after photographs, each by a script of its own in `src/tex`: veneers and inlay (`marq.py` bed_head and bed_foot, `flame.py` flame_in and flame_out, `ivory.py` ivory, `boulle.py` boulle, `oakinlay.py` oakinlay), `canework.py`, pearltop and grospoint (`musicroom.py`), muspaint (`muspaint.py`), `jasper.py`, `hawthorn.py`, vinecloth (`vinecloth.py`), the flag (`flag.py`), the runner of a long table (`persflor.py` hallrun), cloths and velvets (`velvet.py`, `purple.py`, `crimson.py`, `clvel.py`, `rosedam.py`, `verdure.py`, `floral.py`), wall patterns (`guestrooms.py`).

## Stand-ins (the real work is not free, or no free picture was found)
| place | in the house | in the model |
|---|---|---|
| second-floor Living Hall | Stone Roberts, portrait of the Cecil family (1990s, copyrighted) | `raph1`, an old master print |
| Library | painted panel in the lid of the Italian chest | `claude5`, a landscape by Claude Lorrain |
| basement stair hall | print after the Sistine ceiling | `view9` |
| service stair | group print | `hogarth1` |
| guest rooms, corridors | prints and photographs that cannot be identified | prints of the right kind and date from Cleveland and Chicago |

## Sculpture
Carved figures are modelled freely after photographs, always draped: entrance lions and their pedestals, bronze torches beside the door, garden jars, terracotta figures, child figures and the wall mask on the South Terrace, the Library's mantel figures and andirons, the two saints of the stair tower (Joan of Arc, St Louis), dormer figures and coats of arms, loggia capitals and arabesque panels, the lion masks and torches of the organ wall, beasts and lunettes of the south pavilion, corbels, beasts and basin trough of the Winter Garden front, hoods' leaf fields, the fountain group.

Claude Room: relief of the marble chimneypiece (vines, trophies, owls; `src/kit/claudeset.js`, photos 146 and 148), ivory masks and brass lion heads of chest and mirror (`src/kit/claudemarq.js`, photos 144 and 147).

Second Floor Living Hall: the family portrait there is a modern work; a painted portrait in the same format hangs in its place (`port7`). The carpets, cloths and marbles added on December 27 and 28, 2026 (`bijar`, `smyrna`, `louis15`; `louis`, `louisb`, `fandam`, `persfl`, `mvel`, `breche`) are code drawings after photographs.

## Furnished or placed by guess
- Damask Room: which prints hang there, the contents of the right-hand night table, the palm and the fern. Claude Room: the south wall east of the window, the fern; the doors' far sides. Tyrolean Chimney Room: desk and cane chair at the window, small things on the commode. Christmas decorations in the photographs are left out everywhere.
The page says so in the room's text (`GUESS` in `src/view/about.js`).
- Whole sub-basement (-8.5 and -9.34), direction of the steps at the Music tower and below the north-west service stair.
- Fourth floor: roof lobby and the way from the roof into the gallery, exact shape and stair of the Observatory gallery, its small south windows, part of the servants' hall furniture, the closet beside the Model Room and what is in it, the organ loft.
- Third floor of the bachelors' wing (level 9.5 from the window sills) and all twelve bachelors' chambers.
- Sheraton and Chippendale Rooms: the places of the pictures follow film frames, the pictures themselves are stand-ins (both Sheraton portraits, the landscapes, the small portrait over the Chippendale fire: there the films show Renoir's *Young Algerian Girl*, which this model already hangs in the Breakfast Room).
- Louis XVI Room: side of the fireplace and the pictures. Lady's maid's, sewing and housekeeper's rooms: which rooms they were. Details in `ROOMS.md`, section "Film frames".
- Guest rooms never shown: Old English, Walnut, Gainsborough, Hoppner, Balcony and tower rooms.
- Doors: from Mr Vanderbilt's bath to the terrace porch, the low door to the organ gallery, which lights of the Library's south windows open, the cupboard under the basement stair.
- Steps of the front loggia's arm, stone casing under the hidden stair, inside of the Library's door to the loggia, boxed stair to the half storey, end angle of the Library's spiral stair, height of the door between Library and Gallery.
- Outside: north gable of the Banquet Hall as a twin of the photographed south one, rear of the entrance tower's crown and of the turret, sides of the slated roof hut, rear faces of the chimneys, lantern over the north-west service stair, order of the reliefs in the lunettes, east face of the carriage porch, its second lantern and gates, sides, railing and end steps of the raised walk, slit windows on the west faces of the Music tower's base, vault of the terrace porch, stable wing windows.
- The reading WAGNER on the northern composer's tablet (GOUNOD can be read on the photograph).
