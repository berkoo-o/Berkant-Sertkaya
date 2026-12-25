# Alle Schilder als Bild (Farbe) + Maske (geprägte Teile). PX Pixel je mm
from kzlib import *
import json
def canvas(w, h, bg): return Image.new('RGB', (w*PX, h*PX), hexrgb(bg)), Image.new('L', (w*PX, h*PX), 0)
def put(im, mk, xy, txt, f, col, anchor='mm', emb=True, stroke=0, **k):
    x, y = xy; ImageDraw.Draw(im).text((x*PX, y*PX), txt, font=f, fill=hexrgb(col), anchor=anchor, stroke_width=stroke, stroke_fill=hexrgb(col), **k)
    if emb: ImageDraw.Draw(mk).text((x*PX, y*PX), txt, font=f, fill=255, anchor=anchor, stroke_width=stroke, **k)
def capfont(file, cap_mm, wght=None, probe='H', eng=None):
    f = font(file, 1000, wght, eng); b = f.getbbox(probe); return font(file, round(1000 * cap_mm * PX / (b[3] - b[1])), wght, eng)
def center(im, mk, cx, cy, txt, f, col, emb=True, track=0., **k):
    """Text nach dem tatsächlichen Umriss mittig setzen"""
    d = ImageDraw.Draw(im)
    if track:
        ws = [f.getlength(c) for c in txt]; W = sum(ws) + track*PX*(len(txt)-1); x = cx*PX - W/2; b = f.getbbox('H'); y = cy*PX - (b[1]+b[3])/2
        for c, w in zip(txt, ws):
            d.text((x, y), c, font=f, fill=hexrgb(col))
            if emb: ImageDraw.Draw(mk).text((x, y), c, font=f, fill=255)
            x += w + track*PX
        return
    b = f.getbbox(txt, **k); x = cx*PX - (b[0]+b[2])/2; y = cy*PX - (b[1]+b[3])/2
    d.text((x, y), txt, font=f, fill=hexrgb(col), **k)
    if emb: ImageDraw.Draw(mk).text((x, y), txt, font=f, fill=255, **k)
def rim(im, mk, w, h, col, t=3., inset=2., r=9., emb=True):
    for t_, c in ((im, hexrgb(col)), (mk, 255)):
        if t_ is mk and not emb: continue
        ImageDraw.Draw(t_).rounded_rectangle([inset*PX, inset*PX, (w-inset)*PX, (h-inset)*PX], radius=r*PX, outline=c, width=int(t*PX))
def shield(im, x, y, s, kind):
    d = ImageDraw.Draw(im); P = lambda pts: [((x+a*s)*PX, (y+b*s)*PX) for a, b in pts]
    curve = [(-.5,-.55),(.5,-.55)] + [(.5*math.cos(a)**.6 if math.cos(a) > 0 else 0, .05+.6*math.sin(a)) for a in np.linspace(0, math.pi/2, 14)]
    curve += [(-a, b) for a, b in reversed(curve[2:])]
    if kind == 'CH':
        d.polygon(P(curve), fill=(214, 26, 34)); d.rectangle([(x-.1*s)*PX, (y-.38*s)*PX, (x+.1*s)*PX, (y+.32*s)*PX], fill=(255,)*3); d.rectangle([(x-.33*s)*PX, (y-.13*s)*PX, (x+.33*s)*PX, (y+.07*s)*PX], fill=(255,)*3)
    if kind == 'ZH':
        d.polygon(P(curve), fill=(255,)*3); t = Image.new('L', im.size, 0); td = ImageDraw.Draw(t); td.polygon(P(curve), fill=255)
        t2 = Image.new('L', im.size, 0); ImageDraw.Draw(t2).polygon(P([(-.6,-.6),(-.6,.75),(.6,.75)]), fill=255)   # schrägrechts geteilt: Weiß oben, Blau unten
        from PIL import ImageChops; im.paste((22, 98, 178), mask=ImageChops.multiply(t, t2)); d.line(P(curve + curve[:1]), fill=(40, 40, 44), width=int(.6*PX))

def dubai(w=340, h=160):
    im, mk = canvas(w, h, '#f5f4ef'); rim(im, mk, w, h, '#111114', 3.2, 3, 10)
    f = capfont('font_Overpass.ttf', 92, 700); center(im, mk, 74, h/2, 'P', f, '#111114'); center(im, mk, 266, h/2, '7', f, '#111114')
    ar = '\uFEF2\uFE91\u062F'; fa = capfont('font_Cairo.ttf', 27, 800, ar, ImageFont.Layout.BASIC); center(im, mk, 170, h/2-17, ar, fa, '#111114')      # „Dubai“ in fertigen arabischen Buchstabenformen von links nach rechts, braucht kein libraqm (fehlt unter Windows)
    center(im, mk, 170, h/2+22, 'DUBAI', capfont('font_Overpass.ttf', 14, 800), '#111114', track=1.)
    return im, mk
