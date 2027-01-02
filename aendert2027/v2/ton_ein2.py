# Einstieg 2 „Die 2027 verschluckt dein Geld“: drei Scheine werden in die Null gesaugt (echter Staubsauger, Papier), die Null schnappt zu, Ziffern kippen weg
E = A + 'einstieg/'
def sog(von, bis, db): x = lade(E + 'sauger.wav', 1.5, bis - von + .03); n = len(x); setz(rand(fi(x, 'high', 160) * (np.linspace(.12, 1, n) ** 1.7)[:, None], .03, .035), von, db, 0, .1)
for i, (a, t) in enumerate(((-.12, .545), (1.05, 1.636), (2.15, 2.727))):
    sog(a, t, -5.5 + .6 * i); schlag(E + 'papier_riss.wav', t - .17, -9, .16, .8 + .06 * i, 0, hoch=500)
    schlag(E + 'plopp.wav', t, -2.5 + .5 * i, .3, .62 - .03 * i); stoss(t, -1.8 + .6 * i, 1.15 - .05 * i, .8); schlag(KR + 'fassdeckel.wav', t + .23, -13, .22, 1.0, .2, tief=900)
for t, p in ((.76, .1), (1.85, -.1)): schlag('superwahljahr/sfx/soundza/papier.wav', t, -7, .35, 1.15, p, hoch=300)
zug(3.2, -12, .7, 1400, .9)
for t, p, d in ((3.45, -.35, 0), (3.52, .35, -2)): schlag(KR + 'fassdeckel.wav', t, -7 + d, .4, .8, p, tief=900)
schlag('silvester_bilanz/sfx/karton.wav', 3.6, -13, .15, 1.7)
