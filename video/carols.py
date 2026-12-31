"""carols.py : the music of the night film: old carols (all long in the public domain) set for a small orchestra, timed to out/night/timeline.json,
played by the machinery of tools/film/score.py.   FILMOUT=out/night out/film/venv/bin/python video/carols.py [--check]"""
import os, sys
os.environ.setdefault('FILMOUT', 'out/night'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'film'))
import score as Z
from score import *
I['organ'] = (19, -27, .60, .05, 5200, 's'); I['bells'] = (14, -36, .55, .15, 6000, 'p')
for k in ('organ', 'bells'): EV[k] = []; CC[k] = []
bars = lambda t, a, b=None: ' | '.join(t.split('|')[a:b])

# 'pick' is the bar before the tune, with its upbeat
NOW = 'F#4:.5 E4:.5'; NOWpick = 'r:2 ' + NOW     # The First Nowell (England, printed 1833)
NOW1 = 'D4:1.5 E4:.5 F#4:.5 G4:.5 | A4:2 B4:.5 C#5:.5 | D5 C#5 B4 | A4:2 B4:.5 C#5:.5 | D5 C#5 B4 | A4 B4 C#5 | D5 A4 G4 | F#4:2 F#4:.5 E4:.5'; cNOW1 = 'D | D | G A G | D/F# | Bm F#m G | D G A | D D A7 | D'
NOW2 = 'D4:1.5 E4:.5 F#4:.5 G4:.5 | A4:2 D5:.5 C#5:.5 | B4:2 B4 | A4:3 | D5 C#5 B4 | A4 B4 C#5 | D5 A4 G4 | F#4:3'; cNOW2 = 'D | D/F# | G | D | Bm F#m G | D G A | D D A7 | D'
ANG1 = 'A4 A4 A4 C5 | C5:1.5 Bb4:.5 A4:2 | A4 G4 A4 C5 | A4:1.5 G4:.5 F4:2'; cANG1 = 'F | C7 F | F C F F/A | F C7 F F'   # Angels We Have Heard on High (France)
ANG2 = 'C5:2 D5:.5 C5:.5 Bb4:.5 A4:.5 | Bb4:2 C5:.5 Bb4:.5 A4:.5 G4:.5 | A4:2 Bb4:.5 A4:.5 G4:.5 F4:.5 | G4:1.5 C4:.5 C4:2 | F4 G4 A4 Bb4 | A4:2 G4:2'; cANG2 = 'F Dm | Gm C | F Dm | C | F C F Gm7 | F/C C7'
WEN = 'G4 G4 G4 A4 | G4 G4 D4:2 | E4 D4 E4 F#4 | G4:2 G4:2'; cWEN = 'G G G D | G G D D | C G C D | G'     # Good King Wenceslas (Piae Cantiones, 1582)
WEN2 = 'D5 C5 B4 A4 | B4 A4 G4:2 | E4 D4 E4 F#4 | G4:2 G4:2 | D4 D4 E4 F#4 | G4 G4 A4:2 | D5 C5 B4 A4 | G4:2 C5:2 | G4:4'; cWEN2 = 'G Am G D | G D G G | C G C D | G | G G C D | G G D D | G Am G D | G C | G'
TAN = 'F4:.75 F4:.25 F4:1.5 G4:.5 | A4:.75 A4:.25 A4:1.5 A4:.5 | G4:.5 A4:.5 Bb4 E4 | G4 F4 r:.5 '; cTAN = 'F | F/A | Gm C7 | F'     # O Tannenbaum (old German tune)
TAN2 = 'C5:.5 A4:.5 D5:1.5 C5:.5 | C5:.75 Bb4:.25 Bb4:1.5 Bb4:.5 | Bb4:.5 G4:.5 C5:1.5 Bb4:.5 | Bb4:.75 A4:.25 A4:1.5 C4:.5'; cTAN2 = 'F Dm | Gm7 | C7 | F'
TANN = 'r:2.5 C4:.5 | ' + TAN + 'C4:.5 | ' + TAN + 'C5:.5 | ' + TAN2 + ' | ' + TAN + 'r:.5'; cTANN = ' | '.join(['F', cTAN, cTAN, cTAN2, cTAN])
ADE = 'D5:2 C5 B4 | C5:2 B4:2 | A4 B4 G4 A4 | F#4:1.5 E4:.5 D4 G4 | G4 F#4 G4 A4 | G4:2 D4 B4 | B4 A4 B4 C5 | B4:2 A4 B4 | C5 B4 A4 G4 | F#4:2 G4 C5 | B4:2 A4:1.5 G4:.5 | G4:4'; cADE = 'G G Am G | Am G | D G Em D | D D D G | G D G D | G | G D G C | G G D G | C G D Em | D D Em C | G/D D7 | G'  # Adeste fideles (Wade, 1751)
MAN = 'C5:1.5 Bb4:.5 A4 | A4 G4 F4 | F4 E4 D4 | C4:2 C4 | C4:1.5 D4:.5 C4 | C4 G4 E4 | D4 C4 F4 | A4:2 C5 | C5:1.5 Bb4:.5 A4 | A4 G4 F4 | F4 E4 D4 | C4:2 C4 | Bb4:1.5 A4:.5 G4 | A4 G4 F4 | G4 D4 E4 | F4:3'; cMAN = 'F | F C F | Bb C Bb | F | C7 | C | Bb F F | F | F | F C F | Bb C Bb | F | C7 | F C F | Gm7 Gm7 C7 | F'   # Away in a Manger (Murray, 1887)
DEC = 'C5:1.5 Bb4:.5 A4 G4 | F4 G4 A4 F4 | G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 | F4 E4 F4:2'; cDEC = 'F F F C | F C F F | C7 F | F/C C7 F F'      # Deck the Halls (Wales, 16th c.)
DEC2 = 'G4:1.5 A4:.5 Bb4 G4 | A4:1.5 Bb4:.5 C5 G4 | A4:.5 B4:.5 C5 D5:.5 E5:.5 F5 | E5 D5 C5:2 | C5:1.5 Bb4:.5 A4 G4 | F4 G4 A4 F4 | D5:.5 D5:.5 D5:.5 D5:.5 C5:1.5 Bb4:.5 | A4 G4 F4:2'; cDEC2 = 'C7 | F F F C | Am G7 | C G C C7 | F F F C | F C F F | Bb F | F/C C7 F F'
BET = 'r:3 A4 | A4 A4 G#4 A4 | C5 Bb4 D4 G4 | F4 E4:.5 F4:.5 G4 C4 | A4:3 A4 | A4 A4 D5 C5 | C5 Bb4 D4 G4 | F4 E4:.5 F4:.5 A4:1.5 G4:.5 | F4:4'; cBET = 'F | F F Bdim F | F Gm Gm Gm | F/C F C7 C7 | F | F F Dm F | F Gm Gm Gm | F/C F F C7 | F'  # O Little Town of Bethlehem (Redner, 1868)
MID = 'A4:1.5 Bb4:.5 C5 A4 | G4:2 F4:2 | G4:1.5 A4:.5 G4 D4 | G4:4 | A4:1.5 Bb4:.5 C5 A4 | G4:2 F4:2 | G4 A4 G4:1.5 F4:.5 | F4:4'; cMID = 'F | C Dm | Gm | C7sus C7 | F/A | C Dm | Gm F C7 C7 | F'   # In the Bleak Midwinter (Holst, 1906)
GOD = 'E4 B4 B4 A4 | G4 F#4 E4 D4 | E4 F#4 G4 A4 | B4:3 E4'; cGOD = 'Em Em Em Am | Em Bm C G | C D Em Am | B B B Em'     # God Rest You Merry (England, 18th c.)
HAR = 'C4 F4 F4:1.5 E4:.5 | F4 A4 A4 G4 | C5 C5 C5:1.5 Bb4:.5 | A4 G4 A4:2 | C4 F4 F4:1.5 E4:.5 | F4 A4 A4 G4 | C5 G4 G4:1.5 E4:.5 | E4 D4 C4:2'; cHAR = 'F | F F F C | F/A | F C F F | F | F F F C | C | C G C C'  # Hark! the Herald (Mendelssohn, 1840)
JOY = 'D5 C#5:.75 B4:.25 | A4:1.5 G4:.5 | F#4 E4 | D4:1.5 A4:.5 | B4:1.5 B4:.5 | C#5:1.5 C#5:.5 | D5:1.5 D5:.5 | D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 D5:.5 | D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 F#4:.5 | F#4:.5 F#4:.5 F#4:.5 F#4:.25 G4:.25 | A4:1.5 G4:.25 F#4:.25 | E4:.5 E4:.5 E4:.5 E4:.25 F#4:.25 | G4:1.5 F#4:.25 E4:.25 | D4:.5 D5 B4:.5 | A4:.75 G4:.25 F#4:.5 G4:.5 | F#4 E4 | D4:4'
cJOY = 'D A | D | D A | D | G | A | D | D | D | D | D | D | D | A7 | A7 | D G | D/A | D/A A7 | D | D'      # Joy to the World (Mason, 1839)
JIN = 'E5 E5 E5:2 | E5 E5 E5:2 | E5 G5 C5:1.5 D5:.5 | E5:4 | F5 F5 F5:1.5 F5:.5 | F5 E5 E5 E5:.5 E5:.5 | E5 D5 D5 E5 | D5:2 G5:2 | E5 E5 E5:2 | E5 E5 E5:2 | E5 G5 C5:1.5 D5:.5 | E5:4 | F5 F5 F5:1.5 F5:.5 | F5 E5 E5 E5:.5 E5:.5 | G5 G5 F5 D5 | C5:4'; cJIN = 'C | C | C | C | F | F C C C | D7 | G G G7 G7 | C | C | C | C | F | F C C C | G7 | C'   # Jingle Bells (Pierpont, 1857)
SIL = 'G4:1.5 A4:.5 G4 | E4:3 | G4:1.5 A4:.5 G4 | E4:3 | D5:2 D5 | B4:3 | C5:2 C5 | G4:3 | D5:2 D5 | F5:1.5 D5:.5 B4 | C5:3 | E5:3 | C5 G4 E4 | G4:1.5 F4:.5 D4 | C4:3 | C4:3'; cSIL = 'C | C | C | C | G7 | G7 | C | C | G7 | G7 | C | C | C | G7 | C | C'   # Silent Night (Gruber, 1818)
PZ = ((0, .2, 0), (2, .2, 7))

