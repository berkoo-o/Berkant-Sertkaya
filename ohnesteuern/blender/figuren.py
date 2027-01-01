# Gesichtslose Figuren in echter Größe (Füße auf z = 0, Blick nach −Y). Erwachsene 'p0' … 'p9' (1,77 m), Kinder 'k0' … 'k4' (1,27–1,42 m, größerer Kopf).
# Feste Lagen: steht, steht2 (Kopf gedreht), schaut (Blick nach oben), sitzt (Sitzhöhe 0,44 m), handy (Handy in der rechten Hand), arme (verschränkt) – sitzt, handy, arme, f*, d* nur bei Erwachsenen.
# Bewegte Reihen aus je acht Lagen: g0…g7 Gehen (rund, Doppelschritt 1,43 m), l0…l7 Laufen (rund, Doppelschritt 2,1 m), w0…w7 Werfen/Fangen (Arme von unten nach vorn oben),
# f0…f7 rechter Arm hebt etwas gegen das Licht (Hand am Ende etwa 0,55 m vor und 0,2 m über dem Kopf, Blick folgt), d0…d7 sich nach links umsehen.
from krlib import *
_F = {}
def _daten(wer):
    if wer not in _F: z = np.load(f'{D}/figuren.npz'); _F[wer] = (z[wer + '_i'].astype(np.int32), (z[wer + '_c'] / 255.) ** 2, z[wer + '_p'], [str(x) for x in z[wer + '_l']])
    return _F[wer]
def punkte(wer, lage):
    """Eckpunkte einer Lage in m (z nach oben, Blick nach −Y)"""
    _, _, P, L = _daten(wer); p = P[L.index({'geht1': 'g1', 'geht2': 'g5'}.get(lage, lage))] / 1e4; return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
def _netz(wer, lage):
    n = f'{wer}_{lage}'; me = bpy.data.meshes.get(n)
    if me: return me
    F, c, _, _ = _daten(wer); me = bpy.data.meshes.new(n); me.from_pydata(punkte(wer, lage).tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel()); me.materials.append(_mat()); me.update(); return me
def _mat():
    m = bpy.data.materials.get('figur')
    if m: return m
    m = bpy.data.materials.new('figur'); nt, b = nodes(m); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .78; b.inputs['Sheen Weight'].default_value = .2; return m
def mensch(wer='p0', lage='steht', ort=(0, 0, 0), rz=0., s=1.):
    """stehende Figur; gleiche Figur und Lage teilen sich ein Netz (billig, auch hunderte)"""
    o = link(bpy.data.objects.new('mensch', _netz(wer, lage))); o.location = ort; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; return o
def bewegt(wer, lagen, ort=(0, 0, 0), rz=0., s=1., rund=False):
    """Figur mit weichen Übergängen zwischen Lagen: o, stell, werte = bewegt('p1', ['f0', …, 'f7']).
    In pose(t): stell(u) mit u = 0 … Anzahl−1 (rund=True: u läuft im Kreis weiter, 1,0 je Lage). werte gehört in pose.vals, o nur bei Ortswechsel in pose.mov."""
    me = _netz(wer, lagen[0]).copy(); o = link(bpy.data.objects.new('bewegt', me)); o.location = ort; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; o.shape_key_add(name='Basis'); K = []
    for i, l in enumerate(lagen[1:]): k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', punkte(wer, l).ravel()); k.value = 0.; K.append(k)
    n = len(lagen)
    def stell(u):
        u = u % n if rund else max(0., min(n - 1., u)); i = int(u) if u < n - 1 or rund else n - 2; q = u - i; w = [0.] * n; w[i % n] += 1 - q; w[(i + 1) % n] += q
        for k, v in zip(K, w[1:]): k.value = v
    stell(0); return o, stell, [(k, 'value') for k in K]
def geher(wer, ort=(0, 0, 0), rz=0., s=1., laufen=False):
    """gehende (laufende) Figur: o, schritt, werte; in pose(t): o.location weiterschieben und schritt(weg) mit dem zurückgelegten Weg in m, dann rutschen die Füße nicht"""
    o, stell, w = bewegt(wer, [('l' if laufen else 'g') + str(i) for i in range(8)], ort, rz, s, True); L = (2.1 if laufen else 1.43) * s * (.77 if wer[0] == 'k' else 1.); return o, (lambda weg: stell(weg / L * 8)), w
