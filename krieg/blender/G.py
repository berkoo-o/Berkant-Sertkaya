# G „Doppelgarage und Geldbunker“ (34,30 … 40,80 s): Fallrohr → blaue Stunde vor dem Haus → Garage → Geheimtür → Gang → Tresor → Karton mit Ersatzgeld → Fallrohr
import os
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from g_teile import *
import zeiten as Z
A, E = Z.G_AN, Z.G_AUS
TEILE = os.environ.get('G_TEILE', 'aussen,garage,tuer,gang,tresor,karton').split(',')
Y0, ZD, TD, TC = -10.0, 12.0, 39.72, E
# ---------- Kameraweg: Tempoprofil (m/s), Höhe, Neigung, Brennweite, Blende, Schärfe ----------
_T = np.array([34.9, 35.25, 35.7, 36.1, 36.5, 36.9, 37.25, 37.6, 38.0, 38.4, 38.8, 39.15, 39.40, 39.60, 39.80, 39.95, 40.12]); _V = np.array([0, 1.5, 3.0, 4.4, 6.8, 9.2, 10.4, 10.2, 8.9, 7.0, 4.9, 2.95, 1.75, 1.45, 1.85, 1.45, 0.])
_W = PchipInterpolator(_T, _V).antiderivative(); _S = (YD - Y0) / float(_W(_T[-1]) - _W(_T[0]))
def yk(t): t = min(max(t, _T[0]), _T[-1]); return Y0 + _S * float(_W(t) - _W(_T[0]))
# Höhe: ebenfalls über das Tempo, damit Fall und Abbremsen ohne Buckel ineinander übergehen (Anfang -8 m/s, Ende Übergabe an den Abstieg)
_TZ = np.array([34.9, 35.15, 35.45, 35.75, 36.05, 36.35, 36.65, 36.95, 37.35, 38.3, 39.0, 39.4, 39.72]); _VZ = np.array([-8., -8., -7.75, -6.7, -4.7, -2.5, -1.0, -.32, -.06, 0., -.07, -.25, -.62]); _g = PchipInterpolator(_TZ, _VZ).antiderivative(); _wz = np.array([0, 0, .3, .8, 1., 1., .8, .4, .1, 0, 0, 0, 0]); _h = PchipInterpolator(_TZ, _VZ * _wz).antiderivative()
_k = (1.25 - ZD - float(_g(39.72) - _g(34.9))) / float(_h(39.72) - _h(34.9)); _Z = lambda t: ZD + float(_g(t) - _g(34.9)) + _k * float(_h(t) - _h(34.9))
def glatt(keys, s=.05):
    """Schlüsselwerte → weiche Kurve ohne Ecken (monoton zwischen den Schlüsseln, danach leicht geglättet)"""
    a, b = np.array(keys, float).T; t = np.arange(33.5, 41.6, .002); v = gaussian_filter1d(PchipInterpolator(a, b)(np.clip(t, a[0], a[-1])), s / .002, mode='nearest'); return lambda x: float(np.interp(x, t, v))