def zurich(w=300, h=160):
    im, mk = canvas(w, h, '#f6f6f4'); rim(im, mk, w, h, '#111114', 2.6, 3, 8)
    f = capfont('font_BarlowSemiCondensed-Medium.ttf', 54); center(im, mk, 150, 45, 'ZH', f, '#101014'); center(im, mk, 150, 113, '7', f, '#101014')
    shield(im, 50, 45, 42, 'CH'); shield(im, 250, 45, 42, 'ZH'); return im, mk
def bundeswehr(w=340, h=160):
    im, mk = canvas(w, h, '#f1f0ea'); rim(im, mk, w, h, '#111114', 3, 3, 9)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(('#111111', '#d0121b', '#f7c400')): d.rectangle([14*PX, (24+i*9)*PX, 48*PX, (24+(i+1)*9)*PX], fill=hexrgb(c))
    f = capfont('font_Barlow-Medium.ttf', 52); center(im, mk, 176, 47, 'Y', f, '#111114'); center(im, mk, 170, 115, '472 918', f, '#111114'); return im, mk
def california(w=305, h=152):
    im, mk = canvas(w, h, '#f7f7f5'); f = capfont('font_BarlowCondensed-SemiBold.ttf', 66); center(im, mk, w/2, 84, 'NULL', f, '#1c2f6e', track=9)
    center(im, mk, w/2, 25, 'California', capfont('font_Pacifico-Regular.ttf', 24, None, 'C'), '#c4161c', emb=False); pass
    rim(im, mk, w, h, '#f7f7f5', 2, 3, 9); holes(im, w, h); return im, mk
def holes(im, w, h):
    d = ImageDraw.Draw(im)
    for x in (w*.2, w*.8):
        for y in (9.5, h-9.5): d.rounded_rectangle([(x-7)*PX, (y-2.6)*PX, (x+7)*PX, (y+2.6)*PX], radius=2.6*PX, fill=(52, 54, 60))
def newyork(w=305, h=152, word='BLANK'):
    im, mk = canvas(w, h, '#f7f7f4'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w*PX, 33*PX], fill=hexrgb('#16306b')); d.rectangle([0, 33*PX, w*PX, 35.5*PX], fill=hexrgb('#e3a51a'))
    d.rectangle([0, 128*PX, w*PX, h*PX], fill=hexrgb('#16306b')); d.rectangle([0, 125.5*PX, w*PX, 128*PX], fill=hexrgb('#e3a51a'))
    center(im, mk, w/2, 18, 'NEW YORK', capfont('font_Overpass.ttf', 15, 800), '#ffffff', emb=False, track=3); center(im, mk, w/2, 140, 'EXCELSIOR', capfont('font_Overpass.ttf', 9, 800), '#ffffff', emb=False, track=3)
    center(im, mk, w/2, 81, word, capfont('font_BarlowCondensed-SemiBold.ttf', 66), '#16306b', track=8); return im, mk
def knalb(): return newyork(word='KNALB')
def japan(w=330, h=165):
    im, mk = canvas(w, h, '#fbfbf7'); g = '#0a7a3c'
    center(im, mk, w/2, 31, '品川 330', capfont('font_MPLUS1p-Bold.ttf', 31, None, '品'), g); center(im, mk, 34, 105, 'さ', capfont('font_MPLUS1p-Bold.ttf', 30, None, 'さ'), g)
    center(im, mk, 190, 105, '42-49', capfont('font_BarlowSemiCondensed-Medium.ttf', 74, None, '4'), g, track=3); rim(im, mk, w, h, '#fbfbf7', 2, 3, 10); return im, mk
def bund01(w=340, h=160):
    im, mk = canvas(w, h, '#f3f2ec'); rim(im, mk, w, h, '#111114', 3.2, 3, 9); fe01(im, mk, h/2); return im, mk
def fe(im, mk, x, cy, txt, cap=75., col='#111114', gap=7.5, space=22):
    """Echte FE-Schrift (amtliche Vektorvorlage), linksbündig ab x mm, Mitte cy"""
    for c in txt:
        if c == ' ': x += space; continue
        if c == '-': w, h = 24*cap/75, 10.5*cap/75; g = Image.new('L', (int(w*PX), int(h*PX)), 255)
        else:
            g = Image.open(f'{D}/fe/{ord(c)}.png'); h = cap; w = g.width * cap / g.height; g = g.resize((int(w*PX), int(h*PX)), Image.LANCZOS)
        p = (int(x*PX), int((cy-h/2)*PX)); im.paste(hexrgb(col), p, g); mk.paste(255, p, g); x += w + gap*cap/75
    return x
def fewidth(txt, cap=75., gap=7.5, space=22):
    a, b = Image.new('RGB', (8, 8)), Image.new('L', (8, 8)); return fe(a, b, 0, 0, txt, cap, gap=gap, space=space) - gap*cap/75
def fe01(im, mk, cy):
    cap = 96; w = fewidth('0-1', cap, 22); fe(im, mk, 170 - w/2, cy, '0-1', cap, gap=22)
