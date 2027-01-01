"""Vorab gerechnete Bewegungen laden (Einstürze, Straßenbruch, Münzen). Die Originale liegen in pc-out/ohnesteuern (nur auf dem PC, nicht im Repository), verkleinerte Fassungen in daten/ (im Repository, für den gemieteten Rechner).
Gesucht wird immer zuerst in pc-out, dann in daten/. FUNCTION_NUR_DATEN=1 übergeht pc-out (zum Prüfen). Neu gerechnet wird nur auf dem Windows-PC (RECHNEN), anderswo könnte die Physik anders ausgehen.
    python vorrat.py packen     schreibt daten/ neu (nach jeder neuen Physik-Rechnung, sonst fehlt sie auf dem gemieteten Rechner)
    python vorrat.py pruefen    größte Abweichung der verkleinerten Fassungen vom Original
Häuser und Straße: heile Lage genau (float32), jede spätere als Abstand dazu in 0,1 mm und 1/32768 der Quaternion, zeitlich als Differenzen, nach Bytes sortiert, xz. Münzen: verlustfrei."""
import sys, os, json, glob, lzma, struct, hashlib; import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); LAGER = os.path.join(HIER, '..', '..', 'pc-out', 'ohnesteuern'); DATEN = os.path.join(HIER, 'daten')
NUR_DATEN = bool(os.environ.get('FUNCTION_NUR_DATEN')); RECHNEN = os.name == 'nt' and not NUR_DATEN and not os.environ.get('FUNCTION_STARK')
HAEUSER = ('theater', 'feuerwehr', 'schule', 'polizei', 'rathaus'); MM10, DREH = 10000, 32768

def _lies(f, roh=False): b = open(os.path.join(HIER, f), 'rb').read(); return b if roh else b.replace(b'\r\n', b'\n')
def abdruck(mod, roh=False):
    """Fassung eines Hauses. Zeilenenden zählen nicht mit: Git stellt Dateien unter Windows auf CRLF um, unter Linux bleiben sie LF (roh=True: alte Rechnung mit Zeilenenden)"""
    return hashlib.md5(b''.join(_lies(f, roh) for f in ('stk.py', 'netzbau.py', mod + '.py'))).hexdigest()[:10]
def nur_pc(was):
    if not RECHNEN: raise SystemExit(f'{was} fehlt in daten/ und wird hier nicht neu gerechnet: auf dem PC „python vorrat.py packen“ starten und daten/ hochladen')

# ---------- Dateiformat: Kennung, Länge des Kopfes, Kopf (JSON), gepackte Teile ----------
def _schreib(name, kopf, teile):
    os.makedirs(DATEN, exist_ok=True); c = [lzma.compress(t, preset=9 | lzma.PRESET_EXTREME) for t in teile]; k = json.dumps(dict(kopf, teile=[len(x) for x in c])).encode(); p = os.path.join(DATEN, name + '.xz')
    with open(p + '.neu', 'wb') as f: f.write(b'OSL1' + struct.pack('<I', len(k)) + k); [f.write(x) for x in c]
    os.replace(p + '.neu', p); return os.path.getsize(p)
def _oeffne(p):
    b = open(p, 'rb').read(); assert b[:4] == b'OSL1', p; n = struct.unpack('<I', b[4:8])[0]; k = json.loads(b[8:8 + n]); o = 8 + n; T = []
    for l in k['teile']: T.append(lzma.decompress(b[o:o + l])); o += l
    return k, T
def _ebenen(A, breite):
    """ganze Zahlen [Zeit, Stück, Wert] → zeitliche Differenzen, Vorzeichen ins unterste Bit, ein Block je Byte"""
    s = np.dtype(f'i{breite}').type; D = A.astype(s); D[1:] = A[1:].astype(s) - A[:-1].astype(s); D = D.transpose(2, 1, 0).ravel(); z = ((D << 1) ^ (D >> (8 * breite - 1))).astype(f'<u{breite}'); return z.view(np.uint8).reshape(-1, breite).T
def _zurueck(teile, breite, form):
    z = np.empty((np.prod(form), breite), np.uint8)
    for i, t in enumerate(teile): z[:, i] = np.frombuffer(t, np.uint8)
    z = z.reshape(-1).view(f'<u{breite}'); D = (z >> 1).astype(f'i{breite}') ^ -(z & 1).astype(f'i{breite}'); k, n, w = form; return np.cumsum(D.reshape(w, n, k), axis=2, dtype=D.dtype).transpose(2, 1, 0)

