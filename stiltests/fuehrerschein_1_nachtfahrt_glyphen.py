# Umrisse der Laserschrift (Anonymous Pro 400, dieselbe Schrift wie in fuehrerschein/karte/karte.js) für die erhabenen Buchstaben: python stiltests/fuehrerschein_1_nachtfahrt_glyphen.py
# Ergebnis: {em, adv, z: {Zeichen: [['M', x, y], ['L', x, y], ['Q', cx, cy, x, y], …]}}
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.cu2quPen import Cu2QuPen
H = os.path.dirname(os.path.abspath(__file__)); f = TTFont(os.path.join(H, '..', 'node_modules/@fontsource/anonymous-pro/files/anonymous-pro-latin-400-normal.woff2')); gs = f.getGlyphSet(); cm = f.getBestCmap()
class P(BasePen):
    def __init__(s): super().__init__(gs); s.o = []
    def _moveTo(s, p): s.o.append(['M', *p])
    def _lineTo(s, p): s.o.append(['L', *p])
    def _qCurveToOne(s, a, b): s.o.append(['Q', *a, *b])
    def _curveToOne(s, a, b, c): raise SystemExit('kubisch')
    def _closePath(s): s.o.append(['Z'])
aus = {}
for c in 'MustermannErika12.08.64BerlinLandratsamtMusterhausenamSee22.01.25 21.01.40B072RRE2I55AM/B/BE/C1/C1E/CE/LO3579':
    if c != ' ' and c not in aus: p = P(); gs[cm[ord(c)]].draw(p); aus[c] = [[round(v, 1) if not isinstance(v, str) else v for v in e] for e in p.o]
json.dump({'em': f['head'].unitsPerEm, 'adv': gs[cm[ord('5')]].width, 'z': aus}, open(os.path.join(H, 'fuehrerschein_1_nachtfahrt_glyphen.json'), 'w'), separators=(',', ':')); print(len(aus), f['head'].unitsPerEm, gs[cm[ord('5')]].width)
