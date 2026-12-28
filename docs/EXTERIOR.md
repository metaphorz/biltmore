# Outside and heights: values as built

These values replace the early measurements further down. They come from the public laser scan and from photographs with a solved camera (`ref/photos/cams`, `tools/pcam.py`). Metres, Y = 0 main floor (682.65 m above sea level), px runs south to north, py west to east. The numbers in the files win if they differ: `src/plan/*.js`, `src/rooms/r_*.js`, `dormers.js`, `dormset.js`, `lunette.js`, `chims.js`.

## Levels
| block | 1 | 2 | half | 3 | 4 | up |
|---|---|---|---|---|---|---|
| main halls, gallery, entrance tower, billiard block | 0 | 7.0 | | 12.1 | 16.6 | Observatory gallery 20.2, roof decks 20.0-20.2, stair tower drum 20.9 |
| west block (towers, Salon side) | 0 | 7.0 | | 13.25 | 17.75 | |
| south wing | 0 | 8.7 | | 13.5 | 17.7 | |
| north service wing | 0 | 4.96 | 10.1 (px < 858), 9.2 (px > 859) | 13.25 | | |
| bachelors' wing | 0 | 4.96 | | 9.5 | attic | deck 16.4 |
Basement -4.95, sub-basement -8.5 and -9.34, dry area -10.5. Library balcony 3.8, ceiling 8.3. Organ gallery 7.05. Terrace porch 6.8, loggia terrace 6.62. South pavilion balcony 8.42.
Grounds: forecourt -1.1, front terrace -.65, front loggia -.62 and its arm -.17, Winter Garden terrace -.1, library terrace -.15, South Terrace -2.5, Italian Garden -3.45, kitchen court -4.97, stable court -1.3, carriage porch -1.1.

## Rule for eaves
Cornice top Yc, a course of stone flush with the wall, slates start at Ye, about Yc + .62; the edge stands .13 m outside the wall, the foot of the roof is bell-cast.
Yc / Ye: gallery 11.75 / 12.37; south wing 13.57 / 14.20; den tower 15.55 / 16.20; Salon front 12.97 / 13.60; hall side 13.2 / 13.72; billiard pavilion 13.0 / 13.62; Music and north towers 17.25 / 17.85; Salon rear 14.0 / 14.65; bachelors' and north wings, porch 8.85 / 9.37; bachelors' front px 842-942 5.05 / 5.68.
Ridges: gallery 22.65 (crest 22.93), south wing 24.45 (24.68), hall 22.93, Salon 24.63, Banquet 24.55, billiard 22.1, north and bachelors' wings 16. Crowns: den 26.2, Music 30.5, north tower 30.6, porch 18.15. Crest panels 1.3 x .62 m with the initials G V.

## Entrance tower
Portal half width 1.73, springing 4.03, apex 5.03. Side shafts +-2.585. Second-floor lights 7.75-10.43, third floor 12.52-14.95, eyes in the great arch 15.06-15.57, top windows +-1.16 at 16.77-18.11. Frieze 17.52-18.19, cornice 18.26-19.26, parapet to 20.2. Roof half width -> height: 5.2 20.85, 4.5 22.1, 3.55 25.2, 2.35 28.9, 1.4 31.9; crown and poles 36.5-38.05. Dormer window +-1.0, head 22.6, tip 30.1; pinnacles 25.9.
Turret: strings 3.95, 7.6, 12.4, 16.45, 19.95; frieze 21.3-21.9; cornice 22.4; dome 25.05; cross 25.8; top 27.2.
Small windows of the turret and the top storey (large photograph ext 061): trefoil heads with a sharp step where the lobes meet (`HEAD.tref`, `J` = half width of the step), a drop in the middle of the head, pendants and a leaf cross above the hood (`drop2`, `pend2`, `frz`, `hang2` in `src/rooms/r_tower.js`).
Torches: +-3.64 m from the axis, foot .67-.72, rosette about 2.1, lantern 2.64-3.26, top 3.6, axis about .5 m in front of the wall.

## Edge of the forecourt
Terrace edge py 527.3 at the steps, 529.7 elsewhere; treads -.87 and -1.03, their edges py 531.7 and 536. Blocks beside the steps -.76 to -.80. Lions at px 468 and 565, py 530.7, tops 1.38, plinth .565 wide, pedestal foot .82 m, heads turned to the door. Iron posts stand on the drive, tops .45, chain sag .4 m, 2.66 m apart. Edge wall weathered dark grey. South Terrace: grey gravel (163,160,157) with strips of grass.

## Winter Garden front
Half ellipses springing 3.79, half width of the timber 1.70, top 4.83; strip to 1.80 / 4.965; hood 2.0-2.1, top 5.17-5.30. Transoms 2.38-2.53 and 3.55-3.70. String 5.42-5.78, cornice 7.2-7.6 (nook 7.66). Corbel abacus 3.70. Terrace -.1, balustrade cap .78.
Billiard window: hood returns 3.52-3.73, ogee point about 6.03, cross arms 6.63-6.85, bud 7.3.

