# Research log (facts the model is built on)

## Sources
The folder `ref/` is not part of the repository. Nothing in it is needed to build the house, only to measure it again. The photographs are listed in `docs/photos.tsv`.
- `ref/plans/pl1.png` main floor + basement + sub-basement, `ref/plans/pl2.png` 4th + 3rd + 2nd floors (1170 x 2000 px; as-built plans, labelled).
  From the Randwulf / HogwartsCampus page (archived). Used for facts (positions, sizes, names); the drawings themselves are not in the model.
- `ref/lidar/house.npz` USGS 3DEP laser scan NC_Phase5_Buncombe_2017 (public domain), 3.87 M points, 170 m around the house.
- `ref/lidar/planH.npy` roof heights resampled to plan pixels (row = py-20, col = px-20, metres NAVD88).
- `ref/nhl/BN1835.txt` National Historic Landmark nomination 2005 (text), description of house at lines 1440-1720, gardens after.
- `ref/loc/` Library of Congress, Hunt office drawings (public domain). Most plans there are the 1888-89 smaller scheme, NOT the built house.
- `ref/osm.json` OpenStreetMap footprints (ODbL) for grounds.

## Coordinates (fitted, IoU check in ref/lidar/register.png)
Plan pixel -> house metres (three.js axes, right-handed):
  X (north +) = (px - 517) * 0.1088
  Z (east, out of the front, +) = (py_main - 283) * 0.1072
  Y up, Y = 0 at main-floor finished level = 682.65 m NAVD88.
Row offsets: main 0; second py = main + 1347; third + 662; fourth + 0 (pl2.png); basement + 660; sub-basement + 1348 (pl1.png).
House axis is rotated -15.95 deg from east (front faces about azimuth 106 deg, ESE).
Laser scan <-> plan: v = -60.42 + 0.1088*px, u = -103.98 + 0.1072*py (rotated axes).

## Heights (Y metres, from the scan)
drive -1.1 | front terrace -0.65 | library terrace / winter-garden terrace -0.1 | south terrace -3.36 | stable court -1.3 |
kitchen courtyard -4.97 | ground west of house -11.2 | loggia roof deck / winter garden flat roof +6.6..6.9 |
stair-tower roof +21 | gallery ridge +21.5 | main hall ridge +23.5 | banquet ridge +24.9 | library ridge +25.5 |
rear tower peaks +31 | front tower peak +34.9 | porte cochere ridge +17
Working floor levels: sub-basement -8.5, basement -4.95, main 0, second +7.0, third +12.1, fourth +16.6 (102 steps main to fourth).

## Grand Staircase and its dome (solved cameras of photographs 114, 198, 205, 209, 210, 213, 214)
Axis of the domed room: px 422.5, py 373.4 (`DOME` in `src/plan/sttower.js`); the round tower outside is centred at 422.2, 370.7 and the copper dome stands over the room's axis. Steps: 16 + 28 + 29 + 29 = 102, main floor to fourth.
Dome, heights above the main floor: cornice 19.44, ring with sixty leaves: underside 20.105, inner lip r 1.78 m; eight ribs, half as wide above the ring (from r 2.155 m); inner vault up to 21.90; eight bosses at r .945, ball centres 21.53; pendant r .287, collar at 21.16; iron cup of the chandelier's rod 20.74. Frieze repeats every 9.4 degrees. Eight shafts between the arches stand on corbels.
Known difference: the floors at 12.1 and 16.6 are about .5 m higher than in reality against the outside windows; the three highest stair windows therefore end lower under their hoods than in photographs 209 and 213.
