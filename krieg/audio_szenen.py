# Geräusche der Szenen U-Bahnhof, Schulhof, Garage, Stollen und Schluss (wird von audio_krieg.py eingelesen; Zeiten = Ereignisse in den Blender-Szenen)
def lampen(T, g, r=1., ab=.88, k='schalter', ps=(-.35, .35)):
    for i, u in enumerate(T): hit(k, u, g * ab ** i, .02, .30, r + .03 * (i % 4), .2, p=ps[i % len(ps)])
def sturz(auf, tc, zu=None):      # Deckel gleitet weg, Eintauchen, Schnitt tief im Rohr; danach der Deckel der nächsten Decke
    hit('gully', auf, .26, .10, .35, .95, .2); wh(tc - .72, .24, .75); hit('rev_cymbal', tc - .04, .28, .95, .05, 1.1, .04); lauf('explosion_tief', tc - .9, .9, .028, 6.0, .3, .05, f=300)
    if zu: hit('gully', zu, .20, .10, .30, 1.05, .2); wh(zu + .30, .24, .85)

# ---- U-Bahnhof (17,96 … 27,96) ----
lauf('bunkertuer', 17.98, .42, .028, 5.0, .05, .12, h=220); hit('gully', 18.38, .18, .08, .30, 1.05, .2); wh(18.64, .24, .85)                    # Deckel gleitet zur Seite, aus der Decke in die Halle
lauf('bahnsteig', 18.6, 2.86, .050, 3.0, .5, .02, buf=amb); lauf('bremse', 19.30, 1.98, .040, 9.2, .5, .35, h=300, p=-.45); hit('zugtuer', 21.30, .09, .06, .14, 1., .04, p=-.5)      # Zug kommt links an und steht
hit('schalter', 21.46, .46, .02, .5, .62, .4); hit('boom', 21.48, .36, .005, 1.0, .85, .7); hit('tor_hall', 21.72, .34, .02, 1.6, .95, 1.1); hit('switch', 21.88, .07, .02, .3, .9, .2)   # Licht aus, vordere Anzeige erlischt
lampen([21.95 + .11 * i for i in range(6)], .20, 1.05, .86, 'switch'); lauf('flicker', 21.95, .8, .020, .0, .05, .4)
lauf('bahnsteig', 22.0, 5.5, .036, 12.0, .8, .6, f=1400, buf=amb)                                                                                 # Gemurmel vieler Menschen
hit('clicks', 24.80, .15, .08, .16, 1.15, .08); hit('schalter', 24.98, .28, .02, .3, 1.0, .2)                                                   # Anzeige rollt auf 14 Tage und rastet ein
wh(25.45, .12, .62); lauf('fassdeckel', 25.75, .62, .014, .9, .12, .12, r=1.1); wh(26.11, .20, .84); lauf('bunkertuer', 26.42, .56, .026, 5.0, .08, .10, h=220)       # unter der Anzeige durch, Schraube, an der Schlange vorbei, Deckel
sturz(27.02, 27.96, 28.40)

# ---- Schulhof und Krankenhaus (27,96 … 34,30) ----
lauf('bunkertuer', 27.98, .42, .030, 5.0, .05, .12, h=220)                                                    # Deckel über dem Schulhof gleitet zur Seite
lauf('schulhof', 28.45, 4.35, .072, 2.0, .06, .45, buf=amb); lauf('schulhof', 32.45, .75, .040, 9.0, .15, .45, f=420, buf=amb)      # draußen; unter der Kante dumpf und weg
hit('ball', 30.66, .10, .01, .24, .82, .1, f=2600); hit('ball', 32.43, .30, .004, .25, .92, .12)              # Fang, Aufprall in der Bildmitte
wh(31.42, .16, .62); lauf('explosion_tief', 31.5, 2.2, .024, 6.0, .5, .25, f=260)
for i, u in enumerate((31.90, 32.05, 32.17, 32.27, 32.36, 32.44, 32.50, 32.55, 32.60, 32.64, 32.67, 32.83)): hit('switch', u, .25 * .88 ** i, .02, .30, 1.08 + .03 * (i % 4), .2, p=(-.35, .35)[i % 2])
lauf('flicker', 31.90, 1.0, .013, .0, .05, .5)
hit('gully', 32.84, .22, .06, .30, .90, .2); lauf('bunkertuer', 33.00, .42, .036, 5.0, .05, .12, h=220)       # Luke im Mittelgang
sturz(33.46, 34.30, 34.42)

