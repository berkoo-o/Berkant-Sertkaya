# Einstieg 1 „Sperrbildschirm“: Karte im Anflug, drei Treffer mit echter Handy-Vibration, Karten klappen weg, Zeichen wird zur Tablette
E = A + 'einstieg/'
zug(.06, -11, .5, 2600, 1.3)
for i, t in enumerate((.273, 1.364, 2.455)):
    stueck(E + 'vibr_staender.wav', (0, 1.42, 0)[i], .42, t - .01, -3.5 + .8 * i, (1, 1.04, .94)[i], 0, .004, .14, fen=.1); schlag(KR + 'fassdeckel.wav', t, -7, .3, 1.5 - .08 * i, 0, tief=1900); stoss(t, -3 + .7 * i, 1.25 - .06 * i, .7)
for i, t in enumerate((1.16, 2.25)): zug(t, -11, .42, 2600, 1.35 + .1 * i, -.1 + .2 * i)
for i, t in enumerate((3.15, 3.25, 3.35)): schlag('silvester_bilanz/sfx/karton.wav', t, -7.5 - i, .16, 1.5 + .12 * i, -.12 + .12 * i)
zug(3.56, -13, .6, 2000, 1.3); schlag(A + 'knack.wav', 3.66, -9, .22, 1.3)