WI = glatt([(34.98, -90), (35.10, -82), (35.36, -50), (35.62, -18.5), (35.90, -4.5), (36.25, -.4), (36.6, 0), (38.15, 0), (38.38, -2), (38.62, -8), (38.86, -20.5), (39.08, -39), (39.28, -62), (39.44, -81), (39.56, -90)])
BR = glatt([(34.98, 30), (35.2, 26), (35.6, 20), (35.95, 20), (36.6, 22.3), (37.2, 23.3), (38.0, 22), (38.5, 22.5), (39.0, 25.5), (39.35, 29), (39.55, 30)])
FO = glatt([(34.95, 2.4), (35.2, 6.5), (35.6, 9), (36.2, 9), (36.8, 7), (37.3, 6), (38.0, 6), (38.6, 3.4), (38.9, 1.75), (39.15, 1.08), (39.40, .76), (39.62, .66), (39.78, .85), (39.95, 1.5), (40.12, 2.4)])
BA = glatt([(34.95, 5.6), (35.3, 5.6), (36.0, 4.0), (37.5, 4.0), (38.4, 3.2), (38.95, 2.2), (39.3, 1.8), (39.65, 1.8), (39.95, 3.4), (40.12, 5.6)])
EX = glatt([(34.3, 1.25), (36.3, 1.25), (37.2, .55), (38.2, .30), (39.0, .30), (39.5, .25), (40.3, .25)], .08)
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 10; mov, vals = [], []; T_ = lambda n: n in TEILE
    cam = camera(LIN, BL); lampe, lamp = kopflampe(cam, s); mov.append(cam); vals += [(lampe, 'energy'), (cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (s.view_settings, 'exposure')]; an = Ankunft(0, Y0, ZD, A, 5.); ab = Abstieg(0, YD, -.13, TD, TC, 1.25 + .13, .62); mov.append(an.d)
    if T_('aussen'):
        ws = blaue_stunde(1.); vals.append((ws, 'default_value')); umgebung(); HL, lw, sw, fl = haus(); TO = [kopie(tor(q < 0), (q * 1.232, 0, 2.12), 0, 1, 'tor') for q in (-1, 1)]; mov += TO + [k for _, k, _ in HL]; vals += [(lw.inputs[1], 'default_value'), (sw.inputs[1], 'default_value'), (fl.data, 'energy')] + [(l, 'energy') for l, _, _ in HL]; PL, pw = pilzleuchten(); weinranken(); vals += [(l, 'energy') for l in PL] + [(pw.inputs[1], 'default_value')]
    if T_('garage'): GL, gw = garage(); vals += [(o.data, 'energy') for o in GL] + [(gw.inputs[1], 'default_value')]
    if T_('tuer'): FL = [(q, *fluegel(q)) for q in (-1, 1)]; mov += [o for _, e, B in FL for o in [e] + B]
    if T_('gang'): gl, sl = gang(); vals += [(gl.data, 'energy'), (sl.inputs[1], 'default_value')]
    if T_('tresor'): ZO = tresor(); vals += [(o.data, 'energy') for o, _, _ in ZO] + [(n.inputs[1], 'default_value') for _, n, _ in ZO]
    if T_('karton'): KL = wagen(); dk, sk = bodenluke(); mov += [o for o, _, _, _ in KL] + [dk, sk]; kl = flaechenlicht('kartonlicht', (-1.25, YK + .55, 2.6), (0, YK + .05, .6), .7, .7, 1., (1., .93, .84)); kl.visible_glossy = False; vals.append((kl.data, 'energy'))
    def pose(t):
        ex = EX(t); s.view_settings.exposure = ex; y = yk(t); z = an.z(t) if t <= an.ta else _Z(t) if t < TD else ab.z(t); fest = t <= 34.86 or t >= 40.24
        blick(cam, (0, Y0 if t <= an.ta else YD if t >= 40.12 else y, z), -90. if t <= 34.86 or t >= 39.72 else WI(t)); c = cam.data; c.lens = LIN if fest else BR(t); c.dof.aperture_fstop = BL if fest else BA(t); c.dof.focus_distance = 2.4 if fest else FO(t); an.deckel(t); lamp(an.lampe(t) + ab.lampe(t))
        dr = 1 - ss(38.2, 38.7, t)            # Außenwelt aus, sobald nichts mehr davon zu sehen ist
        if T_('aussen'):
            ws.default_value = 1. * dr; th = math.pi / 2 * s5(35.62, 36.42, t); ty, _ = tor_lage(th); lw.inputs[1].default_value = 7. * dr; sw.inputs[1].default_value = .55 * dr; fl.data.energy = 26 * dr; pw.inputs[1].default_value = 5. * dr
            for l in PL: l.energy = 9. * dr
            for o in TO: o.location = (o.location.x, ty, 2.12 - .066 * math.sin(th) ** 2); o.rotation_euler = (-th, 0, 0)
            for l, k, p in HL: l.energy = 26 * dr; zur_kamera(k, p, cam, .42)
        if T_('garage'):
            g = .35 * ss(35.60, 35.63, t) - .30 * ss(35.65, 35.68, t) + .95 * ss(35.71, 35.78, t)
            for o in GL: o.data.energy = 60 * g * dr
            gw.inputs[1].default_value = 5. * g * dr
        if T_('tuer'):
            a = math.radians(94) * s5(36.36, 37.16, t)
            for q, e, B in FL:
                e.rotation_euler = (0, 0, q * a); v = .055 * s5(36.62, 36.84, t)
                for o in B: o.location.x = -q * (1.17 + v)
        if T_('gang'): g = ss(36.2, 36.4, t) * (1 - ss(38.4, 38.8, t)); gl.data.energy = 150 * g; sl.inputs[1].default_value = 5. * g
        if T_('tresor'):
            for i, (o, n, L_) in enumerate(ZO): t0 = 37.45 + .11 * i; g = (.5 * ss(t0, t0 + .03, t) - .42 * ss(t0 + .05, t0 + .08, t) + .92 * ss(t0 + .11, t0 + .17, t)) * (1 - ss(40.12, 40.5, t)); o.data.energy = 23 * L_ * g * (1 - .45 * ss(38.7, 39.3, t)) * (1, 1, 1, .9, .7, .4, .06)[i]; n.inputs[1].default_value = (6., 6., 6., 5., 3.5, 1.8, .5)[i] * g
        if T_('karton'):
            for o, rz, w_, v in KL: o.rotation_euler = (math.radians(w_) * s5(38.90 + v, 39.34 + v, t), 0, rz)
            deckel_auf(dk, sk, (0, YD, .004), t, 39.40, 39.90); kl.data.energy = 70 * ss(37.9, 38.3, t) * (1 - ss(40.12, 40.5, t))
    pose.mov = mov; pose.vals = vals; pose.cam = cam; return pose