# ---- Doppelgarage und Geldbunker (34,30 … 40,80) ----
hit('switch', 35.60, .16, .02, .30, 1.12, .2, p=-.3); hit('switch', 35.64, .12, .02, .30, 1.2, .2, p=.3); lauf('flicker', 35.58, .5, .014, .0, .03, .3)      # Neonröhren in der Garage
lauf('garage', 35.60, .86, .085, 9.0, .04, .2); hit('garage', 36.42, .32, .08, .5, 1., .3)                                                      # beide Tore schwingen hoch und rasten ein
hit('vault', 36.36, .34, .03, .5, .9, .3); lauf('bunkertuer', 36.50, .80, .052, 5.0, .10, .25)                                                 # Rückwand springt auf, Panzertüren schwenken
for i in range(4): hit('klank', 36.64 + .06 * i, .13 + .01 * i, .004, .22, 1.3 - .06 * i, .15, p=(-.4, .4)[i % 2])                                # Riegelbolzen
hit('boom', 37.16, .22, .005, .6, .9, .4); wh(37.10, .15, .95); wh(37.56, .17, 1.12)
for i in range(7): hit('switch', 37.45 + .11 * i, .26 * .86 ** i, .02, .32, 1.02 + .02 * i, .2, p=(-.35, .35)[i % 2])                              # sieben Neonzonen im Tresorraum
lauf('flicker', 37.5, 1.6, .010, .0, .3, .6)
hit('paper', 38.98, .19, .06, .4, .9, .2, p=-.2); hit('paper', 39.12, .17, .06, .4, 1.05, .2, p=.25); hit('paper', 39.34, .10, .06, .4, 1.2, .2)     # Kartonklappen, Geldbündel
sturz(39.52, 40.80, 41.26)

# ---- Stollen mit den Stahlfässern (40,80 … 49,96) ----
lampen([42.0 + .17 * i for i in range(10)], .34, .85, .88); hit('tor_hall', 42.02, .10, .02, 2.4, .8, 1.6)
hit('klank', 43.92, .18, .004, .4, .9, .3); hit('fassdeckel', 44.10, .26, .15, .6, .95, .3); wh(44.75, .16, .9)
lauf('projektor', 44.95, 2.45, .046, 3.0, .35, .45); wh(47.75, .16, .8)
lauf('fassdeckel', 49.10, .55, .030, .9, .1, .1); hit('fassdeckel', 49.70, .34, .10, .5, .82, .3); hit('boom', 49.74, .30, .005, .8, .9, .6)

# ---- Stollentor, Lichter aus, Filmstreifen (49,96 … 65,46) ----
lampen([50.02 + .062 * i for i in range(14)], .26, 1.0, .93); wh(51.0, .26, .72)
for i in range(15): hit('schalter', 54.36 + 2.02 * i / 14, .20 + .006 * i, .02, .34, .92 - .012 * i, .25, p=(-.3, .3)[i % 2])
lauf('flicker', 57.28, .42, .030, .0, .02, .06); hit('schalter', 57.70, .34, .02, .6, .72, .5); hit('boom', 57.72, .18, .005, .8, .8, .6)
lauf('bunkertuer', 58.35, 2.08, .040, 4.6, .4, .15, r=.9); hit('stahltuer', 60.47, .44, .02, .19, .85, .12); hit('boom', 60.48, .46, .005, .26, .72, .2); hit('tor_hall', 60.47, .15, .02, 2.4, .86, 2.0, f=1700)
hit('cloth', 61.75, .10, .10, .4, 1.1, .2); lauf('projektor', 63.05, 2.4, .030, 3.0, .5, .5); wh(64.3, .16, .7)