## Carriage porch (north-east wing)
Portals: springing 1.73, half width 1.7, hood radius 2.4, returns +-2.34 to +-2.76 at 1.67, crockets at 13, 26, 39, 53 and 67.5 degrees, tip 4.88, cross arms 5.44, cap 5.86. Upper windows 5.77-8.05, transom 6.96-7.12. Plinth top 0. Vault springing 3.5, crown 4.22. Ribs of the ridge every .65 m.

## Music Room tower and west side
Corners (464.2,180.6), (495,211.2). Wide window springing 3.51, crown 4.55, transoms 2.18 and 3.36, hood returns 3.35-3.43 to +-2.6, tip 5.91, leaf cross 6.64. Second floor 7.38-11.23, transoms 9.14 and 10.26; third floor 13.65-16.2; slits -4.25 to -2.48. Lower cornice beside it 12.72-13.2. Terrace porch arch springing 9.25, crown 10.5, tip 11.6.
West loggia: slabs 1.9 m apart, top -.15; half shafts 3.6-5.4; beasts 5.75-6.75; capitals 2.98-3.5; parapet 7.5, deck 6.85. The scan puts the parapet at py 182-189, the model stands .25 m further west.

## North wing and tower of the Breakfast Room, west side (photograph ext 291 of 1895, camera solved from 26 windows, rms .89 px)
Tower of the Breakfast Room: depressed arches outside, crown 4.9, rise 1.04 (w 2.1) and .9 (w 1.8), flat heads inside (`OARCH` in `src/rooms/r_ext.js`). Butler's Pantry: arched window of two lights, .85-4.7. Maids' windows 5.42-7.58. Under the dormer a double window 7.45-8.75, one frame round the windows of two small rooms; the eaves stop on both sides of it. Basement -3.95 to -1.5: the two pantries share one double window (`PAIRS`, `E.pairAround`). One rain pipe between the two rows of maids' windows (px 932.3) and one at each corner.

## Roof hut behind the round platform
Slated, ridge 22.65, stone gable to 23.0, cross 23.8, px 413-428, py 297-329.

## Colours beside the sunlit wall (202,191,177 in photo 061)
Crest (107,143,144), slate (119,132,140), door lamps dark bronze with green, sash timber navy black, walls inside the shade warm beige. Chimneys and gables are the same limestone as the walls, greyed by weather; there is no brick outside.

---
# First measurements (superseded where they differ)

Method: camera of photo ext/061 (3840 px copy in ref/photos/big/ext061.jpg) solved from scan + plan points (tools/camfit.py, residual about 5 px = 0.15 m).
`tools/meas.py name:planeZpy:u,v` turns a photo point into plan px + height Y on a wall plane. Roof profiles: `tools/lq.py sx:px0:px1:py0:py1`.
Y = 0 main floor. All values metres.

## Floor levels
| block | 1 | 2 | 3 | 4 | up |
|---|---|---|---|---|---|
| main (gallery, salon, towers, hall, billiard) | 0 | 7.0 | 12.1 | 16.6 | tower room 20.0 |
| south wing (library, den) | 0 | 8.7 | 13.5 | 17.7 | |
| north service wing (px>805, py 100-182) | 0 | 4.96 | mezz. 8.7, 3rd 12.1 (px 805-885 only) | attic | |
| bachelors' wing (px>843, py>382) | 0 | 4.96 | 10.0 | attic | |
Basement -4.95, sub-basement -8.5. Library ceiling 7.65; library balcony about 3.5-4.4.
Stairs linking blocks: 2nd floor hall -> south wing: flight A (px 208-233, py2 1686-1695) up 11. Flight B beside it (py2 1677-1685, 3 winders + 11) goes DOWN to the library balcony = the hidden stair.
C (px 195-208, py2 1630->1675) from 8.7 up 20 to the 3rd-floor landing 12.1 (py3 992-1010); 8 more steps (py3 1008-1023) up to 13.5. South attic stair px 165-177, py3 960-1018.
Second floor passage px 832-857, py2 1502-1520: 12 steps down from 7.0 to 4.96. Billiard block to bachelors' wing: px 843-865, py2 1738-1748 down to 4.96, py2 1756-1766 up to 3rd.

## Front façade heights
Entrance tower (px 462.6-572, front py 498): plinth to 0.6; door arch opening px 498.4-532, spring 3.7, apex 4.85, outer moulding px 489.7-541, apex 5.29, ogee finial to 7.4; pierced panel px 498.5-532 y 5.86-7.61;
 2nd-floor pair of windows px 502.4-514.9 and 518.1-528.9, y 7.62-10.13 (transom 9.25); 3rd-floor pair y 12.49-14.79 in arched frame px 493-538 apex 15.48+; frame shafts px 493/538 from y 3.7; string 7.57, string 16.62; slit windows px 504.6-511.6, 526.8-533.3 y 16.77-18.1; corbel table 17.6-18.5, cornice to 19.1, balustrade 19.25-20.2, roof foot 20.8;
 dormer window px 506-525 y 20.3-22.7, gable apex 24.6, finial 30.6; pinnacles px 491/539.5 to 25.9; copper crest px 502.6-528.9 from 32.45, rail top 34.97, finials 37.2-38.5 (left with vane).
