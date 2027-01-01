# Text als SVG-Pfad (keine Schrift mehr nötig): python emblem/auswahl9/pfad.py "function." syne 800 200 -4
# Ausgabe: JSON {d, breite, oben, unten} mit Grundlinie y = 0 und linker Kante x = 0. Schriften: Ordnernamen aus node_modules/@fontsource.
import sys,json,os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','node_modules','@fontsource')
def pfad(text,schrift,staerke,groesse,sperrung=0):
    f=TTFont(os.path.join(W,schrift,'files',f'{schrift}-latin-{staerke}-normal.woff2')); gs=f.getGlyphSet(); cm=f.getBestCmap(); k=groesse/f['head'].unitsPerEm; x=0; pen=SVGPathPen(gs,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.')); b=BoundsPen(gs)
    kern={}
    for i,c in enumerate(text):
        n=cm[ord(c)]
        for p in (pen,b): gs[n].draw(TransformPen(p,(k,0,0,-k,x,0)))
        x+=gs[n].width*k+sperrung
    return {'d':pen.getCommands(),'breite':round(x-sperrung,2),'kasten':[round(v,2) for v in b.bounds]}
if __name__=='__main__':
    a=sys.argv; print(json.dumps(pfad(a[1],a[2],a[3],float(a[4]),float(a[5]) if len(a)>5 else 0)))