def build():
    # 1  over the dark lawn to the lit house
    S = Sec(.7, s('hall') - .5, 17, 3, 8, dyn=ramp((0, .8), (5, .92), (9, 1.0), (13, 1.16), (17, .95))); P = prog('D | ' + cNOW1 + ' | ' + cNOW2, 3); N = mel(NOWpick + ' | ' + NOW1 + ' | ' + NOW2)
    line(S, 'felt', mel(NOWpick + ' | ' + NOW1), 0, .56); arp(S, 'felt', P[:prog_n(cNOW1, 3) + 1], WZ, .5, 0, .30, 38, 74); pad(S, 'strings', prog(cNOW1, 3), 1, 54, 69, 3, .32); bass(S, 'bass', prog(bars(cNOW1, 4), 3), 5, .34)
    line(S, 'violins', mel(NOW2), 9, .56); arp(S, 'piano', prog(cNOW2, 3), WZ, .5, 9, .34, 38, 76); pad(S, 'low', prog(cNOW2, 3), 9, 50, 67, 3, .44); bass(S, 'bass', prog(cNOW2, 3), 9, .46); line(S, 'glock', mel('r A5 D6 | r:3 | r:3 | r A5 D6 | r:3 | r:3 | r:3 | r A5 D6'), 9, .22)
    # 2  hall and Winter Garden
    S = Sec(s('hall') - .5, s('billiard') - .35, 16, 4, 4, .04, .12, dyn=ramp((0, .86), (4, .92), (8, 1.0), (13, 1.08), (16, .8)))
    line(S, 'clar', mel(ANG1), 0, .52); line(S, 'flute', mel(ANG1), 4, .50); C = cANG1 + ' | ' + cANG1; arp(S, 'harp', prog(C, 4), [0, 2, 4, 5], 1, 0, .44, 43, 80); pad(S, 'strings', prog(C, 4), 0, 53, 70, 3, .32); bass(S, 'pbass', prog(C, 4), 0, .46, ((0, .9, 0),))
    line(S, 'violins', mel(ANG2 + ' | A4:4 | F4:4'), 8, .54); C = cANG2 + ' | Dm Bb | C7sus F'; line(S, 'horn', mel('A3:4 | Bb3:2 G3:2 | A3:4 | G3:4 | F3:2 A3:2 | C4:2 Bb3:2 | A3:2 Bb3:2 | C4:4'), 8, .36); arp(S, 'harp', prog(C, 4), RIV, .5, 8, .38, 43, 82); pad(S, 'low', prog(C, 4), 8, 50, 67, 3, .40); bass(S, 'bass', prog(C, 4), 8, .42)
    # 3  Billiard and Smoking Room: the page and his king, on light feet
    S = Sec(s('billiard') - .35, s('banquet') - 1.0, 17, 4, 4, .03, dyn=ramp((0, .9), (8, 1), (17, .84))); C = cWEN + ' | ' + cWEN + ' | ' + cWEN2
    line(S, 'clar', mel(WEN), 0, .54); line(S, 'bassoon', mel(WEN, -12), 4, .54); line(S, 'clar', mel(bars(WEN2, 0, 4)), 8, .54); line(S, 'flute', mel(bars(WEN2, 4), 12), 12, .42); line(S, 'bassoon', mel(bars(WEN2, 4), -12), 12, .44); bass(S, 'pizz', prog(C, 4), 0, .50, ((0, .25, 0),), 40); chug(S, 'guitar', prog(C, 4), ((0, .8),), 0, .40); pad(S, 'strings', prog(C, 4), 0, 55, 70, 3, .22)
    # 4  Banquet Hall: the tree
    S = Sec(s('banquet') - .9, s('organ') - .5, 17, 3, 4, .05, .10, dyn=ramp((0, .84), (4, .92), (9, 1.05), (13, 1.18), (17, .95))); P = prog(cTANN, 3)
    line(S, 'horn', mel(TANN), 0, .58); line(S, 'violins', mel('r:2.5 C5:.5 | ' + TAN2 + ' | ' + TAN + 'r:.5'), 8, .58); pad(S, 'low', P, 0, 48, 66, 4, .44); bass(S, 'bass', P, 0, .48); arp(S, 'harp', P, WZ, .5, 0, .36, 41, 77); line(S, 'glock', mel('r:3 | r C6 F6 | r:3 | r:3 | r C6 A5'), 0, .24); line(S, 'glock', mel('r C6 F6 | r:3 | r:3 | r C6 F6'), 13, .24); roll(S, 23, 4, 41, .08, .34); note('timp', S.t(27), S.t(30), 41, .44)
    # 5  the organ on the gallery
    S = Sec(s('organ') - .5, s('breakfast') - .4, 12, 4, 4, .04, .16, dyn=ramp((0, .82), (4, .92), (8, 1.05), (10, 1.15), (12, .9))); P = prog(cADE, 4)
    line(S, 'organ', mel(ADE), 0, .56); pad(S, 'organ', P, 0, 50, 66, 3, .40, 0); bass(S, 'organ', P, 0, .46, ((0, 1.0, 0),), 36, 0); line(S, 'violins', mel(bars(ADE, 8)), 8, .46); pad(S, 'low', prog(bars(cADE, 4), 4), 4, 50, 67, 3, .34); bass(S, 'bass', prog(bars(cADE, 4), 4), 4, .44); roll(S, 42, 2, 38, .10, .36); note('timp', S.t(44), S.t(47), 43, .44)
    # 6  Breakfast Room and Salon: chamber music
    S = Sec(s('breakfast') - .4, s('music') - .5, 17, 3, 4, .04, .12, tr=2, dyn=ramp((0, .9), (9, 1), (17, .85))); P = prog('F | ' + cMAN, 3)
    line(S, 'violin', mel('r:2 C5 | ' + bars(MAN, 0, 8), 2), 0, .52); line(S, 'flute', mel(bars(MAN, 8), 2), 9, .50); line(S, 'cello', mel('F3:3 | A3:3 | F3:3 | Bb3:3 | A3:3 | G3:3 | E3:3 | F3:3 | F3:3 | A3:3 | F3:3 | Bb3:3 | A3:3 | E3:3 | F3:3 | G3:2 C3 | F3:3', 2), 0, .42); chug(S, 'pizz', P, ((0, .5), (1, .9), (2, .8)), 0, .30, 55, 70); pad(S, 'strings', P, 0, 55, 70, 3, .24)
    # 7  Music Room: someone at the piano
    S = Sec(s('music') - .4, s('gallery') - .3, 16, 4, 4, .05, .2, dyn=ramp((0, .92), (8, 1.02), (13, 1.1), (16, .85))); C = ' | '.join((cDEC, cDEC, cDEC2)); line(S, 'piano', mel(' | '.join((DEC, DEC, DEC2))), 0, .56); line(S, 'piano', mel(bars(DEC2, 4)), 12, .32, 1); arp(S, 'piano', prog(C, 4), [0, 2, 1, 2], .5, 0, .32, 36, 66)
    # 8, 9  Tapestry Gallery, Library
    S = Sec(s('gallery') - .3, s('library') - .5, 9, 4, 4, .05, .10, dyn=ramp((0, .86), (5, .98), (9, .95))); P = prog(cBET, 4)
    line(S, 'oboe', mel(BET), 0, .50); arp(S, 'harp', P, [0, 2, 3, 4], 1, 0, .42, 41, 79); pad(S, 'strings', P, 0, 53, 68, 3, .34); bass(S, 'bass', P, 0, .36)
    S = Sec(s('library') - .5, s('secret') - .2, 8, 4, 4, .06, .18, dyn=ramp((0, .95), (4, 1.08), (8, .82))); P = prog(cMID, 4)
    line(S, 'cello', mel(MID, -12), 0, .64); arp(S, 'guitar', P, RIV, .5, 0, .42, 41, 72); pad(S, 'strings', P, 0, 57, 74, 3, .36); bass(S, 'bass', P, 0, .40)
    # 10  the stair in the wall, on tiptoe
    S = Sec(s('secret') - .2, s('landing') - .5, 13, 4, 4, .03, .12, dyn=ramp((0, .84), (5, .95), (9, 1.0), (13, .85))); C = ' | '.join(('Em', cGOD, cGOD, cGOD))
    bass(S, 'pizz', prog(C, 4), 0, .50, ((0, .25, 0),), 40); line(S, 'bassoon', mel('r:3 E4 | ' + GOD, -12), 0, .52); line(S, 'clar', mel(GOD), 5, .50); line(S, 'flute', mel(bars(GOD, 0, 3) + ' | B4:4', 12), 9, .36); line(S, 'bassoon', mel('E3:4 | E3:2 C3:2 | C3:2 E3:2 | B2:4'), 9, .40); pad(S, 'strings', prog(C, 4), 0, 54, 70, 3, .22)
    # 11  the family's own hall
    S = Sec(s('landing') - .5, s('mrv') - .4, 17, 3, 4, .06, .14, dyn=ramp((0, .9), (8, 1.04), (13, 1.1), (17, .85))); P = prog('D | ' + cNOW1 + ' | ' + cNOW2, 3)
    line(S, 'violins', mel(' | '.join((NOWpick, NOW1, NOW2))), 0, .54); pad(S, 'low', P, 0, 50, 67, 3, .42); bass(S, 'bass', P, 0, .42); arp(S, 'piano', P, WZ, .5, 0, .30, 38, 74); line(S, 'cello', mel('F#3:3 | D3:3 | F#3:3 | G3 A3 B3 | A3:3 | D3 C#3 D3 | F#3 G3 A3 | F#3:2 E3 | D3:3 | F#3:3 | A3:3 | B3:3 | A3:3 | D3 C#3 D3 | F#3 G3 A3 | F#3:2 E3 | D3:3'), 0, .36)
    # 12, 13  his room, the oak room; her room
    S = Sec(s('mrv') - .4, s('mrsv') - .4, 9, 4, 4, .05, .14, tr=2, dyn=ramp((0, .92), (5, 1.05), (9, .82))); P = prog(cBET, 4)
    line(S, 'cello', mel(BET, -10), 0, .58); arp(S, 'guitar', P, RIV, .5, 0, .40, 40, 74); pad(S, 'strings', P, 0, 57, 74, 3, .34); bass(S, 'bass', P, 0, .36)
    S = Sec(s('mrsv') - .4, s('guests') - .5, 4, 4, 4, .05, .16, tr=4, dyn=.98); P = prog(bars(cMID, 4), 4); line(S, 'flute', mel(bars(MID, 4), 4), 0, .52); arp(S, 'harp', P, RIV, .5, 0, .42, 43, 82); pad(S, 'strings', P, 0, 55, 72, 3, .30); bass(S, 'bass', P, 0, .30)
    # 14  the guest rooms: a waltz
    S = Sec(s('guests') - .5, SH['stair']['s'] + .1, 33, 3, 4, .04, .10, tr=2, dyn=ramp((0, .92), (17, 1.0), (33, .88))); P = prog(' | '.join(('F', cMAN, cMAN)), 3)
    line(S, 'clar', mel('r:2 C5 | ' + bars(MAN, 0, 15) + ' | F4:2 C5', 2), 0, .50); line(S, 'violin', mel(MAN, 2), 17, .50); bass(S, 'pbass', P, 0, .44, ((0, .5, 0),), 36); chug(S, 'piano', P, ((0, .5), (1, .9), (2, .8)), 0, .28, 55, 72, 3, .5); pad(S, 'strings', P, 0, 55, 71, 3, .24)
    # 15  the Grand Staircase, upward
    S = Sec(SH['stair']['s'] + .1, SH['top']['s'] + .1, 8, 4, 4, .04, .12, dyn=ramp((0, .9), (4, 1.08), (8, .86))); P = prog(cHAR, 4); line(S, 'violins', mel(HAR), 0, .52); line(S, 'horn', mel(HAR), 0, .40); pad(S, 'low', P, 0, 50, 68, 3, .42); bass(S, 'bass', P, 0, .46); arp(S, 'harp', P, [0, 1, 2, 3, 4, 5, 6, 7], .5, 0, .38, 41, 86)
    # 16  the model and the Observatory: the tree again, far below in the window
    lv = s('roof') - 2.0; S = Sec(SH['top']['s'] + .1, lv, 13, 3, 4, .05, .12, tr=0, dyn=ramp((0, .84), (8, .98), (13, 1.0))); TT = 'r:2.5 C4:.5 | ' + TAN + 'C5:.5 | ' + TAN2 + ' | ' + TAN + 'r:.5'; P = prog(' | '.join(('F', cTAN, cTAN2, cTAN)), 3)
    line(S, 'felt', mel(TT), 0, .54); line(S, 'glock', mel(TT, 24), 0, .15); arp(S, 'felt', P, WZ, .5, 0, .30, 38, 72); pad(S, 'strings', P, 0, 53, 69, 3, .34); bass(S, 'bass', prog(' | '.join((cTAN2, cTAN)), 3), 5, .34); roll(S, 36, 3, 45, .06, .40)
    # 17  over the roofs, and round the dark side of the house
    S = Sec(lv, SH['hallow']['s'] - .2, 20, 2, 4, .04, .24, dyn=ramp((0, 1.08), (7, 1.0), (11, 1.05), (15, 1.18), (18, 1.05), (20, .7))); P = prog(cJOY, 2)
    line(S, 'violins', mel(JOY), 0, .62); line(S, 'horn', mel(JOY), 0, .48, -1); pad(S, 'low', P, 0, 50, 69, 4, .52); bass(S, 'bass', P, 0, .56); arp(S, 'piano', P, [0, 2, 4, 5, 6, 5, 4, 2], .25, 0, .36, 38, 82); arp(S, 'harp', prog(bars(cJOY, 8), 2), [None, 3, 4, 5], .5, 8, .32, 38, 88); note('timp', S.t(0), S.t(3), 38, .5); roll(S, 28, 2, 45, .08, .40); note('timp', S.t(30), S.t(32), 38, .5); note('timp', S.t(36), S.t(39), 38, .46)
    for b, p in ((2, 69), (3, 66), (6, 69), (7, 74), (38, 69), (39, 74)): note('bells', S.t(b), S.t(b) + 3, p, .42)
    # 18  below stairs: sleigh bells for the bowlers
    S = Sec(SH['hallow']['s'] + .1, SH['kitchen']['s'] + .1, 16, 4, 4, .02, .08, tr=-5, dyn=ramp((0, .9), (8, .98), (16, .92))); P = prog(cJIN, 4)
    line(S, 'clar', mel(bars(JIN, 0, 8), -5), 0, .52); line(S, 'marimba', mel(bars(JIN, 8), -5), 8, .50); line(S, 'flute', mel(bars(JIN, 8), 7), 8, .34); bass(S, 'pizz', P, 0, .54, PZ, 40); chug(S, 'guitar', P, ((0, .7), (1, .9), (2, .7), (3, .9)), 0, .36); pad(S, 'strings', P, 0, 53, 68, 3, .22)
    for b in range(0, 62): note('glock', S.t(b), S.t(b) + .2, 91 if b % 4 == 0 else 86, .10 + .05 * (b % 2 == 0))
    # 19  the kitchens and the laundry: a little dance at work
    S = Sec(SH['kitchen']['s'] + .1, SH['close']['s'] + .1, 16, 4, 4, .02, .14, tr=-3, dyn=ramp((0, .9), (8, 1.0), (16, .84))); P = prog(' | '.join((cDEC, cDEC, cDEC2)), 4)
    line(S, 'violin', mel(DEC, -3), 0, .50); line(S, 'clar', mel(DEC, -3), 4, .52); line(S, 'flute', mel(DEC2, -3), 8, .50); bass(S, 'pbass', P, 0, .48, ((0, .4, 0), (2, .4, 7)), 36); chug(S, 'guitar', P, ((0, .7), (1, .9), (2, .7), (3, .9)), 0, .36, 52, 69, 3, .3); pad(S, 'strings', P, 0, 55, 69, 3, .24); line(S, 'marimba', mel('r:4 | r:2 C5 A4 | r:4 | r:2 A4 C5 | r:4 | r:2 C5 A4 | r:4 | r:2 A4 C5', -3), 0, .32)
    # 20  the fir before the house: Silent Night
    S = Sec(SH['close']['s'] + .2, LEN + 1.6, 16, 3, 4, .06, .34, dyn=ramp((0, .88), (8, 1.02), (12, 1.08), (16, .84))); P = prog(cSIL, 3); line(S, 'felt', mel(bars(SIL, 0, 8)), 0, .56); arp(S, 'felt', P[:8], WZ, .5, 0, .30, 36, 72); pad(S, 'strings', P[4:8], 4, 54, 69, 3, .32); bass(S, 'bass', P[4:], 4, .36)
    line(S, 'violins', mel(bars(SIL, 8, 15)), 8, .54); line(S, 'felt', mel(bars(SIL, 8, 15)), 8, .36, 1); arp(S, 'piano', P[8:], WZ, .5, 8, .30, 36, 74); pad(S, 'low', P[8:], 8, 50, 67, 3, .42); line(S, 'horn', mel('F4:3 | D4:3 | E4:3 | G4:3 | E4:3 | D4:3 | E4:3 | E4:3'), 8, .34)
    a = LEN + 1.6; [note(i, a + d, END - .8, p, v) for i, p, v, d in (('strings', 60, .34, 0), ('strings', 64, .32, 0), ('strings', 67, .32, 0), ('violins', 72, .28, .05), ('bass', 36, .34, 0), ('felt', 48, .36, .02), ('felt', 55, .32, .14), ('felt', 60, .32, .26), ('felt', 64, .32, .38), ('felt', 72, .36, .52), ('harp', 79, .26, .8), ('glock', 84, .14, 1.0))]
    for i in ('strings', 'violins', 'bass'): CC[i].append((a, END - .8, 1.0, .35))

prog_n = lambda t, m: len(prog(t, m))
Z.build = build; Z.main()
