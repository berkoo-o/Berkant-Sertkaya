"""kleinste Beispielstation (nur zum Testen des Prüfstands): ein Holzkasten, dessen Deckel aufklappt"""
from st_basis import *
class Kasten(Station):
    masse = (1.2, .8, 1.0); WERTE = {'auf': 0.}
    def bau(s):
        b = Bau('kasten'); m = M('kasten', '#b3262a', .4, coat=.3); b.box((1.2, .8, .9), (0, 0, .45), m, .02); s.an(b.fertig()); s.deckel = s.an(empty('deckel', (0, .4, .9))); c = Bau('deckel'); c.box((1.2, .8, .08), (0, -.4, .04), M('deckel', '#d9d3c4', .5), .02); s.an(parent(c.fertig(), s.deckel)); s.mov = [s.deckel]
    def stell(s, auf): s.deckel.rotation_euler = (math.radians(80) * auf, 0, 0)
    def probe(s, t): return {'auf': s5(.5, 1.5, t)}
