Scripts that took patterns and measurements from the free-licensed photographs in ref/photos/int. They are kept as a record of the method; each was run by hand from the project folder and writes into out/trace/ (create it first).
Order and results:
- Crimson and blue damask (int 157, CC0): damrect (straighten the wall), damtile3 (average the repeats with their mirror image), dammask3 (classify), damfin -> src/tex/data/crimdam.png
- Tyrolean wallpaper (int 393, CC0): georect, geotile -> src/tex/data/tyrpap.png
- Painted stove (int 392, 393, CC0): stovefit (camera from the tile grid, one tile = .274 m), stove_rect, stove_paint2, stove_fin2 -> src/art/tyrstove.webp
- Armchair damask (int 390, CC BY-SA 2.0): chairdam, chairdam2 -> src/art/tyrdam.webp
- Printed coverlet (int 394, CC0): cov1, cov2 -> src/art/tyrcov.webp
- Engravings (int 391, 392, CC0): prints -> src/art/kauf1..7.webp
- Paisley of the Damask Room (int 155, CC0): cam155, lat, pais .. pais6 -> src/art/dam_paisley.webp
- Measuring with a solved camera: floorpt (points on the floor), wallpt (points on the stove wall), mitre (profile of a cornice from its mitre in a corner: the ray meets the plane at 45 degrees), parq (parquet seen from above), body
- Inlay of the Claude Room's mirror and chest (int 147, CC0): claudemarq -> src/art/marq_claude.webp (1 pixel = 1 mm)
- rug_tyrol.txt: how the rug of the Tyrolean room was put together from int 390 and 392
- Two portraits by Sargent (Hunt, Mrs. Bacon) toned down after the painting as it hangs (int 344, CC0): scanfit -> src/art/sargent_hunt.webp, sargent_bacon.webp
