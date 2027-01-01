# November → Dezember: Die Kamera fährt auf die blau leuchtende Kuppel des Kapitols zu; sie wird an derselben Stelle und in derselben Größe zur grünen Kuppel von Havanna, von der die Kamera wieder zurückweicht.
from ueb import *
AB = (77.50, 78.65); S0, S1 = 77.98, 78.20      # Überblendung von Kuppel zu Kuppel
def _kam_a(t, b):
    from direkt import blickauf, mische
    k = anlauf((t - AB[0]) / (S1 + .1 - AB[0]), 2.6); return mische(b, blickauf(b, ort_=(0., -.10, .575), ziel=(0, .76, .545), linse=62.), k)
def _kam_b(t, b):
    from direkt import blickauf, mische
    k = 1 - auslauf((t - (S0 - .1)) / (AB[1] - S0 + .1), 2.6); return mische(b, blickauf(b, ort_=(-.02, .22, .30), ziel=(-.005, .95, .335), linse=72.), k)
AUFTRITTE = {'a': dict(szene='m11_november', von=AB[0], bis=S1, kam=_kam_a), 'b': dict(szene='m12_dezember', von=S0, bis=AB[1], kam=_kam_b)}
def misch(t, hol, w):
    if t < S0: return hol('a', t)
    if t >= S1: return hol('b', t)
    return blende(hol('a', t), hol('b', t), ss(S0, S1, t))
