"""Der rote Böller mit Papieranhänger (Hauptgegenstand aller drei Stile). Maße in Metern, Ursprung in der Mitte des Böllers, Achse = Z, Lunte oben.
Anhänger: vorne „ERLAUBT“, hinten „ab 400 € Strafe“; er dreht sich um seine Schnur (e_dreh.rotation_euler[2])."""
from sa_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
from PIL import Image as PI, ImageDraw as PD, ImageFilter as PF
import os
RBO, LBO = .0225, .150
def _f(size, f='font_IT800.ttf'): return font(f, round(size))
def boeller_bild(px=17000, y0_=47, hl=61):
    """Wickel: Umfang × Länge; Rückgabe Farbe und Höhe"""
    W, H = round(2 * math.pi * RBO * px), round(LBO * px); r = np.random.default_rng(3); im = PI.new('RGB', (W, H), hexrgb('#c4121b')); d = PD.Draw(im); ho = PI.new('L', (W, H), 128); dh = PD.Draw(ho); mm = px / 1000
    # Spiralnaht des Papiers
    for k in range(-3, 9): y0 = k * 34 * mm; d.line([(0, y0), (W, y0 + 26 * mm)], fill=hexrgb('#a30d15'), width=round(.55 * mm)); dh.line([(0, y0), (W, y0 + 26 * mm)], fill=92, width=round(.7 * mm))
    gold, dg = hexrgb('#d9a441'), hexrgb('#8c6320')
    for y0, h in ((9, 7.5), (LBO * 1000 - 16.5, 7.5)):
        d.rectangle([0, y0 * mm, W, (y0 + h) * mm], fill=gold); [d.rectangle([0, y * mm, W, (y + .7) * mm], fill=dg) for y in (y0 + 1.1, y0 + h - 1.8)]; n = 26
        for i in range(n): x = (i + .5) * W / n; d.polygon([(x, (y0 + 2.4) * mm), (x + 1.5 * mm, (y0 + h / 2) * mm), (x, (y0 + h - 2.4) * mm), (x - 1.5 * mm, (y0 + h / 2) * mm)], fill=dg)
        dh.rectangle([0, y0 * mm, W, (y0 + h) * mm], fill=150)
    # Etikett vorn (Mitte bei u = .5) und hinten
    for uc in (.5, 0., 1.):
        xc = uc * W; bw, y0, y1 = 23.5 * mm, y0_ * mm, (y0_ + hl) * mm; q_ = hl / 61; d.rounded_rectangle([xc - bw, y0, xc + bw, y1], 3 * mm, fill=hexrgb('#f3e6c8')); d.rounded_rectangle([xc - bw + 1.6 * mm, y0 + 1.6 * mm, xc + bw - 1.6 * mm, y1 - 1.6 * mm], 2 * mm, outline=hexrgb('#c4121b'), width=round(.6 * mm)); dh.rounded_rectangle([xc - bw, y0, xc + bw, y1], 3 * mm, fill=150)
        ym = y0 + 21 * mm * q_
        for i in range(24): a = i * math.pi / 12; r0, r1 = 4.2 * mm * q_, (13.2 if i % 2 == 0 else 9.) * mm * q_; d.line([(xc + r0 * math.cos(a), ym + r0 * math.sin(a)), (xc + r1 * math.cos(a), ym + r1 * math.sin(a))], fill=hexrgb('#c4121b'), width=round(1.25 * mm)); e = r1 + .4 * mm; d.ellipse([xc + e * math.cos(a) - .8 * mm, ym + e * math.sin(a) - .8 * mm, xc + e * math.cos(a) + .8 * mm, ym + e * math.sin(a) + .8 * mm], fill=hexrgb('#d9a441'))
        d.text((xc, y1 - 16.5 * mm * (q_ if q_ < .8 else 1)), 'BÖLLER', font=_f(8.6 * mm), fill=hexrgb('#8f0b12'), anchor='mm'); d.text((xc, y1 - 8. * mm * (q_ if q_ < .8 else 1)), 'KATEGORIE F2', font=_f(3.1 * mm, 'font_IT600.ttf'), fill=hexrgb('#5b3a20'), anchor='mm')
    A = np.asarray(im, np.float32) / 255; from scipy.ndimage import gaussian_filter as gf; n = gf(r.normal(size=(H // 3 + 1, W // 3 + 1)), (1.2, 3.)); n /= n.std(); n = np.kron(n, np.ones((3, 3)))[:H, :W]; A = np.clip(A * (1 + .030 * n[..., None]), 0, 1); hh = np.asarray(ho.filter(PF.GaussianBlur(.18 * mm)), np.float32) / 255 + .030 * n; return A[::-1].copy(), hh[::-1].copy()
def anhaenger_bild(vorn=True, B=.074, H=.108, px=12000):
    W, Hh = round(B * px), round(H * px); r = np.random.default_rng(8 if vorn else 9); im = PI.new('RGB', (W, Hh), hexrgb('#d8b98a')); d = PD.Draw(im); mm = px / 1000
    if vorn:
        c = hexrgb('#1f6b3a'); d.rounded_rectangle([5 * mm, 27 * mm, W - 5 * mm, Hh - 6 * mm], 4 * mm, outline=c, width=round(1.5 * mm)); x, y = W / 2, 53 * mm; d.line([(x - 13 * mm, y), (x - 4 * mm, y + 10 * mm), (x + 14 * mm, y - 13 * mm)], fill=c, width=round(5.4 * mm), joint='curve'); d.text((W / 2, 84 * mm), 'ERLAUBT', font=_f(12.4 * mm), fill=c, anchor='mm')
    else:
        c = hexrgb('#c4121b'); d.rounded_rectangle([5 * mm, 27 * mm, W - 5 * mm, Hh - 6 * mm], 4 * mm, fill=c); w_ = hexrgb('#fff4e2'); d.text((W / 2, 40 * mm), 'ab', font=_f(12 * mm), fill=w_, anchor='mm'); d.text((W / 2, 60.5 * mm), '400 €', font=_f(19.8 * mm), fill=w_, anchor='mm'); d.text((W / 2, 85 * mm), 'STRAFE', font=_f(13.6 * mm), fill=w_, anchor='mm')
    A = np.asarray(im, np.float32) / 255; from scipy.ndimage import gaussian_filter as gf; n = gf(r.normal(size=(Hh, W)), (.8, 4.5)); n /= n.std(); n2 = gf(r.normal(size=(Hh, W)), 28.); n2 /= n2.std(); A = np.clip(A * (1 + .035 * n[..., None] + .02 * n2[..., None]), 0, 1); return A[::-1].copy()
def _bildmat(name, A, rough, coat=0., ho=None, bd=.0004, glut=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(A[::-1], name); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .16
    if ho is not None: q = nt.nodes.new('ShaderNodeTexImage'); q.image = img_to_blender(np.repeat(ho[::-1][..., None], 3, 2), name + '_h', 'Non-Color'); q.interpolation = 'Cubic'; L.new(_bump(nt, q.outputs[0], .8, bd), b.inputs['Normal'])
    if glut: L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; m.cycles.emission_sampling = 'NONE'
    return m
class Boeller:
    """b = Boeller(s); b.wurzel (Lage, Drehung, Maßstab), b.schnur (Leerobjekt am Schnurende, pendelt), b.dreh (Anhänger dreht um seine Schnur)"""
    def __init__(self, s=1., anhaenger=True, schnur=.100, glut=0., tag=.80, y0_=47, hl=61):
        e = self.wurzel = empty('boeller'); A, h = boeller_bild(17000, y0_, hl); mk = _bildmat('wickel', A, .46, .35, h, .0005 * s, glut); R, L = RBO, LBO; n, k = 96, 40; V, F, UV = [], [], []
        for j in range(k + 1):
            z = -L / 2 + L * j / k; q = min(j, k - j) / k * L; rr = R * (1 - .10 * max(0, 1 - q / .004) ** 2)
            for i in range(n + 1): a = 2 * math.pi * i / n - math.pi * 1.5; V.append((rr * math.cos(a), rr * math.sin(a), z))
        for j in range(k):
            for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1)); UV.append([(i / n, j / k), ((i + 1) / n, j / k), ((i + 1) / n, (j + 1) / k), (i / n, (j + 1) / k)])
        o = parent(meshob('wickel', V, F, UV, [0] * len(F), [mk], True), e); pa = mat('hülsenkante', '#a51219', .7); ton = mat('ton', '#b7a98f', .9, bump=.5, bscale=900)
        for q in (-1, 1): parent(lathe('ende', [(R * .90, q * L / 2), (R * .84, q * (L / 2 + .0006)), (R * .78, q * (L / 2 - .001)), (R * .77, q * (L / 2 - .006)), (0, q * (L / 2 - .005))] if q > 0 else [(0, q * (L / 2 - .005)), (R * .77, q * (L / 2 - .006)), (R * .78, q * (L / 2 - .001)), (R * .84, q * (L / 2 + .0006)), (R * .90, q * L / 2)], [pa, ton], 72, [0, 0, 0, 1] if q > 0 else [1, 0, 0, 0]), e)
        # Lunte: verdrillte grüne Kordel, leicht gebogen
        t = np.linspace(0, 1, 60); P = np.stack([.012 * t ** 2 * 1.4, -.006 * np.sin(t * 2.4), L / 2 - .006 + .062 * t - .010 * t ** 3], 1); lm = mat('lunte', '#2f7d3b', .75, bump=.4, bscale=2500); lh = mat('lunte_hell', '#7fb487', .8)
        for w0, m_ in ((0, lm), (math.pi, lh)): w = w0 + t * 34; Q = P + np.stack([np.cos(w), np.sin(w), 0 * w], 1) * .00085; B = Bau('lunte'); B.zug([tuple(x) for x in Q], .00125, m_, 8); parent(B.fertig(), e)
        self.lunte = P; self.schnur = self.dreh = None
        if anhaenger:
            # Schnur um den Hals, Knoten vorn, Anhänger hängt am freien Ende
            zf = L / 2 - .0042; ga = mat('garn', '#cdb48a', .85, bump=.5, bscale=3000); w = np.linspace(0, 2 * math.pi, 40); B = Bau('garnring'); [B.zug([((R + .0008) * math.cos(a), (R + .0008) * math.sin(a), zf - .0030 + dz + .0006 * math.sin(3 * a)) for a in w], .0009, ga, 8) for dz in (0., .0019)]; B.kugel((0, -R - .0012, zf - .002), .0022, ga) if hasattr(B, 'kugel') else B.box((.004, .003, .004), (0, -R - .0012, zf - .002), ga, .0012); parent(B.fertig(), e)
            p = self.schnur = parent(empty('schnur'), e); p.location = (0, -R - .0022, zf - .003); B = Bau('faden'); B.zug([(0, 0, 0), (.0006, -.0010, -schnur * .5), (0, 0, -schnur)], .0008, ga, 8); parent(B.fertig(), p); d = self.dreh = parent(empty('dreh'), p); d.location = (0, 0, -schnur); d.scale = (tag,) * 3; BT, HT, DT = .074, .108, .0011
            ko = [(-BT / 2, -HT), (BT / 2, -HT), (BT / 2, -.016), (BT / 2 - .016, .0), (-BT / 2 + .016, .0), (-BT / 2, -.016)]; seiten = mat('pappkante', '#b8955f', .85)
            for sgn, A_ in ((-1, anhaenger_bild(True)), (1, anhaenger_bild(False))):
                V = [(x, sgn * DT / 2, z) for x, z in ko]; f = list(range(6)) if sgn < 0 else list(range(6))[::-1]; uv = [((x / BT + .5) if sgn < 0 else (.5 - x / BT), 1 + z / HT) for x, z in ko]; parent(meshob('tag', V, [tuple(f)], [[uv[i] for i in f]], [0], [_bildmat('tag_' + ('v' if sgn < 0 else 'h'), A_, .72, 0., None, 0, glut)]), d)
            V = [(x, y, z) for y in (-DT / 2, DT / 2) for x, z in ko]; parent(meshob('tagkante', V, [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], [[(0, 0)] * 4] * 6, [0] * 6, [seiten]), d)
            for y in (-1, 1): r_ = parent(lathe('oese', [(.0022, .0002), (.0024, .0009), (.0038, .0011), (.0046, .0004), (.0046, 0)], [M('messing', '#b08a45', .3, metal=1.)], 40), d); r_.location = (0, y * DT / 2, -.0085); r_.rotation_euler = (-y * math.pi / 2, 0, 0)
        e.scale = (s,) * 3