# ---------- Lagen [Bild, Stück, 7] = Ort und Quaternion ----------
def _pack_lagen(name, X):
    P = np.rint((X[:, :, :3].astype(float) - X[:1, :, :3]) * MM10); assert np.abs(P).max() < 2 ** 29; Q = X[:, :, 3:].astype(float).copy(); v = np.where((Q[1:] * Q[:-1]).sum(2) < 0, -1., 1.); Q[1:] *= np.cumprod(v, 0)[:, :, None]          # q und −q sind dieselbe Drehung: ohne Vorzeichensprünge packt es besser
    return _schreib(name, dict(art='lagen', form=X.shape, mm10=MM10, dreh=DREH), [X[0].astype('<f4').tobytes(), *[e.tobytes() for e in _ebenen(P.astype(np.int64), 4)], *[e.tobytes() for e in _ebenen(np.rint((Q - Q[:1]) * DREH).astype(np.int64), 4)]])
def _hol_lagen(p):
    k, T = _oeffne(p); f, n, _ = k['form']; X0 = np.frombuffer(T[0], '<f4').reshape(n, 7); X = np.empty((f, n, 7), np.float32); X[:, :, :3] = X0[None, :, :3] + _zurueck(T[1:5], 4, (f, n, 3)) / k['mm10']; X[:, :, 3:] = X0[None, :, 3:] + _zurueck(T[5:9], 4, (f, n, 4)) / k['dreh']; return X
def lagen(*namen):
    """erste vorhandene Rechnung unter diesen Namen (lagen_g_schule_<abdruck>) oder None"""
    for n in namen:
        p = os.path.join(LAGER, n + '.npz')
        if not NUR_DATEN and os.path.exists(p): return np.load(p)['x']
    for n in namen:
        p = os.path.join(DATEN, n + '.xz')
        if os.path.exists(p): return _hol_lagen(p)
def haus(mod):
    """Einsturz eines Hauses (g_schule) oder None"""
    return lagen(f'lagen_{mod}_{abdruck(mod)}', f'lagen_{mod}_{abdruck(mod, True)}')
def aehnlich(anfang, heim, tol=.002):
    """Rechnung aus daten/, deren Stücke alle an denselben Stellen beginnen: Der Abdruck der Straße hängt an gerundeten Punkten der Bruchstücke und kann unter Linux in der letzten Stelle anders ausfallen"""
    heim = np.asarray(heim, float)
    for p in sorted(glob.glob(os.path.join(DATEN, anfang + '*.xz'))):
        X = _hol_lagen(p)
        if X.shape[1] == len(heim) and np.linalg.norm(X[0, :, :3] - heim, axis=1).max() < tol: return X

# ---------- Münzen der Staatskasse: Kopf (Bilder, Körper, Bilder je Sekunde), dann int16 [Bild, Körper, 7] ----------
def _masse(): return hashlib.md5(_lies('kasse_masse.json')).hexdigest()[:10]
def _roh_muenzen(name): b = open(os.path.join(LAGER, name + '.bin'), 'rb').read(); k, n = np.frombuffer(b, np.int32, 2); return np.frombuffer(b, np.int16, offset=16).reshape(k, n, 7), float(np.frombuffer(b, np.float32, 1, 8)[0])
def muenzen(name):
    """kasse_speicher oder kasse_rohr: Lagen und Bilder je Sekunde"""
    if not NUR_DATEN and os.path.exists(os.path.join(LAGER, name + '.bin')): return _roh_muenzen(name)
    p = os.path.join(DATEN, name + '.xz')
    if not os.path.exists(p): raise SystemExit(f'{name} fehlt: auf dem PC erst node kasse_muenzen.mjs {name[6:]}, dann python vorrat.py packen')
    k, T = _oeffne(p); assert k['masse'] == _masse(), f'{name} in daten/ passt nicht mehr zu kasse_masse.json: auf dem PC neu rechnen und packen'; return _zurueck(T, 2, k['form']), k['fps']
def angaben(name): p = os.path.join(LAGER, name + '.json'); return json.load(open(p if not NUR_DATEN and os.path.exists(p) else os.path.join(DATEN, name + '.json'), encoding='utf-8'))