Domed turret (between stair tower and entrance tower): px 444.6-473.9, small arched windows px 457.5-460.6 at y 3.8-5.1, 7.6-8.8, 12.5-13.8, 16.7-17.9; strings 3.7, 7.4, 12.25, 16.5; cornice 22.4, dome 22.4-24.6, spirelet 26.0, cross 27.2.
Stair tower: corbel table 17.4-18.3, balustrade 19.06-20.18, flat roof 20.5 with low copper dome to 21.6; raking windows, balustrades and canopied statues.
Gallery block front (wall py 333; px 220-380): loggia arches spring 3.27-3.56 (capitals), apex 4.7, plinth of columns to 1.0, base -0.65, string 5.57, string 7.37 (sill), windows px 273.3-289.6 and 343.4-360.3 y 7.39-10.27 (transom 9.3), small window px 253-259 y 7.4-9.1, cornice 11.04-11.45 (slate from 12.0),
 stone dormers px 266.9-295.7 and 337-366: window y 12.33-14.92, shoulders 15.4, gable apex 17.8, finial 19.4; copper dormers px 253, 312, 371 y 16.4-18.8; ridge 22.9 + crest to 24.05; ridge at py 294.
South pavilion front (py 458; px 98-217): string 7.42, string 9.21, balcony (Louis XV) px 131-180 floor 8.45, rail 9.25, corbel to 7.9; window px 141.6-166.6 y 9.25-12.13, arch apex 12.83; cornice 13.15-14.2; dormer px 129-176.5: window px 140.7-165.5 y 14.28-16.7 three lights, gable 18.6, finial 23; balustrade in front y 13.6-14.3 px 126-181 with seated beasts; ground windows px 186.4-196.2 (and mirror px 113-126) y 0.73-3.61 with ogee head to 4.6; hip apex px 156 y 25.7.
Winter Garden front (py 457): arches px 596-629 and 636-668 (large, 3 lights) and px 575-589, 674-698 (small, 2 lights); spring 3.8, glass apex 5.0, moulding 5.35; string 5.9; parapet 7.61; terrace balustrade top 0.57, floor -0.1; dark downpipes on the piers.
Glass roof: base 7.45 (px 571-690), lower slope to 9.76 (px 615-655), clerestory 9.76-10.78, eave px 600-672, cap to 13.3, finial 15.8.
Nook window (py 485): px 711.9-732.2, sill 0.75, apex 5.21. String 5.97, top 7.66.
Billiard pavilion front (py 498; px 735-845): sill 0.71, big window px 774.9-807.5, spring 3.74, apex 5.13, hood finial 6.83; string 7.52; window px 782.7-798.9 y 7.59-10.4; cornice 12.3-13.58; dormer px 777.4-805.2 window y 12.49-15.0, gable 17.9, finial 19.5; hip ridge 22.9 (py 403-443).
Salon block front (wall py 210): windows px 687.5-703.7, 603-622 y 7.51-10.22; narrow px 719.8-727.3, 578-585 same; cornice 12.49-13.34; dormers y 12.31-14.87, shoulders 15.85, finial 19.1; copper dormers y 17.6-20.3 (px 578, 651, 713).

## Roofs (scan)
Salon: ridge py 152, crest 25.9 (slate top 25.0); eaves py 97 at 17.6-18, py 214 at 13.5. Gallery: ridge py 294, crest 24.05; rear wall top at py 244 flat 17-18 then slope. Main hall block: ridge along px 515, py 227-400, crest 24.0.
Banquet: ridge px 804, 25.5; eaves about 18.3 at px 750 and 857; end gables with chimneys 29.2 at py 170-196 and 374-396. Billiard ridge px 790, 22.9.
Library block: ridge along py 266-366 at px 140-155, 23.2 (crest), hips; chimneys 28.7 (px 145, py 227-251), 28.6 (px 145, py 374-396), 26.7 (px 207-223, py 304-336 and px 318, py 201-233 is 26.7 too), 26.5 (px 375, py 316-332), 28.6 (px 382-440?, py 134-156).
Salon chimneys 30.65 at px 554-580 and 690-716, py 122-162. North tower tip 33.2 (px 755, py 130). Front tower 34.97 deck rail.

## Look
Buff limestone ashlar, moulded strings; blue-grey slate; verdigris copper crests, hips and small dormers; stone dormers with crocketed gables; tall panelled chimneys with tracery heads.
Stair tower many-sided, raking pierced balustrades, canopied statues on the shafts. Loggia: carved columns with diamond pattern. Library terrace: pierced balustrade, double stair to the South Terrace, wisteria arbour.
Den tower and west side: battered rock-faced base. West loggia 4 arches + balcony; salon balcony on big brackets (photo ext 064, 082).
Marble lions either side of the entrance steps, two big green lamp standards, iron bollards and chains, pots with palms, marble basin on the winter-garden terrace, round well-head on the south part of the terrace.
Great lawn: esplanade with round pool (photo 061, 075), tulip trees both sides, Rampe Douce at the far end, Diana vista above it.
