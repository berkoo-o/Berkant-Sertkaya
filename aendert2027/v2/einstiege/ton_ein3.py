# Einstieg 3 „Die Rechnung“: echter Bondrucker, drei harte Druckstöße, Abriss an der Zackenkante, Bon fliegt weg
E = A + 'einstieg/'
stueck(E + 'bondrucker.wav', .1, .62, -.26, -5.5, 1, 0, .1, .1)
for i, t in enumerate((.545, 1.636, 2.727)):
    stueck(E + 'bondrucker.wav', (.55, 1.5, 2.5)[i], .26, t - .03, -3 + .5 * i, 1.08 - .05 * i, 0, .004, .07, fen=.08); schlag(KUPP, t, -4.5 + .5 * i, .22, .95 - .05 * i, 0); stoss(t, -2.2 + .7 * i, 1.2 - .05 * i, .75)
for i, t in enumerate((1.08, 2.17, 3.03)): stueck(E + 'bondrucker.wav', 3.1 + .2 * i, .11, t, -10, 1.15, .1, .006, .03, fen=.05)
schlag(E + 'papier_riss.wav', 3.273, -1.5, .3, 1.0); schlag('superwahljahr/sfx/soundza/papier.wav', 3.44, -6.5, .45, 1.1, -.25); zug(3.64, -12, .6, 2400, 1.25, -.3)