# ---------- Werkzeug ----------
def winkel(a, b): a, b = (q / np.linalg.norm(q, axis=2, keepdims=True) for q in (a.astype(float), b.astype(float))); b = np.where((a * b).sum(2, keepdims=True) < 0, -b, b); return np.degrees(4 * np.arcsin(np.clip(np.linalg.norm(a - b, axis=2) / 2, 0, 1)))
def _strasse():
    """gültige Rechnung der Straße: die Bruchstücke einmal bauen (ohne Bild) und den Abdruck nehmen"""
    from umfeld import reset; reset(270, 480, 1, 50); import strasse; hart = strasse.schacht(); H = strasse.platten_bauen(); return f'lagen_strasse_{strasse.abdruck(H, hart)}'
if __name__ == '__main__' and sys.argv[1:] and sys.argv[1] in ('packen', 'pruefen'):
    import shutil; neu = sys.argv[1] == 'packen'; gut = True; soll = []
    for mod in ['g_' + h for h in HAEUSER]:
        n = f'lagen_{mod}_{abdruck(mod)}'; a = f'lagen_{mod}_{abdruck(mod, True)}'; p, q = (os.path.join(LAGER, x + '.npz') for x in (n, a))
        if not os.path.exists(p) and os.path.exists(q): shutil.copy2(q, p); print(a, '→', n, '(gleicher Inhalt, Abdruck ohne Zeilenenden)')
        soll.append((n, p))
    n = _strasse(); soll.append((n, os.path.join(LAGER, n + '.npz')))
    for n, p in soll:
        if not os.path.exists(p): print('✖', n, 'ist noch nicht gerechnet'); gut = False; continue
        X = np.load(p)['x']; z = os.path.join(DATEN, n + '.xz'); neu and _pack_lagen(n, X)
        if not os.path.exists(z): print('✖', n, 'fehlt in daten/'); gut = False; continue
        Y = _hol_lagen(z); d = np.linalg.norm(X[:, :, :3].astype(float) - Y[:, :, :3], axis=2); w = winkel(X[:, :, 3:], Y[:, :, 3:]); weg = X[:, :, 2] < -40.; ok = X.shape == Y.shape and np.array_equal(X[0], Y[0]) and d.max() <= .001 and w.max() <= .1 and np.array_equal(weg, Y[:, :, 2] < -40.); gut &= ok
        print('✔' if ok else '✖', n, X.shape, f'{os.path.getsize(p) / 1e6:.2f} → {os.path.getsize(z) / 1e6:.2f} MB, Ort höchstens {d.max() * 1000:.3f} mm, Drehung {w.max():.4f}°, heile Lage gleich, versteckte Stücke gleich ({int(weg[-1].sum())})', flush=True)
    for n in ('kasse_speicher', 'kasse_rohr'):
        X, fps = _roh_muenzen(n); neu and _schreib(n, dict(art='muenzen', form=X.shape, fps=fps, masse=_masse()), [e.tobytes() for e in _ebenen(X, 2)]); z = os.path.join(DATEN, n + '.xz')
        k, T = _oeffne(z); ok = np.array_equal(X, _zurueck(T, 2, k['form'])) and k['fps'] == fps and k['masse'] == _masse(); gut &= ok; print('✔' if ok else '✖', n, X.shape, f'{X.nbytes / 1e6:.2f} → {os.path.getsize(z) / 1e6:.2f} MB, verlustfrei' if ok else 'weicht ab', flush=True)
    neu and shutil.copyfile(os.path.join(LAGER, 'kasse_speicher.json'), os.path.join(DATEN, 'kasse_speicher.json')); ok = json.load(open(os.path.join(DATEN, 'kasse_speicher.json'))) == json.load(open(os.path.join(LAGER, 'kasse_speicher.json'))); gut &= ok
    da = {os.path.basename(q)[:-3] for q in glob.glob(os.path.join(DATEN, '*.xz'))} - {n for n, _ in soll} - {'kasse_speicher', 'kasse_rohr'}; da and print('veraltet in daten/ (kann weg):', sorted(da)); print('zusammen', round(sum(os.path.getsize(q) for q in glob.glob(os.path.join(DATEN, '*'))) / 1e6, 1), 'MB in daten/'); sys.exit(0 if gut else 1)