# ---- Eisbär ----
BEAR = [(-150,-12),(-147,-21),(-134,-28),(-122,-37),(-113,-42),(-110,-49),(-103,-51),(-98,-46),(-96,-41),(-80,-41),(-58,-49),(-32,-59),(-4,-60),(28,-59),(62,-64),(94,-61),(118,-47),(131,-26),(136,-10),(143,-4),(144,3),(138,6),
        (136,20),(131,38),(134,56),(141,66),(140,73),(134,75),(106,75),(100,70),(101,58),(95,45),(84,35),(77,40),(73,52),(74,63),(80,69),(78,75),(50,75),(44,70),(45,56),(43,40),(36,31),(12,30),(-14,30),(-30,34),(-36,46),(-37,60),(-31,69),(-34,75),(-62,75),(-67,70),(-66,54),(-69,40),(-76,42),(-84,56),(-86,66),(-81,72),(-86,75),(-114,75),(-119,69),(-113,56),(-107,38),(-103,20),(-105,8),(-114,2),(-128,2),(-141,0),(-149,-4)]
def smooth_closed(pts, n=10):
    P = np.array(pts, float); N = len(P); out = []
    for i in range(N):
        p0, p1, p2, p3 = P[i-1], P[i], P[(i+1) % N], P[(i+2) % N]
        for u in np.linspace(0, 1, n, endpoint=False): out.append(.5*((2*p1) + (-p0+p2)*u + (2*p0-5*p1+4*p2-p3)*u*u + (-p0+3*p1-3*p2+p3)*u**3))
    return np.array(out)
def bear(w=310, h=160):
    im, mk = canvas(w, h, '#e9f3fa'); poly = smooth_closed(BEAR); a = np.asarray(im).astype(float) / 255
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]; top, bot = np.array(hexrgb('#fbfdff'))/255, np.array(hexrgb('#a9d2ec'))/255
    a = np.repeat(top*(1-yy) + bot*yy, a.shape[1], 1); im = Image.fromarray((a*255).astype(np.uint8)); c = '#123a78'
    center(im, mk, 182, 38, 'NORTHWEST TERRITORIES', capfont('font_BarlowCondensed-SemiBold.ttf', 9.5), c, emb=False, track=.9)
    center(im, mk, 168, 79, '123 456', capfont('font_BarlowSemiCondensed-Medium.ttf', 42), c, track=1.5)
    pts = [((x + w/2)*PX, (y + h/2)*PX) for x, y in poly]; m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    from scipy.ndimage import distance_transform_edt as edt
    q = 2; di = zoom(edt(np.asarray(m)[::q, ::q] > 128) * q / PX, q, order=1)[:im.size[1], :im.size[0]]; band = np.clip((di - 1.6) * 3, 0, 1) * np.clip((5.2 - di) * 3, 0, 1)
    band = np.pad(band, ((0, im.size[1]-band.shape[0]), (0, im.size[0]-band.shape[1]))); o = Image.fromarray((band*255).astype(np.uint8)); im.paste(hexrgb(c), mask=o)
    ImageDraw.Draw(im).ellipse([(w/2-122)*PX, (h/2-24)*PX, (w/2-118)*PX, (h/2-20)*PX], fill=hexrgb('#0b1f3f'))
    mk = Image.fromarray(np.maximum(np.asarray(mk), np.asarray(o))); return im, mk, poly
def bearplate(w=340, h=178):
    im, mk, poly = bear(); im2, mk2 = canvas(w, h, '#1c4f9c'); a = np.linspace(0, 1, h*PX)[:, None, None]; bg = np.array(hexrgb('#2a6fc4'))*(1-a) + np.array(hexrgb('#123a78'))*a; im2 = Image.fromarray(np.repeat(bg, w*PX, 1).astype(np.uint8))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([((x+155)*PX, (y+80)*PX) for x, y in poly], fill=255); o = ((w-310)//2*PX, (h-160)//2*PX); im2.paste(im, o, m); mk2.paste(m, o); return im2, mk2
ALL = dict(bear=bearplate, dubai=dubai, zurich=zurich, bundeswehr=bundeswehr, california=california, newyork=newyork, knalb=knalb, japan=japan, bund01=bund01)
if __name__ == '__main__':
    os.makedirs('pl', exist_ok=True); T = []
    for n, f in ALL.items(): im, mk = f(); T.append(im)
    im, mk, poly = bear(); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([((x+155)*PX, (y+80)*PX) for x, y in poly], fill=255); b = Image.new('RGB', im.size, (30, 30, 34)); b.paste(im, mask=m); T.append(b)
    W = 700; sh = Image.new('RGB', (W*2+30, 4*370+10), (90, 94, 100))
    for i, t in enumerate(T): t = t.resize((W, round(t.height*W/t.width)), Image.LANCZOS); sh.paste(t, (10 + (i % 2)*(W+10), 10 + (i//2)*370))
    sh.save('plates.png')
