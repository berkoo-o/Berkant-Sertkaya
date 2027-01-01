# Weitere Faltenwürfe für die Stationen 3 und 4 (gleiche Schnitte wie in stoff.py, anderer Stofffall), damit nicht alle Kittel gleich hängen.
# blender --background --python zugewandert/stoff_klinik.py -- kittel3b kittel3c kittel3d opkittel2 opkittel3 reinig2 reinig3
import os, sys
_o = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(_o, 'stoff.py')
exec(open(__file__, encoding='utf-8').read().split('for n in sys.argv[')[0])
G.update({
 'kittel3b':  dict(G['kittel3'], seed=51, bieg=1.2, hem=.322, tief=.070, th=14.5, zug=-.020),
 'kittel3c':  dict(G['kittel3'], seed=77, bieg=3.6, hem=.292, tief=.050, th=11.5, zug=-.006),
 'kittel3d':  dict(G['kittel3'], seed=93, bieg=1.7, hem=.310, tief=.062, th=13.5, zug=-.026, masse=.24),
 'opkittel2': dict(G['opkittel'], seed=61, bieg=1.0, hem=.368, tief=.070, th=13, zug=-.022),
 'opkittel3': dict(G['opkittel'], seed=88, bieg=2.6, hem=.338, tief=.048, th=16.5, zug=-.006),
 'reinig2':   dict(G['reinig'], seed=71, bieg=1.4, hem=.305, tief=.066, th=29, zug=-.022),
 'reinig3':   dict(G['reinig'], seed=97, bieg=3.8, hem=.288, tief=.048, th=33, zug=-.006)})
for n in sys.argv[sys.argv.index('--') + 1:]: mach(n)
